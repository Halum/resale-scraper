"""Classify/combos for the cheapest Mac with 32 or 64 GB RAM to use as a desktop:
Intel Mac mini 2018, Intel MacBook Pro (2018-2020), Mac Studio.

spec_num = RAM in GB (32 or 64, the viewer's two tables), spec_label = machine.
A laptop whose only named fault is its screen is kept and labelled "screen
broken": it runs on an external monitor. Any other fault is skipped.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]
CAPS = {int(k): v for k, v in CFG["caps"].items()}
STUDIO_CAP = CFG["studio_cap"]

STUDIO = re.compile(r"mac\s?studio", re.I)
MINI = re.compile(r"mac\s?mini|mini\s?mac\b", re.I)
BOOK = re.compile(r"mac\s?book", re.I)
SILICON = re.compile(r"\bm[1-6]\b|\bm[1-6]\s?(pro|max|ultra)\b", re.I)
# minis and MacBooks before 2018 top out at 16 GB
OLD = re.compile(r"\b20(0\d|1[0-7])\b(?!\s*[-/]\s*20)", re.I)
# Vinted is Europe-wide, so faults and wanted ads are named in several languages
BAD = re.compile(
    r"\bsuche\b|gesucht|ankauf|tausche?\b|ersatzteil|bastler|schlachtfest|logic\s?board|mainboard|gesperrt|"
    r"icloud.?(lock|sperre)|\bmdm\b|wasserschaden|startet nicht|geht nicht an|for parts|not working|"
    r"en panne|\bhs\b|pi[eè]ces|bloqu|ricambi|non funziona|non si accende|kapot|para piezas", re.I)
DEFECT = re.compile(r"defe[kc]t|kaputt|broken|cracked|gebrochen|gesprungen|cass[ée]|rotto|\broto\b|schaden", re.I)
SCREEN = re.compile(r"display|bildschirm|screen|panel|(é|e)cran|schermo|pantalla", re.I)
SCREEN_FAULT = re.compile(rf"({SCREEN.pattern})[^.!]{{0,40}}({DEFECT.pattern})|({DEFECT.pattern})\w*\s+({SCREEN.pattern})", re.I)
NO_SCREEN = re.compile(r"(ohne|kein|without|no|sans|senza|sin)\s+(display|bildschirm|screen|(é|e)cran|schermo|pantalla)", re.I)
ACCESSORY = re.compile(
    r"(für|fuer|for|pour|per|voor|para)\s+(\w+\s+)?mac|\bso-?dimm\b|\b2\s?x\s?\d+\s?gb|\bram[- ]?kit\b|"
    r"\b(h(ü|ue)lle|case|cover|tasche|dock(ing)?|halterung|netzteil|ssd-modul|studio display)\b.*mac|mac\s?studio display", re.I)
RAM_NEAR = re.compile(r"(?<!\d)(8|16|24|32|36|48|64|96|128)\s?(?:g[bo]?\s?)?(?:ddr4\s?)?(?:de |di )?(?:ram|arbeitsspeicher|memory|ddr4)|"
                      r"(?:ram|arbeitsspeicher)\W{0,3}(8|16|24|32|36|48|64|96|128)\s?g", re.I)
SIZE = re.compile(r"(?<!\d)(8|16|24|32|36|48|64|96)\s?g(?:b|o|ig)?\b", re.I)


def full_title(ad):
    """Vinted cuts the card title at its first comma; the link holds all of it."""
    m = re.search(r"/items/\d+-([^/?]+)", ad.get("href", ""))
    return m.group(1).replace("-", " ") if m else ad["title"]


def ram_of(text):
    """RAM named next to "RAM" wins; otherwise the largest size that can be RAM
    (graphics memory is smaller, SSDs start at 128)."""
    m = RAM_NEAR.search(text)
    if m:
        return int(m.group(1) or m.group(2))
    return max(map(int, SIZE.findall(text)), default=None)


def combos():
    return list(CFG["queries"])


def combos_vinted():
    return list(CFG["queries_vinted"])


def classify(ad):
    """-> (verdict, ram_gb, machine, reason); verdict in hit / skip."""
    title, text = full_title(ad), ad.get("text", "")
    if BAD.search(title):
        return "skip", None, None, "bad_title"
    if ACCESSORY.search(title):
        return "skip", None, None, "accessory"
    if STUDIO.search(title):
        machine = "Mac Studio"
    elif MINI.search(title) and not OLD.search(title):
        machine = "Mac mini"
    elif BOOK.search(title) and not (SILICON.search(title) or OLD.search(title)):
        machine = "MacBook Pro"
    else:
        return "skip", None, None, "other_model"
    ram = ram_of(title) or ram_of(text)
    if ram not in CAPS:
        return "skip", ram, machine, "other_ram" if ram else "no_ram"
    laptop = machine == "MacBook Pro"
    if DEFECT.search(title) and not (laptop and SCREEN.search(title + text)):
        return "skip", ram, machine, "faulty"
    if laptop and (DEFECT.search(title) or any(rx.search(title) or rx.search(text) for rx in (SCREEN_FAULT, NO_SCREEN))):
        machine += ", screen broken"
    vinted = "price" in ad
    price = ad["price"] if vinted else price_of(text)
    if price is None or price > (STUDIO_CAP if machine == "Mac Studio" else CAPS[ram]):
        return "skip", ram, machine, "over_cap"
    return "hit", ram, machine, None
