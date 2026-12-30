"""Classify/combos for used 500 GB, 1 TB and 2 TB SSDs, each size with its own cap.

spec_num = size in GB (500, 1000 or 2000, the viewer's three tables), spec_label = kind.
Kleinanzeigen hits must offer "Direkt kaufen"; Vinted always has buyer
protection.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]
CAPS = {int(k): v for k, v in CFG["caps"].items()}
FLOORS = {int(k): v for k, v in CFG["floors"].items()}  # cheaper ones are fakes or empty cases

# 1 TB comes first: an ad naming several sizes gets the lower cap
SIZES = {1000: re.compile(r"(?<!\d)(1\s?(tb|to)\b|960\s?g[bo]|1000\s?g[bo]|1024\s?g[bo])", re.I),
         2000: re.compile(r"(?<![\d.,])(2\s?(tb|to)\b|(1920|2000|2048)\s?g[bo])", re.I),
         500: re.compile(r"(?<!\d)(480|500|512)\s?g[bo]", re.I)}
SSD = re.compile(r"ssd|nvme|m\.2", re.I)
# Vinted is Europe-wide, so faults and whole computers are named in several languages
BAD = re.compile(
    r"defekt|bastler|ersatzteil|\bsuche\b|leer(e|gehäuse)|\bhdd\b|\bsshd\b|hybrid|laptop|notebook|\bpc\b|"
    r"pro ?book|\+.*festplatte|thinkpad|macbook|playstation|\bps[45]\b|"
    r"ricambi|non funziona|non si accende|broken|not working|en panne|\bhs\b|pi[eè]ces|portatil|portátil|"
    r"ordinateur|computer|boitier|boîtier|enclosure|\bgehäuse\b|adapter|adaptateur|custodia|\bcase\b", re.I)


def combos():
    return list(CFG["queries"])


def classify(ad):
    """-> (verdict, size_gb, kind, reason); verdict in hit / skip."""
    title = ad["title"]
    if BAD.search(title):
        return "skip", None, None, "bad_title"
    if not SSD.search(title):
        return "skip", None, None, "no_ssd"
    size = next((s for s, rx in SIZES.items() if rx.search(title)), None)
    if not size:
        return "skip", None, None, "other_size"
    vinted = "price" in ad
    if not vinted and "Direkt kaufen" not in ad.get("text", ""):
        return "skip", size, None, "no_direct_buy"
    price = ad["price"] if vinted else price_of(ad.get("text", ""))
    if price is None or price > CAPS[size]:
        return "skip", size, None, "over_cap"
    if price < FLOORS.get(size, 0):
        return "skip", size, None, "under_floor"
    low = title.lower()
    kind = ("External" if re.search(r"extern|portable|passport|\bt[579]\b", low)
            else "NVMe" if "nvme" in low else "SSD")
    return "hit", size, kind, None
