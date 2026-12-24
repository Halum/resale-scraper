import importlib.util, pathlib
import pytest

_p = pathlib.Path(__file__).parent.parent / "products" / "ipad7" / "spec.py"
_s = importlib.util.spec_from_file_location("ipad7_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price=60, desc="", dk=True):
    text = f"{title}\n{desc}\n{price} €" + ("\nDirekt kaufen" if dk else "")
    return spec.classify({"title": title, "text": text})


@pytest.mark.parametrize("title,desc,size", [
    ("Apple iPad 7. Generation 128GB Wifi Rosegold", "", 128),
    ("Apple iPad 7th Generation 128 GB Rosé Gold", "", 128),
    ("iPad 10,2 Zoll (7. Gen) mit Hülle", "128 GB Speicher", 128),
    ("iPad 10.2 2019 128 Go", "", 128),
    ("iPad 7 Gen.", "", None),
    ("I Pad 7th Generation", "", None),
    ("iPad 7. Generation (2019) + Logitech Slim Folio", "", None),
])
def test_hits(title, desc, size):
    assert kl(title, desc=desc) == ("hit", size, "Direkt kaufen", None)


@pytest.mark.parametrize("title,desc,reason", [
    ("iPad 7. Generation 32 GB", "", "other_storage"),
    ("iPad 7", "mit 32GB", "other_storage"),
    ("iPad 6. Generation 128 GB", "", "other_model"),
    ("iPad 9.7 128 GB 2017", "", "other_model"),
    ("iPad mini 7 128 GB", "", "other_model"),
    ("iPad Air 2019 128 GB", "", "other_model"),
    ("iPad 10.2 8. Generation 128GB", "", "other_model"),
    ("Hülle iPad 7 10.2", "", "accessory"),
    ("iPad 7 Tastatur", "", "accessory"),
    ("iPad 7 128GB defekt", "", "bad_title"),
    ("Apple iPad 7. Generation (2019) 128 GB Wasserschaden !", "", "bad_title"),
    ("iPad 7. Generation (10,2 Zoll, Modell A2197) startet nicht", "", "bad_title"),
    ("iPad 7 Generation 32 Gib. mit Karton", "", "other_storage"),
    ("Logitech Combo Touch iPad 7./8./9. Gen", "", "other_model"),
    ("Logitech iPad 7. Generation", "", "accessory"),
])
def test_skips(title, desc, reason):
    assert kl(title, desc=desc)[3] == reason


def test_price_and_payment():
    assert kl("iPad 7 128GB", price=71)[3] == "over_cap"
    assert kl("iPad 7 128GB", dk=False)[2] == "no Direkt kaufen"
    assert spec.classify({"title": "iPad 7 128 Go", "price": 65, "text": ""}) == ("hit", 128, "Vinted", None)


@pytest.mark.parametrize("slug,verdict,size", [
    ("ipad-102-2019-128-gb", "hit", 128),
    ("ipad-10-2-7-eme-generation", "hit", None),
    ("ipad-102-8-generation-128-gb", "skip", None),
    ("apple-ipad-7a-generazione-102-da-riparare", "skip", None),
])
def test_vinted_reads_the_link_when_the_title_is_cut(slug, verdict, size):
    ad = {"title": "iPad 10", "price": 60, "text": "", "href": f"https://www.vinted.de/items/1-{slug}"}
    assert spec.classify(ad)[:2] == (verdict, size)


def test_vinted_bundle_keeps_its_plus():
    ad = {"title": "iPad 7 + Hülle", "price": 60, "text": "", "href": "https://www.vinted.de/items/1-ipad-7-hulle"}
    assert spec.classify(ad)[0] == "hit"
