"""İstek ve yanıt modelleri."""
from datetime import date, datetime
from typing import List

from pydantic import BaseModel, HttpUrl


class LinkGirdi(BaseModel):
    url: HttpUrl  # yalnızca geçerli http/https adresleri


class Link(BaseModel):
    kod: str
    url: str
    kisa_url: str


class Gun(BaseModel):
    gun: date
    tiklama: int


class Istatistik(BaseModel):
    kod: str
    url: str
    olusturma: datetime
    toplam_tiklama: int
    gunluk: List[Gun]
