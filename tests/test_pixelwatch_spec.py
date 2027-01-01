import importlib.util, pathlib
import pytest

_p = pathlib.Path(__file__).parent.parent / "products" / "pixelwatch" / "spec.py"
_s = importlib.util.spec_from_file_location("pixelwatch_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price=90, desc="", dk=True):
    text = f"{title}\n{desc}\n{price} €" + ("\nDirekt kaufen" if dk else "")
    return spec.classify({"title": title, "text": text})


@pytest.mark.parametrize("title,desc,size", [
    ("Google Pixel Watch 3 45mm Wifi", "", 45),
    ("Pixel Watch 3", "Gehäuse 45 mm", 45),
    ("Pixel watch 3,45mm Wifi", "", 45),
    ("Google Pixel Watch 3 schwarz mit Ladekabel", "", None),
    ("Pixel Watch 3 mit 2 Armbändern", "", None),
    ("Pixel Watch 3 mit Armband", "", None),
    ("Pixel Watch 3 inkl. Ladekabel", "", None),
])
def test_hits(title, desc, size):
    assert kl(title, desc=desc) == ("hit", size, "Direkt kaufen", None)


def test_without_direct_buy_is_labelled_not_skipped():
    assert kl("Pixel Watch 3", dk=False)[:3] == ("hit", None, "no Direkt kaufen")


def test_vinted():
    assert spec.classify({"title": "Pixel Watch 3", "price": 95, "text": ""}) == ("hit", None, "Vinted", None)
    assert spec.classify({"title": "Pixel Watch 3", "price": 101, "text": ""})[3] == "over_cap"


@pytest.mark.parametrize("title,desc,reason", [
    ("Google Pixel Watch 3 41mm", "", "size_41"),
    ("Google Pixel Watch 3", "Größe 41 mm", "size_41"),
    ("Google Pixel Watch 3, 41 mm, WLAN", "", "size_41"),
    ("Google Pixel Watch 3 Riss im Display", "", "bad_title"),
    ("Google Pixel Watch 3 45 mm Displayschaden", "", "bad_title"),
    ("Armband für Google Pixel Watch 3", "", "bad_title"),
    ("Bracelet pour Pixel Watch 3", "", "bad_title"),
    ("Google Pixel Watch 3 Ladekabel", "", "bad_title"),
    ("Google Pixel Watch 3 45mm Armband", "", "bad_title"),
    ("Google Pixel watch 3 Titanium Armband.", "", "bad_title"),
    ("Caricatore usb e cinturino originali Pixel Watch 3", "", "bad_title"),
    ("Suche Pixel Watch 3", "", "bad_title"),
    ("Pixel Watch 3 defekt", "", "bad_title"),
    ("Pixel Watch 3 Vorführgerät", "", "bad_title"),
    ("Google Pixel Watch 2", "", "other_model"),
    ("Google Pixel Watch 4", "", "other_model"),
    ("Google Pixel 3", "", "other_model"),
    ("OnePlus Watch 3", "", "other_model"),
    ("Samsung Galaxy Watch 3", "", "other_model"),
])
def test_skips(title, desc, reason):
    assert kl(title, desc=desc)[3] == reason


def test_over_cap():
    assert kl("Pixel Watch 3", price=100)[0] == "hit"
    assert kl("Pixel Watch 3", price=101)[3] == "over_cap"


@pytest.mark.parametrize("title", [
    "Pixel Watch3", "Pixelwatch 3", "Google Watch 3", "Google Pixel Smartwatch 3",
    "Pixel 3 Watch", "Watch 3 von Google", "Smartwatch Google Pixel Watch 3 LTE",
])
def test_title_variations(title):
    assert kl(title)[0] == "hit"
