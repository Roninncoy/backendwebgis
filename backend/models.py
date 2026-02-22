"""
models.py — SIKMA WebGIS
Representasi tabel-tabel dalam PostgreSQL/PostGIS.
Setiap model merupakan ORM yang dipetakan ke entitas spasial.
"""

from django.contrib.gis.db import models


# ─────────────────────────────────────────────
# 1. ORGANISASI
# ─────────────────────────────────────────────
class Organisasi(models.Model):
    no_inventarisasi = models.CharField(max_length=50, primary_key=True)
    nama             = models.CharField(max_length=255)
    alamat           = models.TextField()
    provinsi         = models.CharField(max_length=100)
    kabupaten        = models.CharField(max_length=100)
    kecamatan        = models.CharField(max_length=100)
    kelurahan        = models.CharField(max_length=100)
    ketua            = models.CharField(max_length=255)
    status           = models.CharField(max_length=50, choices=[
        ('Aktif', 'Aktif'), ('Non-Aktif', 'Non-Aktif')
    ])
    geom             = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'organisasi'
        verbose_name_plural = 'Organisasi'

    def __str__(self):
        return self.nama


# ─────────────────────────────────────────────
# 2. PENYULUH
# ─────────────────────────────────────────────
class Penyuluh(models.Model):
    id_penyuluh              = models.AutoField(primary_key=True)
    no_sertifikat            = models.CharField(max_length=100, unique=True)
    nama                     = models.CharField(max_length=255)
    nik                      = models.CharField(max_length=16, unique=True)
    alamat                   = models.TextField()
    provinsi                 = models.CharField(max_length=100)
    kabupaten                = models.CharField(max_length=100)
    kecamatan                = models.CharField(max_length=100)
    kelurahan                = models.CharField(max_length=100)
    pendidikan_terakhir      = models.CharField(max_length=100)
    lembaga_pendidikan       = models.CharField(max_length=255)
    pekerjaan                = models.CharField(max_length=100)
    status_mengajar          = models.CharField(max_length=50)
    jumlah_peserta_sd        = models.IntegerField(default=0)
    jumlah_peserta_smp       = models.IntegerField(default=0)
    jumlah_peserta_sma       = models.IntegerField(default=0)
    jumlah_peserta_univ      = models.IntegerField(default=0)
    asal_organisasi          = models.ForeignKey(
        Organisasi, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='asal_organisasi', to_field='no_inventarisasi'
    )
    jenis_sertifikat         = models.CharField(max_length=100)
    tahun_berlaku_sertifikat = models.IntegerField(null=True, blank=True)
    tempat_mengajar          = models.CharField(max_length=255)
    jenis_kendaraan          = models.CharField(max_length=100, blank=True)
    geom                     = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'penyuluh'

    def __str__(self):
        return f"{self.nama} ({self.no_sertifikat})"


# ─────────────────────────────────────────────
# 3. PENGHAYAT
# ─────────────────────────────────────────────
class Penghayat(models.Model):
    nik_p           = models.CharField(max_length=16, primary_key=True)
    nama            = models.CharField(max_length=255)
    jenis_kelamin   = models.CharField(max_length=10, choices=[
        ('L', 'Laki-laki'), ('P', 'Perempuan')
    ])
    tanggal_lahir   = models.DateField()
    alamat          = models.TextField()
    provinsi        = models.CharField(max_length=100)
    kabupaten       = models.CharField(max_length=100)
    kecamatan       = models.CharField(max_length=100)
    kelurahan       = models.CharField(max_length=100)
    kepercayaan     = models.CharField(max_length=255)
    asal_organisasi = models.ForeignKey(
        Organisasi, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='asal_organisasi', to_field='no_inventarisasi'
    )
    geom            = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'penghayat'

    def __str__(self):
        return self.nama


