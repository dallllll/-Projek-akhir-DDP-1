# StudyBuddy — Fasilkom UI

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)

**StudyBuddy** adalah aplikasi web pencari teman belajar (*study partner finder*) untuk mahasiswa Fakultas Ilmu Komputer Universitas Indonesia (Fasilkom UI) yang dikembangkan sebagai Proyek Akhir mata kuliah Dasar-Dasar Pemrograman 1 (DDP 1).

---

## Fitur Utama

- **Autentikasi SSO UI (CAS 2.0):** Login wajib menggunakan akun resmi Universitas Indonesia melalui `sso.ui.ac.id/cas2` dengan validasi XML aman (`defusedxml`) dan proteksi parameter `state`.
- **Keamanan Sesi:** Menggunakan cookie `HttpOnly`, `SameSite=Lax`, `Secure` otomatis saat HTTPS, serta proteksi CSRF token untuk proses logout.
- **Navigasi Dinamis:** Menu *Explore* (`/explore`) dan *Create Post* (`/create`) di navbar maupun beranda akan otomatis aktif begitu *route*-nya terdaftar di Flask.
- **Skema Database Siap Pakai:** Tabel `users`, `study_sessions`, dan `participants` diinisialisasi otomatis menggunakan SQLite saat aplikasi dijalankan.

---

## Struktur Proyek

```text
.
├── app.py                # Entry point Flask, konfigurasi sesi, route / dan /logout
├── auth.py               # Blueprint autentikasi SSO UI (/login dan /sso/callback)
├── database.py           # Koneksi dan inisialisasi skema database SQLite
├── requirements.txt      # Daftar dependensi Python
├── .gitignore            # Daftar file yang diabaikan Git
├── static/
│   └── style.css         # Stylesheet utama aplikasi
└── templates/
    ├── base.html         # Layout dasar (navbar dinamis & footer)
    ├── index.html        # Halaman beranda setelah login
    └── login.html        # Halaman login SSO UI
```

---

## Skema Database (`studybuddy.db`)

| Tabel | Kolom Utama | Keterangan |
| :--- | :--- | :--- |
| `users` | `id`, `username` (UNIQUE) | Menyimpan akun mahasiswa hasil autentikasi SSO UI |
| `study_sessions` | `id`, `creator_id`, `course`, `schedule`, `mode`, `location`, `capacity`, `description`, `status` | Menyimpan daftar sesi belajar (`capacity > 0`, default `status = 'Open'`) |
| `participants` | `session_id`, `user_id` | Relasi *many-to-many* peserta yang bergabung ke sesi belajar |

---

## Daftar Route

| Method | Endpoint | Deskripsi |
| :--- | :--- | :--- |
| `GET` | `/` | Menampilkan halaman login (`login.html`) atau beranda (`index.html`) jika sudah login |
| `GET` | `/login` | Mengarahkan pengguna ke halaman login SSO UI |
| `GET` | `/sso/callback` | Memvalidasi *ticket* & *state* SSO UI, menyimpan user, dan memulai sesi |
| `POST` | `/logout` | Memvalidasi CSRF token dan menghapus sesi pengguna |
| `GET` | `/explore` | *(Dalam pengembangan)* Eksplorasi sesi belajar berdasarkan mata kuliah |
| `GET` | `/create` | *(Dalam pengembangan)* Membuat ajakan sesi belajar baru |

---

## Cara Menjalankan Secara Lokal

### 1. Clone Repositori

```bash
git clone [https://github.com/dallllll/-Projek-akhir-DDP-1.git](https://github.com/dallllll/-Projek-akhir-DDP-1.git)
cd -Projek-akhir-DDP-1
```

### 2. Buat & Aktifkan Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependensi

```bash
pip install -r requirements.txt
```

### 4. Atur Environment Variables

Aplikasi membutuhkan `SECRET_KEY` dan `SSO_SERVICE_URL` sebelum dijalankan.

**Windows (PowerShell):**
```powershell
$env:SECRET_KEY = "ganti-dengan-secret-key-acak"
$env:SSO_SERVICE_URL = "[http://127.0.0.1:5000/sso/callback](http://127.0.0.1:5000/sso/callback)"
```

**macOS / Linux:**
```bash
export SECRET_KEY="ganti-dengan-secret-key-acak"
export SSO_SERVICE_URL="[http://127.0.0.1:5000/sso/callback](http://127.0.0.1:5000/sso/callback)"
```

### 5. Jalankan Aplikasi

```bash
python app.py
```

Database `studybuddy.db` akan otomatis dibuat saat pertama kali dijalankan. Buka browser dan akses:

```text
[http://127.0.0.1:5000](http://127.0.0.1:5000)
```

---
