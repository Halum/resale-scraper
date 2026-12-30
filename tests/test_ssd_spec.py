import importlib.util, pathlib
import pytest
from common.store import db, upsert, pages_for

_p = pathlib.Path(__file__).parent.parent / "products" / "ssd" / "spec.py"
_s = importlib.util.spec_from_file_location("ssd_spec", _p)
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)


def kl(title, price, dk=True):
    return spec.classify({"title": title, "text": f"{title}\n{price} €" + ("\nDirekt kaufen" if dk else "")})


@pytest.mark.parametrize("title,price,size,kind", [
    ("Samsung 970 EVO NVMe M.2 SSD 1TB", 120, 1000, "NVMe"),
    ("Seagate Fast SSD 1 TB", 70, 1000, "SSD"),
    ('WD "My Passport" SSD (500GB)', 39, 500, "External"),
    ("Crucial MX500 500GB SSD", 60, 500, "SSD"),
    ("Kingston XS1000 externe SSD 2 TB", 200, 2000, "External"),
    ("Disque SSD 2To NVMe", 100, 2000, "NVMe"),
    ("Samsung 870 QVO SSD 2000GB", 180, 2000, "SSD"),
    ("2x SSD 1TB", 110, 1000, "SSD"),
])
def test_hits(title, price, size, kind):
    assert kl(title, price) == ("hit", size, kind, None)


@pytest.mark.parametrize("title,price,reason", [
    ("Crucial MX500 500GB SSD", 61, "over_cap"),
    ("Samsung SSD 1TB", 121, "over_cap"),
    ("Samsung SSD 2TB", 201, "over_cap"),
    ("SSD 1TB / 2TB", 180, "over_cap"),
    ("Portable SSD 2TB", 99, "under_floor"),
    ("Samsung PM1643 SSD 3.2TB", 150, "other_size"),
    ("Samsung SSD 12TB", 150, "other_size"),
    ("1TB Toshiba SSD Hybrid", 40, "bad_title"),
    ("SSD 1TB per pezzi di ricambio", 40, "bad_title"),
    ("Festplatte 1TB extern", 40, "no_ssd"),
    ("Samsung SSD 250GB", 30, "other_size"),
])
def test_skips(title, price, reason):
    assert kl(title, price)[3] == reason


def test_direct_buy_required_on_kleinanzeigen_only():
    assert kl("Samsung SSD 1TB", 80, dk=False)[3] == "no_direct_buy"
    assert spec.classify({"title": "Samsung SSD 1TB", "price": 80, "text": ""})[0] == "hit"
    assert spec.classify({"title": "Samsung SSD 500GB", "price": 61, "text": ""})[3] == "over_cap"


def test_first_pages_until_that_source_has_ads(tmp_path):
    cfg = {"first_pages": 10, "pages": 2}
    with db(tmp_path / "h.db") as conn:
        assert pages_for(conn, "vinted", cfg) == 10
        upsert(conn, "1", "kleinanzeigen", "match", 1, 500, "SSD", "t", "h", None)
        assert pages_for(conn, "kleinanzeigen", cfg) == 2
        assert pages_for(conn, "vinted", cfg) == 10
