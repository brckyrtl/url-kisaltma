FROM python:3.13-slim

WORKDIR /kod
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Önce bağımlılıklar: kod değişince yeniden kurulmaz
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests

# Yönetici (root) olmayan kullanıcıyla çalıştır
RUN useradd --create-home uygulama
USER uygulama

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
