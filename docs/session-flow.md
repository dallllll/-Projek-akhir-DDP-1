# Study Session Flow

## Gambaran Umum

StudyBuddy memungkinkan mahasiswa membuat, menemukan,
mengikuti, dan mengelola sesi belajar bersama.

## Alur Penggunaan

```mermaid
flowchart TD
    A[Login SSO UI] --> B[Dashboard]
    B --> C[Create Post]
    B --> D[Explore]
    C --> E[Buat sesi belajar]
    D --> F[Cari dan filter sesi]
    F --> G[Join Session]
    E --> H[My Sessions]
    G --> H
    H --> I[Kelola sesi]
```

## Membuat Sesi

Pengguna memasukkan mata kuliah, jadwal, mode belajar,
lokasi, kapasitas, dan deskripsi.

Sistem melakukan validasi input sebelum menyimpan
sesi ke database.

Pembuat sesi otomatis terdaftar sebagai peserta pertama.

## Bergabung dengan Sesi

Pengguna menemukan sesi melalui halaman Explore.

Sistem memeriksa status sesi, kapasitas peserta,
dan keanggotaan pengguna sebelum menambahkan peserta
ke database.

## Mengelola Sesi

Halaman My Sessions memiliki dua kategori:

- Created Sessions: sesi yang dibuat pengguna.
- Joined Sessions: sesi milik pengguna lain yang diikuti.

Pembuat sesi dapat mengedit, menutup, membuka kembali,
dan menghapus sesi.

Peserta dapat meninggalkan sesi yang diikuti.

## Status Sesi

| Status | Keterangan |
|---|---|
| Open | Sesi terbuka jika kuota masih tersedia |
| Closed | Sesi tidak menerima peserta baru |
| Full | Jumlah peserta mencapai kapasitas |

Full merupakan kondisi berdasarkan jumlah peserta,
bukan status tersendiri yang disimpan dalam database.

## Privasi Peserta

Peserta ditampilkan secara anonim secara default.

Pengguna dapat mengatur nama panggilan melalui
halaman Profile dan memilih apakah nama tersebut
boleh ditampilkan kepada pembuat sesi.