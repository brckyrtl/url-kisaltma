"""Çalışan PostgreSQL ve Redis gerektirir."""
import pytest
from fastapi.testclient import TestClient

from app.ayarlar import Ayarlar
from app.main import create_app

SINIR_ANAHTARI = "limit:testclient"


@pytest.fixture
def istemci():
    app = create_app(Ayarlar(dakika_siniri=3))
    with TestClient(app) as client:
        app.state.redis.delete(SINIR_ANAHTARI)
        yield client
        app.state.redis.delete(SINIR_ANAHTARI)


def link_olustur(istemci, url="https://example.com/sayfa"):
    return istemci.post("/api/linkler", json={"url": url})


def test_saglik(istemci):
    assert istemci.get("/saglik").status_code == 200


def test_yonlendirme_ve_istatistik(istemci):
    kod = link_olustur(istemci).json()["kod"]

    for _ in range(2):  # ikinci istek önbellekten gelir
        yanit = istemci.get(f"/{kod}", follow_redirects=False)
        assert yanit.status_code == 307
        assert yanit.headers["location"] == "https://example.com/sayfa"
    assert istemci.app.state.redis.get(f"link:{kod}") is not None

    veri = istemci.get(f"/api/linkler/{kod}/istatistik").json()
    assert veri["toplam_tiklama"] == 2
    assert veri["gunluk"][0]["tiklama"] >= 1


def test_gecersiz_url(istemci):
    assert link_olustur(istemci, "javascript:alert(1)").status_code == 422


def test_olmayan_link(istemci):
    assert istemci.get("/yokYok1").status_code == 404
    assert istemci.get("/api/linkler/yokYok1/istatistik").status_code == 404


def test_istek_siniri(istemci):
    for _ in range(3):
        assert link_olustur(istemci).status_code == 201
    yanit = link_olustur(istemci)
    assert yanit.status_code == 429
    assert int(yanit.headers["retry-after"]) > 0
