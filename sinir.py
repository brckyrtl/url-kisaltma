"""Redis ile istek sınırlama (sabit zaman penceresi)."""
from fastapi import HTTPException, Request

# Sayaç artırma ve süre verme tek adımda yapılır
BETIK = """
local sayi = redis.call('INCR', KEYS[1])
if sayi == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end
return {sayi, redis.call('TTL', KEYS[1])}
"""


def istek_siniri(request: Request):
    ip = request.client.host if request.client else "bilinmiyor"
    sayi, kalan = request.app.state.redis.eval(BETIK, 1, f"limit:{ip}", 60)
    if sayi > request.app.state.ayarlar.dakika_siniri:
        raise HTTPException(
            status_code=429,
            detail="Çok fazla istek. Biraz sonra tekrar dene.",
            headers={"Retry-After": str(max(kalan, 1))},
        )