# ─────────────────────────────────────────────
# 4. PEMUKA
# ─────────────────────────────────────────────
class Pemuka(models.Model):
    id_pemuka           = models.AutoField(primary_key=True)
    penghayat           = models.ForeignKey(
        Penghayat, on_delete=models.CASCADE,
        db_column='nik', to_field='nik_p'
    )
    nama                = models.CharField(max_length=255)
    jenis_kelamin       = models.CharField(max_length=10)
    tanggal_lahir       = models.DateField()
    alamat              = models.TextField()
    provinsi            = models.CharField(max_length=100)
    kabupaten           = models.CharField(max_length=100)
    kecamatan           = models.CharField(max_length=100)
    kelurahan           = models.CharField(max_length=100)
    wilayah_kerja       = models.CharField(max_length=255)
    asal_organisasi     = models.ForeignKey(
        Organisasi, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='asal_organisasi', to_field='no_inventarisasi'
    )
    status              = models.CharField(max_length=50)
    tahun_mulai_menjadi = models.IntegerField(null=True, blank=True)
    nomor_surat         = models.CharField(max_length=100, blank=True)
    tanggal_surat       = models.DateField(null=True, blank=True)
    masa_berlaku        = models.DateField(null=True, blank=True)
    geom                = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'pemuka'

    def __str__(self):
        return self.nama


# ─────────────────────────────────────────────
# 5. PESERTA DIDIK
# ─────────────────────────────────────────────
class PesertaDidik(models.Model):
    nisn                = models.CharField(max_length=20, primary_key=True)
    nama                = models.CharField(max_length=255)
    jenis_kelamin       = models.CharField(max_length=10)
    tanggal_lahir       = models.DateField()
    alamat              = models.TextField()
    provinsi            = models.CharField(max_length=100)
    kabupaten           = models.CharField(max_length=100)
    kecamatan           = models.CharField(max_length=100)
    kelurahan           = models.CharField(max_length=100)
    tingkat_kelas       = models.CharField(max_length=20)
    lembaga_pendidikan  = models.CharField(max_length=255)
    asal_organisasi     = models.ForeignKey(
        Organisasi, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='asal_organisasi', to_field='no_inventarisasi'
    )
    penghayat           = models.ForeignKey(
        Penghayat, on_delete=models.CASCADE,
        db_column='nik', to_field='nik_p'
    )
    geom                = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'peserta_didik'

    def __str__(self):
        return f"{self.nama} ({self.nisn})"


# ─────────────────────────────────────────────
# 6. SEKOLAH
# ─────────────────────────────────────────────
class Sekolah(models.Model):
    npsn        = models.CharField(max_length=20, primary_key=True)
    nama        = models.CharField(max_length=255)
    alamat      = models.TextField()
    provinsi    = models.CharField(max_length=100)
    kabupaten   = models.CharField(max_length=100)
    kecamatan   = models.CharField(max_length=100)
    kelurahan   = models.CharField(max_length=100)
    tingkat     = models.CharField(max_length=50, choices=[
        ('SD', 'SD'), ('SMP', 'SMP'), ('SMA', 'SMA'), ('Universitas', 'Universitas')
    ])
    geom        = models.PointField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'sekolah'

    def __str__(self):
        return f"{self.nama} ({self.npsn})"


# ─────────────────────────────────────────────
# 7. SASANA SARASEHAN
# ─────────────────────────────────────────────
class SasanaSarasehan(models.Model):
    id              = models.AutoField(primary_key=True)
    nama            = models.CharField(max_length=255)
    asal_organisasi = models.ForeignKey(
        Organisasi, on_delete=models.SET_NULL, null=True, blank=True,
        db_column='asal_organisasi', to_field='no_inventarisasi'
    )
    luas            = models.FloatField(null=True, blank=True)
    alamat          = models.TextField()
    provinsi        = models.CharField(max_length=100)
    kabupaten       = models.CharField(max_length=100)
    kecamatan       = models.CharField(max_length=100)
    kelurahan       = models.CharField(max_length=100)
    longitude       = models.FloatField()
    latitude        = models.FloatField()
    geom            = models.PointField(srid=4326, null=True, blank=True)

    class Meta:
        db_table = 'sasana_sarasehan'

    def __str__(self):
        return self.nama
