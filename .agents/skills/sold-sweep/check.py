#!/usr/bin/env python3
"""check.py <group> next          -> next unchecked ad id, or DONE
check.py <group> <page_id> <id>   -> open the ad in that Orca tab, classify,
                                     record in <group>.db, print one line.
check.py <group> <page_id> all    -> every ad not yet sold/live, stops on a
                                     nav failure or 3 unknowns/errors in a row.
Kleinanzeigen: sold = redirected off the ad page (deleted) or a Gelöscht/
Verkauft/Reserviert prefix in the #viewad-title heading.
Vinted: sold = "Page not found" (removed), or a Verkauft/Reserviert label and
no buy button; live = buy button."""
import datetime, json, os, pathlib, random, sqlite3, subprocess, sys, time

W = pathlib.Path(os.environ.get("SOLD_SWEEP_DIR", pathlib.Path.home() / ".cache/sold-sweep"))
EXPR = r"""(()=>{const u=location.href;if(!u.includes('/s-anzeige/'))return 'sold|removed->'+u;
const h=document.querySelector('#viewad-title');if(!h)return 'unknown|no title: '+document.title.slice(0,60);
const s=h.querySelector('span:not(.is-hidden)');if(s){const t=s.textContent.trim();if(/Verkauft|Reserviert|Gelöscht/.test(t))return 'sold|'+t}
return 'live|'})()"""


VINTED_EXPR = r"""(()=>{if(!location.href.includes('/items/'))return 'unknown|left item page: '+location.href;
const h=(document.querySelector('h1')||{}).innerText||'';
if(/Page not found|Seite nicht gefunden/i.test(h))return 'sold|removed';
if(document.querySelector('[data-testid="item-buy-button"]'))return 'live|';
const s=[...document.querySelectorAll('[class*="Cell__body"]')].map(e=>e.innerText.trim()).find(t=>/^(Verkauft|Reserviert|Sold|Reserved)$/.test(t));
return s?'sold|'+s:'unknown|'+document.title.slice(0,60)})()"""
PACE = float(os.environ.get("SOLD_SWEEP_PACE", 1))  # 0 in tests


def orca(*a):
    r = subprocess.run(["orca", *a, "--json"], capture_output=True, text=True, timeout=90)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"ok": False, "error": (r.stdout + r.stderr)[:200]}


group = sys.argv[1]
ads = {a["id"]: a for a in json.loads((W / f"{group}.json").read_text())}
db = sqlite3.connect(W / f"{group}.db")
db.execute("CREATE TABLE IF NOT EXISTS results (id TEXT PRIMARY KEY, products TEXT, href TEXT, "
           "status TEXT, detail TEXT, checked_at TEXT)")

if sys.argv[2] == "next":
    status = dict(db.execute("SELECT id, status FROM results"))
    # unchecked ads first, then unknown/error retries, so one stuck ad can't block the rest
    retry = [i for i in ads if status.get(i) in ("unknown", "error")]
    print(next((i for i in ads if i not in status), retry[0] if retry else "DONE"))
    sys.exit()

def check(page, ad_id):
    a = ads[ad_id]
    vinted = "vinted." in a["href"]
    g = orca("goto", "--page", page, "--url", a["href"])
    if not g.get("ok"):
        print(f"{ad_id} error TAB_OR_NAV_FAILED {g.get('error', g)}")
        sys.exit(2)
    if vinted:
        time.sleep(3 * PACE)  # client-rendered; an unrendered page reads as unknown
    else:
        orca("wait", "--page", page)
    e = orca("eval", "--page", page, "--expression", VINTED_EXPR if vinted else EXPR)
    res = (e.get("result") or {}).get("result") if e.get("ok") else None
    status, _, detail = (res or "error|eval failed").partition("|")
    db.execute("INSERT OR REPLACE INTO results VALUES (?,?,?,?,?,?)",
               (ad_id, ",".join(a["products"]), a["href"], status, detail,
                datetime.datetime.now().isoformat(timespec="seconds")))
    db.commit()
    print(ad_id, status, detail, flush=True)
    time.sleep(random.uniform(5, 10) * PACE)  # ponytail: random pace per ad; 4 s fixed with 10 tabs got the IP blocked
    return status


page = sys.argv[2]
if sys.argv[3] != "all":
    check(page, sys.argv[3])
    sys.exit()
done = {i for (i,) in db.execute("SELECT id FROM results WHERE status IN ('sold','live')")}
bad = 0
for ad_id in [i for i in ads if i not in done]:
    bad = bad + 1 if check(page, ad_id) in ("unknown", "error") else 0
    if bad == 3:
        sys.exit("STOPPED: 3 unknown/error in a row (blocked?)")
print("DONE")
