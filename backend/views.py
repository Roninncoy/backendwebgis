"""
views.py — SIKMA WebGIS
Menangani HTTP Request dari urls.py, berinteraksi dengan models.py
dan forms.py, lalu mengembalikan HTTP Response (HTML / JSON).

Alur (sesuai diagram):
  URL Request → urls.py → views.py → models.py ↔ PostgreSQL/PostGIS
                                   → forms.py   (validasi input)
                                   → template   (HTML response)
                          ↑
                       GeoServer (WMS/WFS untuk layer peta)
"""

import json
import openpyxl
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Q
from django.contrib.gis.serializers import geojson as gj_serializer
from django.core.serializers import serialize

from .models import (
    Organisasi, Penyuluh, Penghayat,
    Pemuka, PesertaDidik, Sekolah, SasanaSarasehan
)
from .forms import (
    OrganisasiForm, PenyuluhForm, PenghayatForm,
    PemukaForm, PesertaDidikForm, SekolahForm, SasanaSarasehanForm
)

# ──────────────────────────────────────────────────────────────
# KONFIGURASI GEOSERVER
# ──────────────────────────────────────────────────────────────
GEOSERVER_URL  = "http://localhost:8080/geoserver"
GEOSERVER_WMS  = f"{GEOSERVER_URL}/sikma/wms"
GEOSERVER_WFS  = f"{GEOSERVER_URL}/sikma/wfs"


# ══════════════════════════════════════════════════════════════
# HALAMAN UTAMA: GEO-DASHBOARD
# Menampilkan peta interaktif + statistik nasional
# ══════════════════════════════════════════════════════════════
def geo_dashboard(request):
    """
    Halaman Geo-Dashboard: peta Leaflet + statistik agregat.
    Panel kiri → statistik; Panel kanan → peta WMS dari GeoServer.
    """
    # Statistik agregat nasional
    stats = {
        'total_organisasi':   Organisasi.objects.count(),
        'organisasi_aktif':   Organisasi.objects.filter(status='Aktif').count(),
        'total_penyuluh':     Penyuluh.objects.count(),
        'total_penghayat':    Penghayat.objects.count(),
        'total_pemuka':       Pemuka.objects.count(),
        'total_peserta_didik':PesertaDidik.objects.count(),
        'total_sekolah':      Sekolah.objects.count(),
        'total_sasana':       SasanaSarasehan.objects.count(),
    }

    # Distribusi peserta didik per tingkat kelas (untuk Chart.js)
    distribusi_peserta = list(
        PesertaDidik.objects
        .values('tingkat_kelas')
        .annotate(jumlah=Count('nisn'))
        .order_by('tingkat_kelas')
    )

    # Distribusi organisasi per provinsi (top 10)
    distribusi_organisasi = list(
        Organisasi.objects
        .values('provinsi')
        .annotate(jumlah=Count('no_inventarisasi'))
        .order_by('-jumlah')[:10]
    )

    context = {
        'stats':                  stats,
        'distribusi_peserta':     json.dumps(distribusi_peserta),
        'distribusi_organisasi':  json.dumps(distribusi_organisasi),
        'geoserver_wms':          GEOSERVER_WMS,
        'geoserver_wfs':          GEOSERVER_WFS,
    }
    return render(request, 'sikma/geo_dashboard.html', context)


# ══════════════════════════════════════════════════════════════
# HALAMAN: ANALISIS RUTE
# Menggunakan Leaflet Routing Machine + OSRM + Nominatim
# ══════════════════════════════════════════════════════════════
def rute_view(request):
    """
    Halaman Analisis Rute.
    Frontend menggunakan Nominatim (geocoding) + OSRM (routing).
    """
    return render(request, 'sikma/rute.html', {
        'geoserver_wms': GEOSERVER_WMS,
    })


# ══════════════════════════════════════════════════════════════
# HALAMAN: DATA KEPERCAYAAN
# Menampilkan akumulasi data berdasarkan administrasi
# ══════════════════════════════════════════════════════════════
def data_kepercayaan_view(request):
    """
    Halaman Data Kepercayaan — akumulasi per wilayah administrasi.
    """
    provinsi_filter = request.GET.get('provinsi', '')

    qs_org   = Organisasi.objects.all()
    qs_peny  = Penyuluh.objects.all()
    qs_peng  = Penghayat.objects.all()
    qs_pemuka = Pemuka.objects.all()

    if provinsi_filter:
        qs_org    = qs_org.filter(provinsi__icontains=provinsi_filter)
        qs_peny   = qs_peny.filter(provinsi__icontains=provinsi_filter)
        qs_peng   = qs_peng.filter(provinsi__icontains=provinsi_filter)
        qs_pemuka = qs_pemuka.filter(provinsi__icontains=provinsi_filter)

    # Daftar provinsi unik untuk dropdown filter
    provinsi_list = list(
        Organisasi.objects.values_list('provinsi', flat=True).distinct().order_by('provinsi')
    )

    context = {
        'organisasi':     qs_org,
        'penyuluh':       qs_peny,
        'penghayat':      qs_peng,
        'pemuka':         qs_pemuka,
        'provinsi_list':  provinsi_list,
        'provinsi_filter':provinsi_filter,
        'geoserver_wms':  GEOSERVER_WMS,
    }
    return render(request, 'sikma/data_kepercayaan.html', context)


