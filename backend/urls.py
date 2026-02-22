"""
urls.py — SIKMA WebGIS
Pemetaan URL → View Function (sesuai diagram alir Django).

  Alur:
  Browser → URL Request → urls.py → views.py → (models + forms)
                                               → Template HTML
"""

from django.urls import path
from . import views

urlpatterns = [

    # ── HALAMAN UTAMA ────────────────────────────────────────
    path('',              views.geo_dashboard,         name='geo_dashboard'),
    path('rute/',         views.rute_view,              name='rute'),
    path('kepercayaan/',  views.data_kepercayaan_view,  name='data_kepercayaan'),

    # ── API: STATISTIK JSON (dikonsumsi Chart.js) ────────────
    path('api/statistik/',                views.api_statistik,          name='api_statistik'),

    # ── API: GEOJSON (dikonsumsi Leaflet) ────────────────────
    path('api/geojson/organisasi/',       views.api_geojson_organisasi, name='api_geojson_organisasi'),
    path('api/geojson/penyuluh/',         views.api_geojson_penyuluh,   name='api_geojson_penyuluh'),
    path('api/geojson/sekolah/',          views.api_geojson_sekolah,    name='api_geojson_sekolah'),
    path('api/geojson/sasana/',           views.api_geojson_sasana,     name='api_geojson_sasana'),

    # ── CRUD: ORGANISASI ─────────────────────────────────────
    path('organisasi/',                   views.organisasi_list,   name='organisasi_list'),
    path('organisasi/tambah/',            views.organisasi_create, name='organisasi_create'),
    path('organisasi/edit/<str:pk>/',     views.organisasi_update, name='organisasi_update'),
    path('organisasi/hapus/<str:pk>/',    views.organisasi_delete, name='organisasi_delete'),

    # ── CRUD: PENYULUH ───────────────────────────────────────
    path('penyuluh/',                     views.penyuluh_list,   name='penyuluh_list'),
    path('penyuluh/tambah/',              views.penyuluh_create, name='penyuluh_create'),
    path('penyuluh/edit/<int:pk>/',       views.penyuluh_update, name='penyuluh_update'),
    path('penyuluh/hapus/<int:pk>/',      views.penyuluh_delete, name='penyuluh_delete'),

    # ── CRUD: PENGHAYAT ──────────────────────────────────────
    path('penghayat/',                    views.penghayat_list,   name='penghayat_list'),
    path('penghayat/tambah/',             views.penghayat_create, name='penghayat_create'),
    path('penghayat/edit/<str:pk>/',      views.penghayat_update, name='penghayat_update'),
    path('penghayat/hapus/<str:pk>/',     views.penghayat_delete, name='penghayat_delete'),

    # ── EKSPOR EXCEL ─────────────────────────────────────────
    path('export/organisasi/',  views.export_organisasi_excel,  name='export_organisasi'),
    path('export/penyuluh/',    views.export_penyuluh_excel,    name='export_penyuluh'),
    path('export/penghayat/',   views.export_penghayat_excel,   name='export_penghayat'),
    path('export/sekolah/',     views.export_sekolah_excel,     name='export_sekolah'),
]
