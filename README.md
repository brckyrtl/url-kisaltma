# URL Kısaltma Servisi

FastAPI, PostgreSQL, Redis ve Docker ile hazırlanmış URL kısaltma API'si.

## Özellikler
- Uzun adresleri 7 karakterlik koda çevirme
- Toplam ve günlük tıklama istatistiği
- Redis ile önbellekleme
- IP başına dakikada 10 link sınırı
- Docker Compose ile tek komutla çalıştırma

## Gereksinim
Docker Desktop (veya Docker Engine ve Compose).

## Çalıştırma
```
docker compose up --build
```
Etkileşimli belge: http://localhost:8000/docs

Durdurmak için `Ctrl+C`, ardından `docker compose down`.
Verileri de silmek için `docker compose down -v`.

## Uç noktalar
| Yöntem | Adres | Açıklama |
|---|---|---|
| POST | /api/linkler | Kısa link oluşturur |
| GET | /{kod} | Asıl adrese yönlendirir |
| GET | /api/linkler/{kod}/istatistik | Tıklama istatistiği |
| GET | /saglik | Servis kontrolü |

## Testler
Servisler çalışırken ikinci bir terminalde:
```
docker compose exec web python -m pytest -p no:cacheprovider
```
Testler yerel veritabanına birkaç örnek link ekler.

> Not: Öğrenme ve yerel kullanım içindir. İnternette yayınlamadan önce
> güçlü şifre, HTTPS ve kötü amaçlı link denetimi eklenmelidir.