# ══════════════════════════════════════════════════════════════
# API: STATISTIK JSON  (dikonsumsi Chart.js di frontend)
# ══════════════════════════════════════════════════════════════
def api_statistik(request):
    """
    Endpoint JSON untuk Chart.js di halaman Geo-Dashboard.
    GET /api/statistik/
    """
    data = {
        'organisasi': {
            'total':   Organisasi.objects.count(),
            'aktif':   Organisasi.objects.filter(status='Aktif').count(),
            'nonaktif':Organisasi.objects.filter(status='Non-Aktif').count(),
        },
        'penyuluh':     {'total': Penyuluh.objects.count()},
        'penghayat':    {'total': Penghayat.objects.count()},
        'pemuka':       {'total': Pemuka.objects.count()},
        'peserta_didik':{'total': PesertaDidik.objects.count()},
        'sekolah':      {'total': Sekolah.objects.count()},
        'sasana':       {'total': SasanaSarasehan.objects.count()},
        # Data untuk chart batang: peserta per tingkat kelas
        'peserta_per_tingkat': list(
            PesertaDidik.objects
            .values('tingkat_kelas')
            .annotate(jumlah=Count('nisn'))
        ),
        # Data untuk chart pie: organisasi per provinsi (top 5)
        'organisasi_per_provinsi': list(
            Organisasi.objects
            .values('provinsi')
            .annotate(jumlah=Count('no_inventarisasi'))
            .order_by('-jumlah')[:5]
        ),
    }
    return JsonResponse(data)


# ══════════════════════════════════════════════════════════════
# API: GEOJSON  (dikonsumsi Leaflet WFS di frontend)
# ══════════════════════════════════════════════════════════════
def api_geojson_organisasi(request):
    """
    Endpoint GeoJSON untuk layer Organisasi di peta Leaflet.
    GET /api/geojson/organisasi/
    """
    qs = Organisasi.objects.exclude(geom__isnull=True)
    geojson_data = serialize('geojson', qs,
                             geometry_field='geom',
                             fields=['nama', 'status', 'provinsi', 'ketua'])
    return HttpResponse(geojson_data, content_type='application/json')


def api_geojson_penyuluh(request):
    """
    Endpoint GeoJSON untuk layer Penyuluh di peta Leaflet.
    GET /api/geojson/penyuluh/
    """
    qs = Penyuluh.objects.exclude(geom__isnull=True)
    geojson_data = serialize('geojson', qs,
                             geometry_field='geom',
                             fields=['nama', 'no_sertifikat', 'provinsi', 'status_mengajar'])
    return HttpResponse(geojson_data, content_type='application/json')


def api_geojson_sekolah(request):
    """
    Endpoint GeoJSON untuk layer Sekolah (Point) di peta Leaflet.
    GET /api/geojson/sekolah/
    """
    qs = Sekolah.objects.exclude(geom__isnull=True)
    geojson_data = serialize('geojson', qs,
                             geometry_field='geom',
                             fields=['nama', 'tingkat', 'provinsi', 'npsn'])
    return HttpResponse(geojson_data, content_type='application/json')


def api_geojson_sasana(request):
    """
    Endpoint GeoJSON untuk layer Sasana Sarasehan (Point).
    GET /api/geojson/sasana/
    """
    qs = SasanaSarasehan.objects.exclude(geom__isnull=True)
    geojson_data = serialize('geojson', qs,
                             geometry_field='geom',
                             fields=['nama', 'provinsi', 'luas'])
    return HttpResponse(geojson_data, content_type='application/json')


# ══════════════════════════════════════════════════════════════
# CRUD: ORGANISASI
# ══════════════════════════════════════════════════════════════
def organisasi_list(request):
    qs = Organisasi.objects.all().order_by('nama')
    return render(request, 'sikma/organisasi_list.html', {'organisasi_list': qs})


def organisasi_create(request):
    form = OrganisasiForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('organisasi_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Tambah Organisasi', 'back_url': 'organisasi_list'
    })


def organisasi_update(request, pk):
    obj  = get_object_or_404(Organisasi, pk=pk)
    form = OrganisasiForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('organisasi_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Edit Organisasi', 'back_url': 'organisasi_list'
    })


def organisasi_delete(request, pk):
    obj = get_object_or_404(Organisasi, pk=pk)
    if request.method == 'POST':
        obj.delete()
        return redirect('organisasi_list')
    return render(request, 'sikma/confirm_delete.html', {'obj': obj})


