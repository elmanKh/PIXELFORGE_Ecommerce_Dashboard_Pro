# PIXELFORGE E-Commerce Dashboard Pro

Flask əsaslı dinamik e-ticarət idarəetmə paneli (Dashboard).

## Əsas İmkanlar
- Çoxsəhifəli interfeys: Dashboard, Analytics, Products, Orders, Customers, Finance, Settings və Login/Register
- Sessiya əsaslı istifadəçi girişi və qeydiyyatı (`/api/login`, `/api/register`, `/api/logout`, `/api/session`)
- `data/store.json` əsaslı məlumat idarəetməsi və CSV hesabat ixracı (`/api/export`)

## Lokal İşə Salma
```bash
pip install -r requirements.txt
python server.py