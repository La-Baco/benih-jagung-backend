# Aplikasi web dan API Laravel

Aplikasi web untuk admin dan petani, sekaligus API untuk aplikasi Android. Dibangun dengan Laravel 12 dan MySQL. Prediksi tidak dikerjakan di sini; setiap foto diteruskan ke layanan Flask. Model yang dipakai Flask dilatih di perangkat pengembang, bukan di server.

## Fitur per peran

| Peran | Halaman | Isi |
|---|---|---|
| Semua | Login | Tombol Reset (mengosongkan isian), pilihan "Ingat saya", dan tautan lupa kata sandi lewat email |
| Admin | Dashboard | Jumlah pengguna dan hasil klasifikasi |
| Admin | Pengguna | Tambah, ubah, dan hapus akun. Tabel berisi No dan ID, dengan pencarian, urutan kolom, filter peran (Semua, Admin, Petani), dan unduhan CSV |
| Admin | Riwayat | Klasifikasi seluruh pengguna. Tabel berisi No dan ID, dengan pencarian (nama, email, hasil, ID, tanggal), urutan kolom, filter peran, dan unduhan CSV |
| Admin | Profil | Data akun dan ganti kata sandi (kata sandi lama, baru, dan konfirmasi). Email pemberitahuan dikirim setelah kata sandi diganti |
| Petani | Dashboard, Klasifikasi, Riwayat | Unggah foto satu benih, lihat hasil dan skor, riwayat sendiri |

## Struktur

| Bagian | Berkas |
|---|---|
| Rute web | `routes/web.php` |
| Rute API | `routes/api.php` |
| Controller web | `app/Http/Controllers` (Login, Dashboard, Klasifikasi, Riwayat, Pengguna) |
| Controller API | `app/Http/Controllers/Api` (Sesi, Klasifikasi) |
| Pemanggil Flask | `app/Services/LayananPrediksi.php` (prediksi) |
| Pencarian, urutan, filter, dan unduhan tabel | `app/Support/Tabel.php`, `resources/views/komponen` |
| Email | Tautan atur ulang kata sandi (`AppServiceProvider`) dan pemberitahuan kata sandi diubah (`app/Notifications/SandiDiubah.php`) |
| Validasi foto | `app/Http/Requests/UnggahCitraRequest.php` (JPEG/PNG, maksimal 10 MB) |
| Pembatas peran | `app/Http/Middleware/CekRole.php` |
| Tampilan | `resources/views`, `public/css/app.css`, huruf Plus Jakarta Sans di `public/fonts` |
| Basis data | `database/migrations`: `users` dan `riwayat_klasifikasi` (PDM Gambar 3.13), ditambah `personal_access_tokens` untuk token aplikasi |
| Akun awal | `database/seeders/DatabaseSeeder.php` |
| Pengujian | `tests/Feature` |
| Image Docker | `Dockerfile`, `mulai_server.sh` |

## API untuk aplikasi Android

Alamatnya `https://api.skripsi-danur.synvorateknologiindonesia.web.id/api`. Semua jawaban berupa JSON, dan pesan galat ditulis dalam bahasa Indonesia di kolom `message`.

| Metode dan alamat | Kegunaan |
|---|---|
| `POST /masuk` (`email`, `password`, `perangkat`) | Login petani; mengembalikan token tanpa masa berlaku. Akun admin ditolak (403) |
| `GET /saya` | Data pengguna dari token |
| `POST /keluar` | Menghapus token |
| `POST /klasifikasi` (form `gambar`) | Klasifikasi satu foto lalu simpan ke riwayat |
| `POST /deteksi` (form `frame`, JPEG) | Mode kamera; tidak disimpan ke riwayat |
| `GET /riwayat?page=n&cari=...` | Riwayat milik petani, 15 per halaman. `cari` opsional: hasil, ID, atau tanggal (27/11/2026) |
| `PUT /ubah-sandi` (`sandi_lama`, `password`, `password_confirmation`) | Ganti kata sandi; token HP lain dicabut |
| `GET /riwayat/{id}/gambar` | Foto riwayat; hanya bisa diambil pemiliknya |

Token dikirim lewat header `Authorization: Bearer <token>`.

## Email

Email lupa kata sandi dan pemberitahuan ganti kata sandi dikirim lewat pengaturan `MAIL_*` di `.env`. Bawaan `.env.example` adalah `MAIL_MAILER=log`, jadi email hanya ditulis ke `storage/logs/laravel.log` dan tidak sampai ke kotak masuk. Supaya email benar-benar terkirim, isi `MAIL_MAILER=smtp` beserta `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, dan `MAIL_FROM_ADDRESS` dari penyedia email (misalnya Gmail dengan App Password), lalu jalankan `php artisan config:clear`.

## Menjalankan dan menguji di laptop

```
composer install
copy .env.example .env
php artisan key:generate
php artisan migrate --seed
php artisan storage:link
php artisan serve
php artisan test
```

Akun awal: `admin@benih.test` dan `petani@benih.test`, kata sandi `12345678`. Langkah lengkap ada di `CARA-PENGGUNAAN.md` bagian 3.
