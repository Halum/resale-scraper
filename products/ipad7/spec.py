"""Classify/combos for a used iPad 7 (10.2", 2019) with 128 GB.

spec_num = 128 when the ad states it, None when it states no storage (ask or
check the photos), spec_label = how it can be paid. An ad that states another
storage is skipped.
"""
import re, json, pathlib
from common.kleinanzeigen_engine import price_of

CFG = json.loads((pathlib.Path(__file__).parent / "config.json").read_text())
MIN_PRICE = CFG["min_price"]
MAX_PRICE = CFG["max_price"]
CAT = CFG["kleinanzeigen"]["cat"]

MODEL = re.compile(r"i\s?pad.{0,30}?(?<![\d.,])7(?![.,]?\d)|i\s?pad.*\b(2019|a2197|a2198|a2200)(?!\d)", re.I)
# "7/8/9. Gen" titles are cases; A1xxx model numbers are older iPads
OTHER = re.compile(r"\b(pro|air|mini|sesta)\b|\ba1\d{3}\b|i\s?pad\s*([2-689]|1[01])\b(?![.,\s]\d)|"
                   r"(?<![\d.,])([2-689]|1[01])\s*(\.|th|te|e|a|ª|°|ème|eme|è)?\s*g[eé]n|"
                   r"(?<!\d)7\D{1,8}8(\D{1,12}9)?(?!\d)|7\.?\s?-\s?9", re.I)
# Vinted is Europe-wide, so faults and accessories are named in several languages
BAD = re.compile(
    r"defe[kc]t|bastler|ersatzteil|\bsuche\b|gesucht|ankauf|gesperrt|icloud.?(lock|sperre)|"
    r"schaden|kaputt|zerschossen|gesprungen|gebrochen|\briss\b|startet nicht|"
    r"broken|cracked|not working|for parts|en panne|\bhs\b|cass[ée]|pi[eè]ces|bloqu|r[ée]parer|"
    r"ricambi|riparare|non funziona|rotto|kapot|\broto\b|para piezas", re.I)
ACCESSORY = (r"(h(ü|ue|u)lle|case|cover|tasche|folie|schutz\w*|panzerglas|tastatur\w*|keyboard|clavier|"
             r"tastiera|coque|(é|e)tui|housse|custodia|hoes(je)?|funda|(slim\s?)?folio|display|screen|"
             r"(é|e)cran|batterie|akku|scocca|ladeger\w*|ladekabel|charger|pencil|stift|"
             r"logi(tech)?|targus|zagg|brydge)")
# an accessory word counts only before "iPad", right after the model, or with "for"
ONLY_ACCESSORY = re.compile(
    rf"\b{ACCESSORY}\b.*i\s?pad|\b{ACCESSORY}\s+(für|fuer|fur|for|pour|per|voor|para)\b|"
    rf"i\s?pad\s*(7\S*(\s+gen\w*)?\s+)?{ACCESSORY}\b", re.I)
SIZE = re.compile(r"(?<!\d)(32|64|128|256|512)\s?(?:gi?b|go|g)\b", re.I)


def full_title(ad):
    """Vinted cuts the card title at its first comma ("iPad 10,2 ..." becomes
    "iPad 10"); the link still holds all of it, without accents."""
    m = re.search(r"/items/\d+-([^/?]+)", ad.get("href", ""))
    return m.group(1).replace("-", " ") if m else ad["title"]


def combos():
    return list(CFG["queries"])


def combos_vinted():
    return list(CFG["queries_vinted"])


def classify(ad):
    """-> (verdict, storage_gb, payment, reason); verdict in hit / skip."""
    title, text = full_title(ad), ad.get("text", "")
    if BAD.search(title):
        return "skip", None, None, "bad_title"
    if OTHER.search(title) or not MODEL.search(title):
        return "skip", None, None, "other_model"
    # the link drops "+", so "iPad 7 + Hülle" would read as a case there
    if ONLY_ACCESSORY.search(ad["title"]):
        return "skip", None, None, "accessory"
    sizes = set(SIZE.findall(title)) or set(SIZE.findall(text))
    if sizes and "128" not in sizes:
        return "skip", None, None, "other_storage"
    vinted = "price" in ad
    price = ad["price"] if vinted else price_of(text)
    if price is None or price > MAX_PRICE:
        return "skip", None, None, "over_cap"
    pay = "Vinted" if vinted else "Direkt kaufen" if "Direkt kaufen" in text else "no Direkt kaufen"
    return "hit", 128 if sizes else None, pay, None