# ══════════════════════════════════════════════════════════════
# CRUD: PENYULUH
# ══════════════════════════════════════════════════════════════
def penyuluh_list(request):
    qs = Penyuluh.objects.select_related('asal_organisasi').all()
    return render(request, 'sikma/penyuluh_list.html', {'penyuluh_list': qs})


def penyuluh_create(request):
    form = PenyuluhForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('penyuluh_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Tambah Penyuluh', 'back_url': 'penyuluh_list'
    })


def penyuluh_update(request, pk):
    obj  = get_object_or_404(Penyuluh, pk=pk)
    form = PenyuluhForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('penyuluh_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Edit Penyuluh', 'back_url': 'penyuluh_list'
    })


def penyuluh_delete(request, pk):
    obj = get_object_or_404(Penyuluh, pk=pk)
    if request.method == 'POST':
        obj.delete()
        return redirect('penyuluh_list')
    return render(request, 'sikma/confirm_delete.html', {'obj': obj})


# ══════════════════════════════════════════════════════════════
# CRUD: PENGHAYAT
# ══════════════════════════════════════════════════════════════
def penghayat_list(request):
    qs = Penghayat.objects.select_related('asal_organisasi').all()
    return render(request, 'sikma/penghayat_list.html', {'penghayat_list': qs})


def penghayat_create(request):
    form = PenghayatForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('penghayat_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Tambah Penghayat', 'back_url': 'penghayat_list'
    })


def penghayat_update(request, pk):
    obj  = get_object_or_404(Penghayat, pk=pk)
    form = PenghayatForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('penghayat_list')
    return render(request, 'sikma/form.html', {
        'form': form, 'judul': 'Edit Penghayat', 'back_url': 'penghayat_list'
    })


def penghayat_delete(request, pk):
    obj = get_object_or_404(Penghayat, pk=pk)
    if request.method == 'POST':
        obj.delete()
        return redirect('penghayat_list')
    return render(request, 'sikma/confirm_delete.html', {'obj': obj})


# ══════════════════════════════════════════════════════════════
# EKSPOR EXCEL  (menggunakan openpyxl)
# ══════════════════════════════════════════════════════════════
def _build_excel_response(wb: openpyxl.Workbook, filename: str) -> HttpResponse:
    """Helper: kembalikan workbook openpyxl sebagai HTTP response download."""
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response


def export_organisasi_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Data Organisasi'
    headers = ['No. Inventarisasi', 'Nama', 'Alamat', 'Provinsi',
               'Kabupaten', 'Kecamatan', 'Kelurahan', 'Ketua', 'Status']
    ws.append(headers)
    for org in Organisasi.objects.all().values_list(
        'no_inventarisasi', 'nama', 'alamat', 'provinsi',
        'kabupaten', 'kecamatan', 'kelurahan', 'ketua', 'status'
    ):
        ws.append(list(org))
    return _build_excel_response(wb, 'organisasi.xlsx')


def export_penyuluh_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Data Penyuluh'
    headers = ['No. Sertifikat', 'Nama', 'NIK', 'Alamat', 'Provinsi',
               'Kabupaten', 'Kecamatan', 'Kelurahan', 'Pekerjaan',
               'Status Mengajar', 'Tempat Mengajar']
    ws.append(headers)
    for p in Penyuluh.objects.all().values_list(
        'no_sertifikat', 'nama', 'nik', 'alamat', 'provinsi',
        'kabupaten', 'kecamatan', 'kelurahan', 'pekerjaan',
        'status_mengajar', 'tempat_mengajar'
    ):
        ws.append(list(p))
    return _build_excel_response(wb, 'penyuluh.xlsx')


def export_penghayat_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Data Penghayat'
    headers = ['NIK', 'Nama', 'Jenis Kelamin', 'Tanggal Lahir',
               'Alamat', 'Provinsi', 'Kabupaten', 'Kepercayaan']
    ws.append(headers)
    for p in Penghayat.objects.all().values_list(
        'nik_p', 'nama', 'jenis_kelamin', 'tanggal_lahir',
        'alamat', 'provinsi', 'kabupaten', 'kepercayaan'
    ):
        ws.append([str(v) for v in p])
    return _build_excel_response(wb, 'penghayat.xlsx')


def export_sekolah_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Data Sekolah'
    headers = ['NPSN', 'Nama', 'Tingkat', 'Alamat',
               'Provinsi', 'Kabupaten', 'Kecamatan', 'Kelurahan']
    ws.append(headers)
    for s in Sekolah.objects.all().values_list(
        'npsn', 'nama', 'tingkat', 'alamat',
        'provinsi', 'kabupaten', 'kecamatan', 'kelurahan'
    ):
        ws.append(list(s))
    return _build_excel_response(wb, 'sekolah.xlsx')
