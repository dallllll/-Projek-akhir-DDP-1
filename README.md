# StudyBuddy — Fasilkom UI

> Study together, grow together.

StudyBuddy adalah aplikasi web untuk membantu mahasiswa Fasilkom Universitas Indonesia menemukan teman belajar, membuat sesi belajar bersama, dan mengelola kegiatan belajar secara terorganisasi.

Aplikasi ini dikembangkan sebagai Proyek Akhir Dasar-Dasar Pemrograman 1 (DDP 1).

## Latar Belakang

Mahasiswa sering membutuhkan teman belajar untuk memahami materi perkuliahan, mengerjakan latihan, dan mempersiapkan ujian.

Namun, menemukan teman belajar yang memiliki mata kuliah, jadwal, dan kebutuhan belajar yang sesuai tidak selalu mudah.

StudyBuddy menyediakan tempat terpusat bagi mahasiswa untuk membuat dan menemukan sesi belajar bersama.

## Tujuan

- Mempermudah mahasiswa menemukan teman belajar.
- Memfasilitasi pembuatan sesi belajar bersama.
- Menyediakan informasi jadwal dan kapasitas peserta.
- Menerapkan konsep pemrograman Python dalam aplikasi web.

## Fitur Utama

| Fitur | Deskripsi |
|---|---|
| SSO UI | Login menggunakan akun Universitas Indonesia |
| Dashboard | Statistik dan jadwal belajar mendatang |
| Explore | Pencarian dan filter sesi belajar |
| Create Post | Membuat sesi belajar baru |
| Smart Location | Lokasi berdasarkan mode belajar |
| Join & Leave | Bergabung dan keluar dari sesi |
| My Sessions | Mengelola sesi yang dibuat dan diikuti |
| Edit & Delete | Mengubah dan menghapus sesi |
| Close & Reopen | Mengatur status pendaftaran |
| Profile | Mengatur nama akun dan privasi |
| WIB Schedule | Menampilkan jadwal dalam WIB |
| Dark Mode | Tema terang dan gelap |
| Responsive Design | Tampilan adaptif pada berbagai perangkat |
| Toast Notification | Notifikasi hasil tindakan |
| Confirmation Modal | Konfirmasi sebelum tindakan tertentu |

## Teknologi

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman utama |
| Flask | Framework aplikasi web |
| SQLite | Penyimpanan data |
| Jinja2 | Menghubungkan data Python dengan HTML |
| HTML | Struktur halaman |
| CSS | Desain antarmuka |
| JavaScript | Interaksi pengguna |
| CAS SSO UI | Autentikasi pengguna |
| Git dan GitHub | Version control dan kolaborasi |

## Penerapan Konsep Baru

### Flask

Flask digunakan untuk menghubungkan permintaan pengguna dengan fungsi Python melalui routing.

Program dibagi menjadi beberapa modul menggunakan Blueprint agar kode lebih mudah dikelola.

### SQLite

SQLite digunakan untuk menyimpan data pengguna, sesi belajar, keanggotaan, dan profil secara persisten.

SQLite dipilih karena sederhana dan tidak memerlukan server database terpisah.

### CAS SSO UI

Autentikasi menggunakan sistem Single Sign-On UI.

Pengguna memasukkan kredensial pada halaman resmi SSO UI. StudyBuddy menerima dan memvalidasi tiket autentikasi untuk membuat sesi login pengguna.

### Jinja2

Jinja2 digunakan untuk menampilkan data dari backend Python ke halaman HTML secara dinamis.

## Arsitektur Program

```mermaid
flowchart TD
    A[Browser] --> B[Flask]
    B --> C[Authentication]
    B --> D[Dashboard]
    B --> E[Session Management]
    B --> F[Explore]
    C --> G[(SQLite)]
    D --> G
    E --> G
    F --> G
    B --> H[HTML dan Jinja2]
    H --> A
```

## Struktur Repository

