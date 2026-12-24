import importlib.util, pathlib
import pytest

_p = pathlib.Path(__file__).parent.parent / "products" / "watch" / "spec.py"
_s = importlib.util.spec_from_file_location("watch_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price=90, desc="", dk=True):
    text = f"{title}\n{desc}\n{price} €" + ("\nDirekt kaufen" if dk else "")
    return spec.classify({"title": title, "text": text})


@pytest.mark.parametrize("title,desc,size", [
    ("OnePlus Watch 3 46mm Obsidian", "", 46),
    ("One Plus Watch 3", "Gehäuse 46 mm", 46),
    ("OnePlus Watch 3", "mit Ladekabel und Armband", None),
])
def test_hits(title, desc, size):
    assert kl(title, desc=desc) == ("hit", size, "Direkt kaufen", None)


def test_without_direct_buy_is_labelled_not_skipped():
    assert kl("OnePlus Watch 3", dk=False)[:3] == ("hit", None, "no Direkt kaufen")


def test_vinted():
    assert spec.classify({"title": "OnePlus Watch 3", "price": 95, "text": ""}) == ("hit", None, "Vinted", None)
    assert spec.classify({"title": "OnePlus Watch 3", "price": 101, "text": ""})[3] == "over_cap"


@pytest.mark.parametrize("title,desc,reason", [
    ("OnePlus Watch 3 43mm", "", "size_43"),
    ("OnePlus Watch 3", "Größe 43 mm, weiß", "size_43"),
    ("Armband für OnePlus Watch 3", "", "bad_title"),
    ("OnePlus Watch 3 Ladegerät", "", "bad_title"),
    ("Suche OnePlus Watch 3", "", "bad_title"),
    ("OnePlus Watch 3 defekt", "", "bad_title"),
    ("OnePlus Watch 2", "", "other_model"),
    ("OnePlus Watch 3R", "", "other_model"),
])
def test_skips(title, desc, reason):
    assert kl(title, desc=desc)[3] == reason


def test_over_cap():
    assert kl("OnePlus Watch 3", price=101)[3] == "over_cap"
