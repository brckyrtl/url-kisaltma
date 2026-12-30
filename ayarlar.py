"""Ayarlar ortam değişkenlerinden okunur."""
import os
from dataclasses import dataclass, field


def env(ad, varsayilan):
    return field(default_factory=lambda: os.getenv(ad, varsayilan))


@dataclass
class Ayarlar:
    veritabani_url: str = env(
        "DATABASE_URL",
        "postgresql://kisalt:yerel-sifre@localhost:5432/kisalt")
    redis_url: str = env("REDIS_URL", "redis://localhost:6379/0")
    taban_url: str = env("TABAN_URL", "http://localhost:8000")
    # Bir IP adresinin dakikada oluşturabileceği link sayısı
    dakika_siniri: int = field(
        default_factory=lambda: int(os.getenv("DAKIKA_SINIRI", "10")))
    onbellek_suresi: int = 3600  # saniye
