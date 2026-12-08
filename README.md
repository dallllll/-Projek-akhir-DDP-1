# StudyBuddy — Fasilkom UI

Study together, grow together.

StudyBuddy adalah aplikasi web untuk membantu mahasiswa Fasilkom Universitas Indonesia menemukan teman belajar, membuat sesi belajar bersama, dan mengelola kegiatan belajar secara terorganisasi.

Proyek ini dikembangkan sebagai Proyek Akhir Dasar-Dasar Pemrograman 1 (DDP 1).

## Live Website

https://studybuddy-fasilkom.alwaysdata.net

## Tujuan

- Memudahkan mahasiswa menemukan sesi belajar berdasarkan mata kuliah dan mode belajar.
- Memfasilitasi pembuatan dan pengelolaan sesi belajar bersama.
- Menyediakan informasi kapasitas peserta dan jadwal belajar secara terpusat.
- Menerapkan konsep pemrograman Python, pengelolaan database, pengembangan aplikasi web, serta kolaborasi menggunakan Git.

## Fitur utama

| Fitur | Deskripsi |
| --- | --- |
| SSO UI | Autentikasi melalui CAS SSO Universitas Indonesia. |
| Dashboard | Statistik sesi tersedia, sesi yang dibuat, sesi yang diikuti, serta jadwal belajar mendatang dalam WIB. |
| Explore | Pencarian berdasarkan mata kuliah dan filter mode Online atau Offline. |
| Create Post | Membuat sesi berdasarkan mata kuliah, jadwal, mode, lokasi, kapasitas, dan deskripsi. |
| Smart Location | Lokasi otomatis menjadi Online untuk sesi online. Pada mode offline, pengguna memasukkan nama lokasi belajar publik. |
| Join & Leave | Bergabung atau keluar dari sesi dengan pemeriksaan status dan kapasitas peserta. |
| My Sessions | Menampilkan sesi buatan sendiri dan sesi milik orang lain yang diikuti dalam dua tab terpisah. |
| Edit, Close, Reopen, Delete | Mengelola sesi belajar sendiri dengan pengecekan hak akses pemilik. |
| Dark Mode | Tema terang dan gelap yang disimpan pada browser. |
| Responsive Design | Antarmuka yang menyesuaikan ukuran layar desktop dan perangkat seluler. |
| Toast Notification | Memberikan feedback hasil tindakan pengguna. |
| Confirmation Modal | Meminta konfirmasi sebelum menghapus atau meninggalkan sesi belajar. |

| Profile | Pengaturan nama akun dan privasi. |
| View Participants | Daftar peserta untuk pembuat sesi sesuai izin peserta. |
| Koordinasi | Petunjuk kanal koordinasi belajar pada deskripsi. |

## Teknologi

- **Backend:** Python dan Flask.
- **Frontend:** HTML, CSS, JavaScript, dan Jinja2.
- **Database:** SQLite.
- **Authentication:** CAS SSO UI, validasi tiket, dan Flask session.
- **Configuration:** environment variables dan python-dotenv.
- **Version control:** Git dan GitHub.

## Struktur proyek

```text
-Projek-akhir-DDP-1/
├── app.py
├── auth.py
├── database.py
├── dashboard.py
├── explore.py
├── posts.py
├── requirements.txt
├── test_posts.py
├── test_explore.py
├── test_my_sessions.py
├── test_dashboard.py
├── test_toasts.py
├── static/
│   ├── style.css
│   ├── explore.css
│   ├── posts.css
│   ├── theme.css
│   ├── toast.css
│   ├── confirm.css
│   ├── ui.js
│   ├── location.js
│   ├── toast.js
│   └── confirm.js
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── index.html
│   ├── explore.html
│   ├── create.html
│   ├── edit.html
│   └── my_sessions.html
├── .gitignore
└── README.md
```

### Pembagian modul

| Modul | Tanggung jawab |
| --- | --- |
| `app.py` | Inisialisasi Flask, konfigurasi, registrasi blueprint, halaman utama, logout. |
| `auth.py` | Integrasi SSO UI dan autentikasi pengguna. |
| `database.py` | Koneksi SQLite dan pembuatan tabel. |
| `posts.py` | Pembuatan, validasi, dan pengelolaan sesi belajar. |
| `explore.py` | Pencarian, filter, join, dan leave. |
| `dashboard.py` | Perhitungan statistik dan jadwal mendatang. |

## Instalasi dan menjalankan aplikasi

### 1. Clone repositori

Pastikan Python dan Git telah terpasang. Buka terminal dan clone repositori menggunakan URL yang tersedia di GitHub, lalu masuk ke folder proyek.

```powershell
git clone https://github.com/dallllll/-Projek-akhir-DDP-1.git
cd "-Projek-akhir-DDP-1"
```

Repositori privat memerlukan akun GitHub dengan akses yang sesuai.

### 2. Buat virtual environment dan instal dependensi

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Konfigurasi environment

Buat file `.env` di root proyek. Untuk menghasilkan secret key acak secara lokal:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

Isi file `.env` menggunakan hasil tersebut:

