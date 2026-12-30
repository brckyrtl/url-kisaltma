"""URL kısaltma servisi."""
import secrets
import string
from contextlib import asynccontextmanager

from fastapi import (APIRouter, BackgroundTasks, Depends, FastAPI,
                     HTTPException, Path, Request)
from fastapi.responses import RedirectResponse
from psycopg_pool import ConnectionPool
from redis import Redis

from app import veritabani
from app.ayarlar import Ayarlar
from app.modeller import Istatistik, Link, LinkGirdi
from app.sinir import istek_siniri

HARFLER = string.ascii_letters + string.digits
KOD_UZUNLUGU = 7
KOD = Path(pattern=r"^[A-Za-z0-9]{7}$")

router = APIRouter()


def kod_uret():
    return "".join(secrets.choice(HARFLER) for _ in range(KOD_UZUNLUGU))


@router.get("/saglik")
def saglik(request: Request):
    request.app.state.redis.ping()
    with request.app.state.havuz.connection() as db:
        db.execute("SELECT 1")
    return {"durum": "calisiyor"}


@router.post("/api/linkler", response_model=Link, status_code=201,
             dependencies=[Depends(istek_siniri)])
def olustur(girdi: LinkGirdi, request: Request):
    durum = request.app.state
    url = str(girdi.url)
    for _ in range(5):  # kod çakışırsa yeniden dene
        kod = kod_uret()
        if veritabani.link_ekle(durum.havuz, kod, url):
            taban = durum.ayarlar.taban_url.rstrip("/")
            return {"kod": kod, "url": url, "kisa_url": f"{taban}/{kod}"}
    raise HTTPException(status_code=503, detail="Kod üretilemedi.")


@router.get("/api/linkler/{kod}/istatistik", response_model=Istatistik)
def istatistik(request: Request, kod: str = KOD):
    sonuc = veritabani.istatistik(request.app.state.havuz, kod)
    if sonuc is None:
        raise HTTPException(status_code=404, detail="Link bulunamadı.")
    return sonuc


@router.get("/{kod}")
def yonlendir(request: Request, arka_plan: BackgroundTasks, kod: str = KOD):
    durum = request.app.state
    anahtar = f"link:{kod}"
    url = durum.redis.get(anahtar)  # önce önbelleğe bak
    if url is None:
        url = veritabani.url_bul(durum.havuz, kod)
        if url is None:
            raise HTTPException(status_code=404, detail="Link bulunamadı.")
        durum.redis.setex(anahtar, durum.ayarlar.onbellek_suresi, url)
    # Tıklama, yanıt gönderildikten sonra kaydedilir
    arka_plan.add_task(veritabani.tiklama_ekle, durum.havuz, kod)
    return RedirectResponse(url, status_code=307)


def create_app(ayarlar=None):
    ayarlar = ayarlar or Ayarlar()

    @asynccontextmanager
    async def yasam_dongusu(app):
        havuz = ConnectionPool(ayarlar.veritabani_url, open=False)
        havuz.open(wait=True, timeout=30)
        veritabani.tablolari_olustur(havuz)
        app.state.havuz = havuz
        app.state.redis = Redis.from_url(
            ayarlar.redis_url, decode_responses=True)
        app.state.ayarlar = ayarlar
        yield
        app.state.redis.close()
        havuz.close()

    app = FastAPI(title="URL Kısaltma Servisi", lifespan=yasam_dongusu)
    app.include_router(router)
    return app


app = create_app()
