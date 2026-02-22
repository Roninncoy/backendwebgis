# SIKMA WebGIS — Panduan Instalasi & Deployment

## Arsitektur Sistem (sesuai diagram)

```
Browser
  │
  │ HTTP Request
  ▼
[urls.py] ─── pemetaan URL ke fungsi view
  │
  ▼
[views.py] ─── logika bisnis, render template
  │         │
  ▼         ▼
[models.py] [forms.py]
  │           └── validasi input
  ▼
[PostgreSQL/PostGIS] ◄──► [GeoServer (WMS/WFS)]
                                │
                                ▼
                          [Leaflet.js] ─── peta interaktif
                          [Chart.js]  ─── grafik statistik
  │
  ▼
[Template HTML] ─── HTTP Response ke Browser
```

## Prasyarat

- Python 3.10+
- PostgreSQL 14+ dengan ekstensi PostGIS
- GeoServer 2.23+
- GDAL/GEOS library

## Instalasi

```bash
# 1. Clone dan masuk ke direktori
git clone <repo_url>
cd sikma_webgis

# 2. Buat virtual environment
python -m venv venv
source venv/bin/activate       # Linux/Mac
# venv\Scripts\activate        # Windows

# 3. Install dependensi
pip install -r requirements.txt

# 4. Konfigurasi database di .env
cp .env.example .env
# Edit .env sesuai konfigurasi PostgreSQL

# 5. Buat database PostgreSQL
psql -U postgres -c "CREATE DATABASE sikma_db;"
psql -U postgres -d sikma_db -c "CREATE EXTENSION postgis;"

# 6. Migrasi database
python manage.py makemigrations
python manage.py migrate

# 7. Jalankan server development
python manage.py runserver
```

## Konfigurasi GeoServer

1. Buka GeoServer di http://localhost:8080/geoserver
2. Buat Workspace baru: `sikma`
3. Tambahkan Store → PostGIS, sambungkan ke database `sikma_db`
4. Publish layer: `organisasi`, `penyuluh`, `sekolah`, `sasana_sarasehan`
5. Konfigurasi WMS dan WFS pada layer tersebut

## Struktur File

```
sikma_webgis/
├── sikma/
│   ├── models.py      ← ORM entity (Organisasi, Penyuluh, dst.)
│   ├── forms.py       ← Validasi input form Django
│   ├── views.py       ← Logika bisnis + render template/JSON
│   └── urls.py        ← Routing URL → View
├── templates/
│   └── sikma/
│       ├── geo_dashboard.html   ← Peta Leaflet + Chart.js
│       ├── rute.html            ← Analisis rute OSRM + Nominatim
│       ├── form.html            ← Template form generik
│       └── confirm_delete.html  ← Konfirmasi hapus
├── settings.py        ← Konfigurasi Django + PostGIS
├── urls_root.py       ← URL root project
└── requirements.txt   ← Dependensi Python
```

## API Endpoints

| Method | URL                           | Keterangan                            |
|--------|-------------------------------|---------------------------------------|
| GET    | `/`                           | Geo-Dashboard utama                   |
| GET    | `/rute/`                      | Halaman analisis rute                 |
| GET    | `/kepercayaan/`               | Data kepercayaan per wilayah          |
| GET    | `/api/statistik/`             | JSON statistik (untuk Chart.js)       |
| GET    | `/api/geojson/organisasi/`    | GeoJSON organisasi (untuk Leaflet)    |
| GET    | `/api/geojson/penyuluh/`      | GeoJSON penyuluh                      |
| GET    | `/api/geojson/sekolah/`       | GeoJSON sekolah                       |
| GET    | `/api/geojson/sasana/`        | GeoJSON sasana sarasehan              |
| GET    | `/organisasi/`                | Daftar organisasi                     |
| POST   | `/organisasi/tambah/`         | Tambah organisasi                     |
| POST   | `/organisasi/edit/<id>/`      | Edit organisasi                       |
| POST   | `/organisasi/hapus/<id>/`     | Hapus organisasi                      |
| GET    | `/export/organisasi/`         | Download Excel organisasi             |
| GET    | `/export/penyuluh/`           | Download Excel penyuluh               |

## Deployment Production (Nginx + Gunicorn)

```nginx
# /etc/nginx/sites-available/sikma
server {
    listen 80;
    server_name sikma.yourdomain.com;

    location /static/ { root /var/www/sikma; }
    location /geoserver/ {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
    }
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Jalankan dengan Gunicorn
gunicorn sikma_webgis.wsgi:application --bind 0.0.0.0:8000 --workers 4
```
