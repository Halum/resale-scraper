import importlib.util, pathlib
import pytest

_p = pathlib.Path(__file__).parent.parent / "products" / "intelmac" / "spec.py"
_s = importlib.util.spec_from_file_location("intelmac_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price=300, desc=""):
    return spec.classify({"title": title, "text": f"{title}\n{desc}\n{price} €"})


@pytest.mark.parametrize("title,desc,ram,machine", [
    ("Apple Mac mini 2018 – Intel Core i7, 32 GB RAM", "", 32, "Mac mini"),
    ("Apple Mac Mini i7 3,2 GHz 64 GB 1 TB mit OVP", "", 64, "Mac mini"),
    ("Apple Mac mini 2018, i7 , 512GB SSD, .64GB RAM", "", 64, "Mac mini"),
    ("Mac Mini 2018 -- TOP Zustand", "32 GB RAM, 512 GB SSD", 32, "Mac mini"),
    ("MacBook Pro 16\" 2019 – i9, 64 GB RAM, 1 TB SSD, 8 GB Grafik", "", 64, "MacBook Pro"),
    ("MacBook Pro 16\" 2019 i7 - 32 Go RAM - 500 Go SSD.", "", 32, "MacBook Pro"),
    ("MacBook Pro 15\" 2018 i7 32 GB RAM – Display defekt", "", 32, "MacBook Pro, screen broken"),
    ("MacBook Pro 16 A2141 defekt", "32GB, 512 GB. Der Bildschirm müsste getauscht werden", 32, "MacBook Pro, screen broken"),
    ("MacBook Pro 16 2019 32GB RAM", "Das interne Display ist defekt", 32, "MacBook Pro, screen broken"),
    ("MacBook Pro 2019 32GB RAM ohne Display", "", 32, "MacBook Pro, screen broken"),
    ("Mac Studio M1 Max 32GB 512GB", "", 32, "Mac Studio"),
])
def test_hits(title, desc, ram, machine):
    assert kl(title, desc=desc) == ("hit", ram, machine, None)


@pytest.mark.parametrize("title,reason", [
    ("Apple Mac mini 2018 i3 8GB RAM 128GB SSD", "other_ram"),
    ("Apple Mac mini 2018", "no_ram"),
    ("Apple Mac Mini 2012, i7, 32GB RAM, 512GB SSD", "other_model"),
    ("MacBook Pro M1 Max 32GB", "other_model"),
    ("Mac mini 2018 32GB RAM defekt", "faulty"),
    ("MacBook Pro 16 2019 32GB RAM defekt", "faulty"),
    ("MacBook Pro 2019 32GB für Bastler", "bad_title"),
    ("Suche Mac mini 32 gb", "bad_title"),
    ("2x32 GB DDR4 2666 MHz SO-DIMM macmini 18", "accessory"),
    ("Apple 32 GB RAM Kit für Mac mini 2018", "accessory"),
])
def test_skips(title, reason):
    assert kl(title)[3] == reason


@pytest.mark.parametrize("title,price,verdict", [
    ("Mac mini 2018 32GB RAM", 400, "hit"), ("Mac mini 2018 32GB RAM", 401, "skip"),
    ("Mac mini 2018 64GB RAM", 650, "hit"), ("Mac mini 2018 64GB RAM", 651, "skip"),
    ("Mac Studio M1 Max 32GB RAM", 1000, "hit"), ("Mac Studio M1 Max 32GB RAM", 1001, "skip"),
])
def test_caps(title, price, verdict):
    assert kl(title, price=price)[0] == verdict


def test_vinted_reads_the_link_when_the_title_is_cut():
    ad = {"title": "Mac mini 2018 – i7 3", "price": 345, "text": "",
          "href": "https://www.vinted.de/items/1-mac-mini-2018-i7-32-ghz-6-coeurs-32-go-ram-ssd-128-go"}
    assert spec.classify(ad) == ("hit", 32, "Mac mini", None)
