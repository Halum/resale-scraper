import importlib.util, pathlib
import pytest

_p = pathlib.Path(__file__).parent.parent / "products" / "hdd" / "spec.py"
_s = importlib.util.spec_from_file_location("hdd_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price, dk=True):
    return spec.classify({"title": title, "text": f"{title}\n{price} €" + ("\nDirekt kaufen" if dk else "")})


def vi(title, price, brand):
    return spec.classify({"title": title, "price": price, "text": f"{title}, marke: {brand}, zustand: Gut, {price},00 €"})


@pytest.mark.parametrize("title,price,size,label", [
    ("WD Elements Portable externe Festplatte 5 TB HDD", 120, 5, "WD"),
    ("WD Elements 2 TB – Externe 2,5 Zoll USB 3.0 Festplatte", 50, 2, "WD"),
    ("Toshiba Canvio Basics 4 TB externe Festplatte OVP – neu", 99, 4, "Toshiba"),
    ("4TB externe USB 3.0 HDD Festplatte", 100, 4, "Other"),
    ("Seagate Expansion 2000GB", 60, 2, "Seagate"),
    ("Intenso 5tb 5000gb externe Festplatte", 99, 5, "Intenso"),
])
def test_hits(title, price, size, label):
    assert kl(title, price) == ("hit", size, label, None)


@pytest.mark.parametrize("title,price,reason", [
    ("WD Elements 2TB", 61, "over_cap"),
    ("WD Elements 5TB", 151, "over_cap"),
    ("WD Elements 4TB", 39, "under_floor"),
    ("Festplatten 2TB und 4TB", 90, "over_cap"),
    ("Festplatten 1TB und 2TB", 50, "other_size"),
    ("Seagate Expansion 1TB", 40, "other_size"),
    ("Seagate 1.2TB", 40, "other_size"),
    ("WD My Passport", 50, "other_size"),
    ("Samsung T7 SSD 2TB", 60, "bad_title"),
    ("Festplattengehäuse Seagate 4TB", 70, "bad_title"),
    ("Seagate 4TB defekt", 70, "bad_title"),
    ("Externe HDD Festplatte - 3.5\" Zoll 4TB", 87, "desktop"),
    ("3 disque dur externe 3.5 total 6tb", 100, "desktop"),
    ("Seagate Backup Plus Hub 6 TB", 109, "desktop"),
    ("Intenso externe Festplatte 5TB inklusive Netzteil", 120, "desktop"),
])
def test_skips(title, price, reason):
    assert kl(title, price)[3] == reason


def test_missing_direct_buy_is_labelled_not_skipped():
    assert kl("Toshiba Canvio 4TB", 99, dk=False) == ("hit", 4, "Toshiba (no direct buy)", None)


def test_vinted_needs_a_known_brand():
    assert vi("Disque dur externe 5To", 120, "WD") == ("hit", 5, "WD", None)
    assert vi("Hard disk esterno 4tb", 65, "Generic")[3] == "no_brand"
