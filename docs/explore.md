# Explore Study Sessions

## Tujuan

Fitur Explore membantu mahasiswa Fasilkom UI menemukan
sesi belajar yang sesuai dengan kebutuhan mereka.

## Fitur Utama

- Menampilkan daftar sesi belajar.
- Pencarian berdasarkan mata kuliah.
- Filter berdasarkan mode Online dan Offline.
- Kombinasi pencarian dan filter.
- Informasi jadwal, lokasi, kapasitas, dan status sesi.
- Bergabung dan keluar dari sesi belajar.

## Struktur File

| File | Fungsi |
|---|---|
| explore.py | Logika pencarian, filter, join, dan leave |
| templates/explore.html | Tampilan halaman Explore |
| static/explore.css | Desain halaman Explore |
| database.py | Akses database SQLite |
| test_explore.py | Pengujian fitur Explore |

## Cara Kerja

Ketika pengguna membuka halaman Explore, Flask mengambil
data sesi belajar dari database SQLite.

Jika pengguna memasukkan kata kunci atau memilih filter,
program akan menyesuaikan query database berdasarkan
input tersebut.

Hasil pencarian kemudian dikirim ke template HTML
untuk ditampilkan kepada pengguna.

## Validasi Join Session

Sebelum pengguna bergabung, sistem memastikan bahwa:

- Pengguna sudah login.
- Sesi yang dipilih tersedia.
- Status sesi masih terbuka.
- Kapasitas peserta belum penuh.
- Pengguna belum bergabung sebelumnya.

Pembuat sesi tidak dapat meninggalkan sesi miliknya
sendiri.

Dengan validasi tersebut, data peserta dan kapasitas
sesi dapat tetap konsisten.

## Manfaat

Fitur Explore mempermudah mahasiswa menemukan teman
belajar berdasarkan mata kuliah, jadwal, dan mode
belajar yang sesuai dengan kebutuhan mereka.