```dotenv
SECRET_KEY=ganti_dengan_secret_key_acak
SSO_SERVICE_URL=http://127.0.0.1:5000/sso/callback
```

Gunakan secret key unik dan jangan membagikannya. File `.env` dan database lokal tidak boleh dimasukkan ke repositori.

Aplikasi menggunakan URL callback ini untuk autentikasi CAS SSO UI. Pengguna memasukkan kredensial pada halaman SSO UI resmi, bukan pada StudyBuddy.

### 4. Jalankan aplikasi

```powershell
.\.venv\Scripts\python.exe app.py
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000).

Database SQLite akan dibuat otomatis apabila belum tersedia. Hentikan server dengan `Ctrl + C`.

## Alur penggunaan

1. Login menggunakan akun SSO UI.
2. Buka Explore untuk melihat dan mencari sesi belajar.
3. Bergabung pada sesi yang sesuai, atau gunakan Create Post untuk membuat sesi sendiri.
4. Buka My Sessions untuk melihat sesi yang dibuat dan diikuti.
5. Pemilik sesi dapat mengedit, menutup, membuka kembali, atau menghapus sesinya. Peserta dapat meninggalkan sesi.
6. Gunakan halaman Home untuk melihat ringkasan kegiatan dan jadwal mendatang.

## Struktur database

Aplikasi menggunakan empat tabel utama:

- `users`: menyimpan identitas pengguna berdasarkan username SSO.
- `study_sessions`: menyimpan informasi sesi belajar.
- `participants`: menghubungkan pengguna dengan sesi yang diikuti.

- `user_profiles`: menyimpan nama akun dan pengaturan privasi.

Satu pengguna dapat mengikuti beberapa sesi dan satu sesi dapat memiliki beberapa peserta. Pembuat sesi otomatis menjadi peserta pertama. Penghapusan sesi juga menghapus data keanggotaan terkait melalui foreign key dengan ON DELETE CASCADE.

## Validasi dan keamanan

- Autentikasi menggunakan CAS SSO UI dan validasi tiket.
- Formulir yang mengubah data menggunakan metode POST dan token CSRF.
- Pemilik sesi diperiksa sebelum perubahan atau penghapusan data.
- Query database menggunakan parameter SQL untuk memisahkan input pengguna dari perintah SQL.
- Kuota sesi dibatasi antara 2 dan 20 peserta, termasuk pembuat.
- Sistem mencegah join ganda, join pada sesi penuh atau tertutup, dan pemilik meninggalkan sesi sendiri.
- Secret key, konfigurasi lokal, dan database tidak disimpan di GitHub.

Pengguna diharapkan memilih tempat belajar publik untuk sesi offline dan tidak menuliskan informasi kontak pribadi pada deskripsi.

## Pengujian

Automated tests menggunakan database sementara dan akun simulasi khusus pengujian; tidak memerlukan login SSO nyata.

```powershell
.\.venv\Scripts\python.exe test_posts.py
.\.venv\Scripts\python.exe test_explore.py
.\.venv\Scripts\python.exe test_my_sessions.py
.\.venv\Scripts\python.exe test_dashboard.py
.\.venv\Scripts\python.exe test_toasts.py
.\.venv\Scripts\python.exe test_profiles.py
.\.venv\Scripts\python.exe test_study_time.py
```

| Test suite | Jumlah pengujian |
| --- | ---: |
| Post Management & Smart Location | 16 |
| Explore, Search, Filter, Join & Leave | 15 |
| Created & Joined Sessions | 8 |
| Dashboard | 6 |
| Toast Notification | 8 |
| Profile & Participants | 8 |
| Study Session Schedule & WIB | 7 |
| **Total** | **68** |

Untuk pengujian manual, periksa login SSO, navigasi, tampilan responsif, tema terang/gelap, input lokasi, dan modal konfirmasi. Jalankan ulang semua test suite setelah setiap perubahan kode.

## Kontribusi tim

| Anggota | Tanggung jawab utama |
| --- | --- |
| Aji | Fondasi Flask, SSO UI, struktur database, dan layout awal. |
| Hana | Explore, pencarian, filter, join dan leave, serta pengujian fitur terkait. |
| Asridal (Ridal) | Create Post, pengelolaan sesi belajar, pengujian, integrasi, dan finalisasi UI/UX serta fitur tambahan. |

Pengembangan dilakukan melalui branch Git masing-masing dan proses pull request untuk penggabungan ke branch utama.

## Deployment

Hosting: alwaysdata, Python WSGI 3.14, HTTPS, dan SQLite persisten.

Live URL: https://studybuddy-fasilkom.alwaysdata.net


Untuk deployment, gunakan server yang mendukung aplikasi Python/WSGI, HTTPS, penyimpanan SQLite yang persisten, dan koneksi keluar ke server CAS UI. Atur `SECRET_KEY` dan `SSO_SERVICE_URL` melalui environment server sesuai domain publik yang digunakan.

URL callback publik perlu diuji dengan SSO UI sebelum aplikasi dinyatakan siap digunakan secara online. Development server Flask digunakan hanya untuk pengembangan lokal.

---

**StudyBuddy Fasilkom UI — Proyek Akhir DDP 1**
