"""Classify/combos for used portable (2.5 inch, USB-powered) hard drives of 2 TB and up.

spec_num = size in TB, spec_label = brand. One price band per TB covers every
size: dearer is no bargain against new, cheaper is a fake or an empty case.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]
FLOOR, CAP = CFG["floor_per_tb"], CFG["cap_per_tb"]

SIZE = re.compile(r"(?<![\d.,])(\d{1,2})(?:[.,]0)?\s?(?:tb|to|terr?abytes?)\b|(?<!\d)([2-8])[.,]?000\s?g[bo]\b", re.I)
BRANDS = [("WD", r"\bwd|western\s?digital|my passport"), ("Seagate", r"sea?gate"), ("Toshiba", r"toshiba|canvio"),
          ("LaCie", r"lacie"), ("Intenso", r"intenso"), ("Samsung", r"samsung"), ("Maxtor", r"maxtor"),
          ("Verbatim", r"verbatim"), ("ADATA", r"adata"), ("Transcend", r"transcend"),
          ("G-Technology", r"g-?\s?(technology|drive)")]
BRANDS = [(name, re.compile(rx, re.I)) for name, rx in BRANDS]
# Vinted is Europe-wide, so faults and wrong items are named in several languages
BAD = re.compile(
    r"defekt|bastler|ersatzteil|\bsuche\b|broken|not working|non funziona|en panne|\bhs\b|"
    r"\bssd\b|nvme|\bm\.?2\b|\bnas\b|time capsule|airport|my ?cloud|"
    r"leergeh|gehäuse|enclosure|bo[iî]tier|\bvuoto\b|ohne (hdd|festplatte)|"
    r"\bps[345]\b|playstation|xbox|laptop|notebook|macbook|\bpc portable\b|usb.?stick|cartridge", re.I)
# mains-powered or bare drives
DESKTOP = re.compile(
    r"\b3[.,]5\b(?!\s?t[bo]\b)|desktop|deskop|netzteil|alimentat|my ?book|\bd2\b|\bdesk\b|"
    r"plus hub|memory cent|d3 station|spaceloop|barracuda|ironwolf|caviar|\bsas\b|\bintern[ae]?\b", re.I)


def combos():
    return list(CFG["queries"])


def combos_vinted():
    return list(CFG["queries_vinted"])


def classify(ad):
    """-> (verdict, size_tb, brand, reason); verdict in hit / skip."""
    title, text = ad["title"], ad.get("text", "")
    if BAD.search(title):
        return "skip", None, None, "bad_title"
    if DESKTOP.search(title):
        return "skip", None, None, "desktop"
    # an ad naming several sizes gets the smallest, so the strictest cap
    sizes = [int(a or b) for a, b in SIZE.findall(title)]
    if not sizes or min(sizes) < 2:
        return "skip", None, None, "other_size"
    size = min(sizes)
    vinted = "price" in ad
    # Vinted's text carries the seller's brand field
    brand = next((name for name, rx in BRANDS if rx.search(text if vinted else title)), None)
    if vinted and not brand:
        return "skip", size, None, "no_brand"  # the no-name fakes live here
    price = ad["price"] if vinted else price_of(text)
    if price is None or price > CAP * size:
        return "skip", size, brand, "over_cap"
    if price < FLOOR * size:
        return "skip", size, brand, "under_floor"
    label = brand or "Other"
    if not vinted and "Direkt kaufen" not in text:
        label += " (no direct buy)"
    return "hit", size, label, None
