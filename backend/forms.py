"""
forms.py — SIKMA WebGIS
Form validasi data sebelum disimpan ke database.
Digunakan oleh views.py untuk memvalidasi input pengguna.
"""

from django import forms
from .models import (
    Organisasi, Penyuluh, Penghayat,
    Pemuka, PesertaDidik, Sekolah, SasanaSarasehan
)


# ─────────────────────────────────────────────
# FORM: ORGANISASI
# ─────────────────────────────────────────────
class OrganisasiForm(forms.ModelForm):
    class Meta:
        model  = Organisasi
        fields = [
            'no_inventarisasi', 'nama', 'alamat',
            'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'ketua', 'status'
        ]
        widgets = {
            'no_inventarisasi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'No. Inventarisasi'}),
            'nama':             forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nama Organisasi'}),
            'alamat':           forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'provinsi':         forms.TextInput(attrs={'class': 'form-control'}),
            'kabupaten':        forms.TextInput(attrs={'class': 'form-control'}),
            'kecamatan':        forms.TextInput(attrs={'class': 'form-control'}),
            'kelurahan':        forms.TextInput(attrs={'class': 'form-control'}),
            'ketua':            forms.TextInput(attrs={'class': 'form-control'}),
            'status':           forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_no_inventarisasi(self):
        value = self.cleaned_data.get('no_inventarisasi', '').strip()
        if not value:
            raise forms.ValidationError("No. Inventarisasi tidak boleh kosong.")
        return value


# ─────────────────────────────────────────────
# FORM: PENYULUH
# ─────────────────────────────────────────────
class PenyuluhForm(forms.ModelForm):
    class Meta:
        model  = Penyuluh
        fields = [
            'no_sertifikat', 'nama', 'nik', 'alamat',
            'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'pendidikan_terakhir', 'lembaga_pendidikan', 'pekerjaan',
            'status_mengajar', 'jumlah_peserta_sd', 'jumlah_peserta_smp',
            'jumlah_peserta_sma', 'jumlah_peserta_univ',
            'asal_organisasi', 'jenis_sertifikat',
            'tahun_berlaku_sertifikat', 'tempat_mengajar', 'jenis_kendaraan'
        ]
        widgets = {
            f: forms.TextInput(attrs={'class': 'form-control'})
            for f in ['no_sertifikat', 'nama', 'nik', 'provinsi', 'kabupaten',
                      'kecamatan', 'kelurahan', 'pendidikan_terakhir',
                      'lembaga_pendidikan', 'pekerjaan', 'jenis_sertifikat',
                      'tempat_mengajar', 'jenis_kendaraan']
        }

    def clean_nik(self):
        nik = self.cleaned_data.get('nik', '').strip()
        if len(nik) != 16 or not nik.isdigit():
            raise forms.ValidationError("NIK harus terdiri dari 16 digit angka.")
        return nik


# ─────────────────────────────────────────────
# FORM: PENGHAYAT
# ─────────────────────────────────────────────
class PenghayatForm(forms.ModelForm):
    class Meta:
        model  = Penghayat
        fields = [
            'nik_p', 'nama', 'jenis_kelamin', 'tanggal_lahir',
            'alamat', 'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'kepercayaan', 'asal_organisasi'
        ]
        widgets = {
            'nik_p':          forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NIK (16 digit)'}),
            'nama':           forms.TextInput(attrs={'class': 'form-control'}),
            'jenis_kelamin':  forms.Select(attrs={'class': 'form-select'}),
            'tanggal_lahir':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'alamat':         forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'provinsi':       forms.TextInput(attrs={'class': 'form-control'}),
            'kabupaten':      forms.TextInput(attrs={'class': 'form-control'}),
            'kecamatan':      forms.TextInput(attrs={'class': 'form-control'}),
            'kelurahan':      forms.TextInput(attrs={'class': 'form-control'}),
            'kepercayaan':    forms.TextInput(attrs={'class': 'form-control'}),
            'asal_organisasi':forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_nik_p(self):
        nik = self.cleaned_data.get('nik_p', '').strip()
        if len(nik) != 16 or not nik.isdigit():
            raise forms.ValidationError("NIK harus terdiri dari 16 digit angka.")
        return nik


# ─────────────────────────────────────────────
# FORM: PEMUKA
# ─────────────────────────────────────────────
class PemukaForm(forms.ModelForm):
    class Meta:
        model  = Pemuka
        fields = [
            'penghayat', 'nama', 'jenis_kelamin', 'tanggal_lahir',
            'alamat', 'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'wilayah_kerja', 'asal_organisasi', 'status',
            'tahun_mulai_menjadi', 'nomor_surat', 'tanggal_surat', 'masa_berlaku'
        ]
        widgets = {
            'tanggal_lahir': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'tanggal_surat': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'masa_berlaku':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


# ─────────────────────────────────────────────
# FORM: PESERTA DIDIK
# ─────────────────────────────────────────────
class PesertaDidikForm(forms.ModelForm):
    class Meta:
        model  = PesertaDidik
        fields = [
            'nisn', 'nama', 'jenis_kelamin', 'tanggal_lahir',
            'alamat', 'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'tingkat_kelas', 'lembaga_pendidikan', 'asal_organisasi', 'penghayat'
        ]
        widgets = {
            'nisn':          forms.TextInput(attrs={'class': 'form-control'}),
            'nama':          forms.TextInput(attrs={'class': 'form-control'}),
            'tanggal_lahir': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'jenis_kelamin': forms.Select(attrs={'class': 'form-select'}),
            'tingkat_kelas': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ─────────────────────────────────────────────
# FORM: SEKOLAH
# ─────────────────────────────────────────────
class SekolahForm(forms.ModelForm):
    class Meta:
        model  = Sekolah
        fields = [
            'npsn', 'nama', 'alamat',
            'provinsi', 'kabupaten', 'kecamatan', 'kelurahan', 'tingkat'
        ]
        widgets = {
            'npsn':      forms.TextInput(attrs={'class': 'form-control'}),
            'nama':      forms.TextInput(attrs={'class': 'form-control'}),
            'alamat':    forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'tingkat':   forms.Select(attrs={'class': 'form-select'}),
            'provinsi':  forms.TextInput(attrs={'class': 'form-control'}),
            'kabupaten': forms.TextInput(attrs={'class': 'form-control'}),
            'kecamatan': forms.TextInput(attrs={'class': 'form-control'}),
            'kelurahan': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ─────────────────────────────────────────────
# FORM: SASANA SARASEHAN
# ─────────────────────────────────────────────
class SasanaSarasehanForm(forms.ModelForm):
    class Meta:
        model  = SasanaSarasehan
        fields = [
            'nama', 'asal_organisasi', 'luas', 'alamat',
            'provinsi', 'kabupaten', 'kecamatan', 'kelurahan',
            'longitude', 'latitude'
        ]
        widgets = {
            'nama':      forms.TextInput(attrs={'class': 'form-control'}),
            'luas':      forms.NumberInput(attrs={'class': 'form-control'}),
            'alamat':    forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'latitude':  forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
        }
