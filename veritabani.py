"""PostgreSQL sorguları."""
SEMA = """
CREATE TABLE IF NOT EXISTS linkler (
    kod TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    olusturma TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS tiklamalar (
    id BIGSERIAL PRIMARY KEY,
    kod TEXT NOT NULL REFERENCES linkler(kod) ON DELETE CASCADE,
    zaman TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS tiklamalar_kod ON tiklamalar (kod);
"""


def tablolari_olustur(havuz):
    with havuz.connection() as db:
        db.execute(SEMA)


def link_ekle(havuz, kod, url):
    """Kod boşta ise linki ekler ve True döndürür."""
    with havuz.connection() as db:
        satir = db.execute(
            "INSERT INTO linkler (kod, url) VALUES (%s, %s) "
            "ON CONFLICT (kod) DO NOTHING RETURNING kod",
            (kod, url),
        ).fetchone()
    return satir is not None


def url_bul(havuz, kod):
    with havuz.connection() as db:
        satir = db.execute(
            "SELECT url FROM linkler WHERE kod = %s", (kod,)
        ).fetchone()
    return satir[0] if satir else None


def tiklama_ekle(havuz, kod):
    with havuz.connection() as db:
        db.execute("INSERT INTO tiklamalar (kod) VALUES (%s)", (kod,))


def istatistik(havuz, kod):
    with havuz.connection() as db:
        link = db.execute(
            "SELECT url, olusturma FROM linkler WHERE kod = %s", (kod,)
        ).fetchone()
        if link is None:
            return None
        gunler = db.execute(
            "SELECT (zaman AT TIME ZONE 'Europe/Istanbul')::date AS gun, "
            "COUNT(*) FROM tiklamalar WHERE kod = %s "
            "GROUP BY gun ORDER BY gun",
            (kod,),
        ).fetchall()
    return {
        "kod": kod,
        "url": link[0],
        "olusturma": link[1],
        "toplam_tiklama": sum(sayi for _, sayi in gunler),
        "gunluk": [{"gun": gun, "tiklama": sayi} for gun, sayi in gunler],
    }
