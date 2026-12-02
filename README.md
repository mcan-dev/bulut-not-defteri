# Bulut Not Defteri

Flask ile yazılmış basit bir not defteri uygulaması. Render üzerinde yayınlanır (PaaS).

## Yerelde çalıştırma

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Tarayıcıda http://localhost:5000 adresini aç.

## Render'da yayınlama

- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`
- Instance Type: Free

## Uç noktalar

| Yol | Açıklama |
|-----|----------|
| `/` | Not listesi ve ekleme formu |
| `/api/notlar` | Notları JSON olarak döndürür |
| `/saglik` | Servis durum kontrolü |
