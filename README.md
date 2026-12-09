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
| Bookmark | Menyimpan sesi secara pribadi tanpa bergabung |
| Study Calendar | Kalender bulanan dan agenda belajar dalam WIB |
| Date Filter | Mencari sesi berdasarkan tanggal belajar |
| Availability Filter | Menampilkan sesi yang masih memiliki kuota |
| Sorting | Mengurutkan jadwal dan sisa kuota |
| Recommendations | Rekomendasi berdasarkan riwayat mata kuliah |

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

SQLite digunakan untuk menyimpan data pengguna, sesi belajar, keanggotaan, profil, dan bookmark secara persisten.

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
|-- .gitignore
|-- README.md
|-- app.py
|-- auth.py
|-- dashboard.py
|-- database.py
|-- docs
    |-- explore.md
    |-- session-flow.md
    |-- testing.md
    |-- user-guide.md
|-- explore.py
|-- posts.py
|-- requirements.txt
|-- static
    |-- campus.css
    |-- confirm.css
    |-- confirm.js
    |-- explore.css
    |-- location.js
    |-- posts.css
    |-- style.css
    |-- theme.css
    |-- toast.css
    |-- toast.js
    |-- ui.js
|-- study_time.py
|-- templates
    |-- base.html
    |-- calendar.html
    |-- create.html
    |-- edit.html
    |-- explore.html
    |-- index.html
    |-- login.html
    |-- my_sessions.html
    |-- profile.html
|-- test_advanced_explore.py
|-- test_bookmarks.py
|-- test_calendar.py
|-- test_dashboard.py
|-- test_explore.py
|-- test_my_sessions.py
|-- test_posts.py
|-- test_profiles.py
|-- test_study_time.py
|-- test_toasts.py
|-- wsgi.py
```

## Pembagian Modul

| Modul | Tanggung Jawab |
|---|---|
| app.py | Inisialisasi dan konfigurasi Flask |
| auth.py | Autentikasi SSO UI |
| database.py | Koneksi dan struktur database |
| dashboard.py | Statistik dan jadwal mendatang |
| explore.py | Pencarian, filter, sorting, rekomendasi, bookmark, join, dan leave |
| posts.py | Pengelolaan sesi, profil, dan kalender |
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
7. Simpan sesi menarik melalui Bookmark.
8. Lihat agenda belajar melalui Calendar.
9. Logout setelah selesai menggunakan aplikasi.

## Struktur Database

StudyBuddy menggunakan lima tabel utama:

| Tabel | Fungsi |
|---|---|
| users | Menyimpan identitas pengguna |
| study_sessions | Menyimpan informasi sesi belajar |
| participants | Menghubungkan pengguna dengan sesi |
| user_profiles | Menyimpan nama akun dan pengaturan privasi |
| bookmarks | Menyimpan sesi favorit pengguna |

Satu pengguna dapat mengikuti beberapa sesi belajar, dan satu sesi dapat memiliki beberapa peserta.

Pembuat sesi otomatis terdaftar sebagai peserta pertama.

Penghapusan sesi juga menghapus data keanggotaan terkait melalui foreign key dengan ON DELETE CASCADE.

## Endpoint Fitur Tambahan

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/bookmarks` | Menampilkan sesi tersimpan |
| POST | `/explore/<session_id>/bookmark` | Menyimpan atau menghapus bookmark |
| GET | `/calendar` | Menampilkan kalender pribadi |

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

StudyBuddy memiliki 89 skenario pengujian otomatis.

| Pengujian | Jumlah | Hasil |
|---|---:|---|
| Post Management | 16 | PASS |
| Explore | 15 | PASS |
| My Sessions | 8 | PASS |
| Dashboard | 6 | PASS |
| Toast Notifications | 8 | PASS |
| Profile | 8 | PASS |
| Study Time | 7 | PASS |
| Bookmark | 8 | PASS |
| Calendar | 4 | PASS |
| Advanced Explore | 9 | PASS |
| **Total** | **89** | **PASS** |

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
.\.venv\Scripts\python.exe test_bookmarks.py
.\.venv\Scripts\python.exe test_calendar.py
.\.venv\Scripts\python.exe test_advanced_explore.py
```

## Dokumentasi

- [Fitur Explore](docs/explore.md)
- [Alur Sesi Belajar](docs/session-flow.md)
- [Panduan Pengguna](docs/user-guide.md)
- [Dokumentasi Pengujian](docs/testing.md)

## Kontribusi Tim

| Anggota | Kontribusi Utama |
|---|---|
| Dwisunu Aji | Fondasi Flask, SSO UI, database, redesign UI/UX, Bookmark, dan Calendar |
| Hana | Explore, join, leave, filter tanggal, availability, sorting, rekomendasi, testing, dan dokumentasi |
| Muh. Asridal Zainal | Create Post, pengelolaan sesi, integrasi, deployment awal, testing, dan finalisasi aplikasi |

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
