"""Classify/combos for a used Google Pixel Watch 3, 45 mm only.

spec_num = 45 when the ad states it, None when it states no size (ask the
seller), spec_label = how it can be paid. An ad that states only 41 mm is skipped.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]

_WATCH3 = r"(?:smart[\s-]?)?watch[\s-]*3(?!\d|[./]\d)"
MODEL = re.compile(
    rf"\b(?:google|pixel)[\s-]*{_WATCH3}|\bpixel\s*3\s*(?:smart[\s-]?)?watch\b|"
    rf"\b{_WATCH3}\s*(?:von |by )?(?:google|pixel)", re.I)
_ACCESSORY = (r"(?:ersatz)?(?:armb(?:and|änder)|bands?|bandjes?|straps?|bracelets?|cinturin[oi]|correas?|"
              r"ladeger\w*|ladekabel|ladestation|charger|chargeur|caricator[ei]|caricabatterie|cargador|schutz\w*|h(?:ü|ue)llen?|cases?|coques?|folien?)")
# an accessory counts only when it leads the title, is for a watch, or follows the model
BAD = re.compile(
    r"defekt|bastler|\briss\b|gerissen|displayschaden|besch(?:ä|ae)digt|kaputt|cracked|ersatzteil|\bsuche\b|broken|not working|\bhs\b|dummy|attrappe|"
    r"\bdemo\b|vorf(?:ü|ue)hr|"
    rf"^{_ACCESSORY}\b|\b{_ACCESSORY} (?:für|fuer|for|pour|per|para|voor)\b|"
    rf"watch[\s-]*3\s*(?:4[15]\s?mm\s*)?(?:(?!(?:mit|inkl|incl|und|with|plus|con|avec)\b)\w+\s+)?{_ACCESSORY}\W*$|"
    rf"watch[\s-]*3\s*(?:4[15]\s?mm\s*)?{_ACCESSORY}\b", re.I)
SIZE = re.compile(r"(?<!\d)(41|45)\s?mm", re.I)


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
    if sizes == {"41"}:
        return "skip", None, None, "size_41"
    vinted = "price" in ad
    price = ad["price"] if vinted else price_of(text)
    if price is None or price > MAX_PRICE:
        return "skip", None, None, "over_cap"
    pay = "Vinted" if vinted else "Direkt kaufen" if "Direkt kaufen" in text else "no Direkt kaufen"
    return "hit", 45 if "45" in sizes else None, pay, None
