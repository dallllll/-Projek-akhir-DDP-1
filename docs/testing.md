# Dokumentasi Pengujian StudyBuddy

## Tujuan

Pengujian dilakukan untuk memastikan fitur utama
StudyBuddy berjalan sesuai rancangan.

Pengujian otomatis menggunakan data pengujian yang
terpisah dari data pengguna sebenarnya.

## Hasil Pengujian

| File | Jumlah Test | Hasil |
|---|---:|---|
| test_posts.py | 16 | PASS |
| test_explore.py | 15 | PASS |
| test_my_sessions.py | 8 | PASS |
| test_dashboard.py | 6 | PASS |
| test_toasts.py | 8 | PASS |
| test_profiles.py | 8 | PASS |
| test_study_time.py | 7 | PASS |
| **Total** | **68** | **PASS** |

Seluruh 68 pengujian otomatis berhasil dijalankan
pada lingkungan pengembangan lokal.

## Cakupan Pengujian

- Posts: validasi input, CRUD, hak akses, dan lokasi.
- Explore: pencarian, filter, join, leave, dan kapasitas.
- My Sessions: pengelolaan sesi dan keanggotaan.
- Dashboard: statistik dan jadwal mendatang.
- Toasts: notifikasi keberhasilan dan kegagalan.
- Profile: privasi peserta dan validasi nama akun.
- Study Time: format WIB dan validasi jadwal.

## Menjalankan Pengujian

Pastikan seluruh dependensi sudah terinstal.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_posts.py
.\.venv\Scripts\python.exe test_explore.py
.\.venv\Scripts\python.exe test_my_sessions.py
.\.venv\Scripts\python.exe test_dashboard.py
.\.venv\Scripts\python.exe test_toasts.py
.\.venv\Scripts\python.exe test_profiles.py
.\.venv\Scripts\python.exe test_study_time.py
```

## Pengujian Manual

- Autentikasi SSO UI.
- Navigasi antarhalaman.
- Light Mode dan Dark Mode.
- Formulir pembuatan sesi.
- Modal konfirmasi.
- Tampilan responsif.

## Kesimpulan

Seluruh 68 pengujian otomatis berhasil tanpa kegagalan
pada pengujian terakhir. Pengujian perlu dijalankan
kembali apabila terdapat perubahan kode aplikasi.
## Updated Testing Coverage

| Test | Jumlah |
|---|---:|
| Fitur awal | 68 |
| Bookmark | 8 |
| Calendar | 4 |
| Advanced Explore | 9 |
| Total | 89 |