```text
-Projek-akhir-DDP-1/
├── docs/
├── static/
├── templates/
├── app.py
├── auth.py
├── database.py
├── dashboard.py
├── explore.py
├── posts.py
├── study_time.py
├── test_posts.py
├── test_explore.py
├── test_my_sessions.py
├── test_dashboard.py
├── test_toasts.py
├── test_profiles.py
├── test_study_time.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Pembagian Modul

| Modul | Tanggung Jawab |
|---|---|
| app.py | Inisialisasi dan konfigurasi Flask |
| auth.py | Autentikasi SSO UI |
| database.py | Koneksi dan struktur database |
| dashboard.py | Statistik dan jadwal mendatang |
| explore.py | Pencarian, filter, join, dan leave |
| posts.py | Pengelolaan sesi dan profil |
| study_time.py | Validasi dan format jadwal WIB |
| templates/ | Template halaman HTML |
| static/ | CSS dan JavaScript |
| docs/ | Dokumentasi proyek |

## Instalasi

Pastikan Python dan Git telah terpasang.

### 1. Clone Repository

```powershell
git clone https://github.com/dallllll/-Projek-akhir-DDP-1.git
cd "-Projek-akhir-DDP-1"
```

### 2. Membuat Virtual Environment

```powershell
python -m venv .venv
```

### 3. Menginstal Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Konfigurasi Environment

Buat secret key menggunakan perintah berikut:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Buat file bernama `.env` pada folder utama proyek.

Isi dengan konfigurasi berikut:

```dotenv
SECRET_KEY=ganti_dengan_secret_key_acak
SSO_SERVICE_URL=http://127.0.0.1:5000/sso/callback
```

Ganti nilai SECRET_KEY dengan hasil dari perintah sebelumnya.

Jangan membagikan secret key atau memasukkan file `.env` ke GitHub.

### 5. Menjalankan Aplikasi

```powershell
.\.venv\Scripts\python.exe app.py
```

Buka browser dan akses:

http://127.0.0.1:5000

Database akan dibuat secara otomatis apabila belum tersedia.

Aplikasi dijalankan secara lokal. Pengguna memerlukan koneksi internet dan akun SSO UI untuk melakukan login.

Untuk menghentikan aplikasi, tekan Ctrl + C.

## Alur Penggunaan

1. Login menggunakan SSO UI.
2. Lihat ringkasan kegiatan pada Dashboard.
3. Cari sesi melalui Explore.
4. Bergabung dengan sesi atau buat sesi sendiri.
5. Kelola sesi melalui My Sessions.
6. Atur preferensi nama akun melalui Profile.
7. Logout setelah selesai menggunakan aplikasi.

## Struktur Database

StudyBuddy menggunakan empat tabel utama:

| Tabel | Fungsi |
|---|---|
| users | Menyimpan identitas pengguna |
| study_sessions | Menyimpan informasi sesi belajar |
| participants | Menghubungkan pengguna dengan sesi |
| user_profiles | Menyimpan nama akun dan pengaturan privasi |

Satu pengguna dapat mengikuti beberapa sesi belajar, dan satu sesi dapat memiliki beberapa peserta.

Pembuat sesi otomatis terdaftar sebagai peserta pertama.

Penghapusan sesi juga menghapus data keanggotaan terkait melalui foreign key dengan ON DELETE CASCADE.

## Validasi dan Keamanan

- Autentikasi menggunakan CAS SSO UI.
- Validasi tiket autentikasi.
- Perlindungan CSRF pada tindakan yang mengubah data.
- Pemeriksaan hak akses pemilik sesi.
- Penggunaan parameter SQL pada query database.
- Validasi kapasitas antara 2 sampai 20 peserta.
- Pencegahan join ganda.
- Pencegahan join pada sesi penuh atau tertutup.
- Validasi jadwal belajar.
- Pengaturan privasi nama akun.

Secret key, database lokal, dan virtual environment tidak disimpan dalam repository GitHub.

## Pengujian

StudyBuddy memiliki 68 skenario pengujian otomatis.

| Pengujian | Jumlah | Hasil |
|---|---:|---|
| Post Management | 16 | PASS |
| Explore | 15 | PASS |
| My Sessions | 8 | PASS |
| Dashboard | 6 | PASS |
| Toast Notifications | 8 | PASS |
| Profile | 8 | PASS |
| Study Time | 7 | PASS |
| **Total** | **68** | **PASS** |

Seluruh pengujian otomatis berhasil dijalankan pada pengujian lokal terakhir tanggal 9 Desember 2026.

Untuk menjalankan seluruh test suite:

```powershell
.\.venv\Scripts\python.exe test_posts.py
.\.venv\Scripts\python.exe test_explore.py
.\.venv\Scripts\python.exe test_my_sessions.py
.\.venv\Scripts\python.exe test_dashboard.py
.\.venv\Scripts\python.exe test_toasts.py
.\.venv\Scripts\python.exe test_profiles.py
.\.venv\Scripts\python.exe test_study_time.py
```

## Dokumentasi

- [Fitur Explore](docs/explore.md)
- [Alur Sesi Belajar](docs/session-flow.md)
- [Panduan Pengguna](docs/user-guide.md)
- [Dokumentasi Pengujian](docs/testing.md)

## Kontribusi Tim

| Anggota | Kontribusi Utama |
|---|---|
| Dwisunu Aji | Fondasi Flask, autentikasi SSO, database, dan layout awal |
| Hana | Explore, pencarian, filter, join, leave, dan dokumentasi |
| Muh. Asridal Zainal | Create Post, pengelolaan sesi, integrasi, testing, dan finalisasi UI/UX |

Pengembangan dilakukan secara kolaboratif menggunakan Git dan GitHub melalui branch masing-masing anggota.

## Branch Repository

| Branch | Fungsi |
|---|---|
| main | Versi utama aplikasi |
| sso-auth-layout | Pengembangan autentikasi dan fondasi |
| explore-filter | Pengembangan Explore |
| create-post | Pengembangan pengelolaan sesi |

---

**StudyBuddy Fasilkom UI**

Proyek Akhir Dasar-Dasar Pemrograman 1
## Pembaruan UI/UX dan Fitur

### UI/UX
- Navigasi horizontal dengan desain responsif.
- Tampilan kartu sesi belajar yang lebih informatif.
- Menu akun yang terintegrasi dengan profil dan bookmark.
- Dukungan light mode dan dark mode.

### Personal Bookmark
Pengguna dapat menyimpan sesi belajar tanpa harus bergabung.
Bookmark bersifat pribadi dan tersimpan di database SQLite.

### Study Calendar
Pengguna dapat melihat jadwal sesi yang dibuat maupun diikuti
melalui kalender bulanan dan daftar agenda dalam zona waktu WIB.

### Komponen Tambahan

| File | Fungsi |
|---|---|
| static/campus.css | Desain antarmuka aplikasi |
| templates/calendar.html | Tampilan kalender belajar |
| test_bookmarks.py | Pengujian fitur bookmark |
| test_calendar.py | Pengujian fitur kalender |

### Endpoint Tambahan

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | /bookmarks | Menampilkan sesi tersimpan |
| POST | /explore/<session_id>/bookmark | Menyimpan atau menghapus bookmark |
| GET | /calendar | Menampilkan kalender pribadi |

### Pengujian Tambahan

- Pengujian sebelumnya: 68 skenario.
- Bookmark: 8 skenario.
- Calendar: 4 skenario.
- Total: 80 skenario pengujian.

## Advanced Explore Features

- Filter tanggal belajar dalam WIB.
- Filter ketersediaan kuota.
- Sorting berdasarkan jadwal terdekat dan sisa kuota.
- Rekomendasi berdasarkan riwayat mata kuliah pengguna.
- Kombinasi pencarian dan filter.

Fitur tambahan diuji melalui test_advanced_explore.py dengan 9 skenario pengujian.
