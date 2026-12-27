"""Classify/combos for a used OnePlus Watch 3, 46 mm only.

spec_num = 46 when the ad states it, None when it states no size (check the
photos), spec_label = how it can be paid. An ad that states 43 mm is skipped.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]

_BRAND = r"(?:one[\s-]?plus|(?<!\w)(?:one|1)\+)"
_WATCH3 = r"(?:smart[\s-]?)?watch\s*3(?!\d|\s?r\b)"
MODEL = re.compile(
    rf"{_BRAND}\s*{_WATCH3}|\b{_WATCH3}\s*(?:von |by )?{_BRAND}|\bopwwe251\b", re.I)
# an accessory counts only when it leads the title or names what the ad is
BAD = re.compile(
    r"defekt|bastler|ersatzteil|\bsuche\b|broken|not working|\bhs\b|"
    r"^(?:ersatz)?(armband|band|strap|bracelet|ladeger|ladekabel|charger|schutz|h(ü|ue)lle|case|folie)|"
    r"(armband|strap|ladeger\w*|ladekabel|charger|schutzfolie|h(ü|ue)lle|folie) (für|fuer|for|pour)\b|"
    r"watch\s*3\s*(ladeger|ladekabel|charger|schutzfolie|h(ü|ue)lle)", re.I)
SIZE = re.compile(r"(?<!\d)(43|46)\s?mm", re.I)


def combos():
    return list(CFG["queries"])


def classify(ad):
    """-> (verdict, size_mm, payment, reason); verdict in hit / skip."""
    title, text = ad["title"], ad.get("text", "")
    if BAD.search(title):
        return "skip", None, None, "bad_title"
    if not MODEL.search(title):
        return "skip", None, None, "other_model"
    sizes = set(SIZE.findall(f"{title}\n{text}"))
    if sizes == {"43"}:
        return "skip", None, None, "size_43"
    vinted = "price" in ad
    price = ad["price"] if vinted else price_of(text)
    if price is None or price > MAX_PRICE:
        return "skip", None, None, "over_cap"
    pay = "Vinted" if vinted else "Direkt kaufen" if "Direkt kaufen" in text else "no Direkt kaufen"
    return "hit", 46 if "46" in sizes else None, pay, None
