# JurnalKu
### Aplikasi Jurnal Mengajar dan Laporan Perkembangan Siswa

---

## Identitas Pengembang

| Keterangan | Identitas |
|---|---|
| Nama | Muhammad Ismail Ardhafillah & Imelda Dwi Zen |
| NRP | 201111013 & 261114001 |
| Program Studi | Informatika |

## 1. Deskripsi Proyek

JurnalKu merupakan aplikasi berbasis web yang dikembangkan untuk membantu sekolah dalam mengelola jurnal kegiatan mengajar guru dan laporan perkembangan siswa.

Aplikasi ini menyediakan tiga jenis hak akses pengguna, yaitu Admin, Guru, dan Orang Tua. Selain aplikasi web, JurnalKu juga memiliki aplikasi Android pendamping khusus Guru.

Dengan adanya JurnalKu, pencatatan kegiatan pembelajaran dan penyampaian informasi perkembangan siswa dapat dilakukan secara lebih terstruktur dan mudah diakses.

## 2. Tujuan Proyek

1. Mempermudah Guru dalam mencatat kegiatan pembelajaran sehari-hari.
2. Membantu Admin mengelola data Guru dan siswa.
3. Mempermudah pembuatan laporan perkembangan siswa.
4. Memudahkan Orang Tua dalam melihat informasi perkembangan anak.
5. Menyediakan fitur unduh laporan dalam format PDF.
6. Mengembangkan aplikasi Android sebagai pendamping sistem web.

## 3. Fitur Aplikasi

### A. Admin
1. Login Admin.
2. Melihat Dashboard Admin.
3. Mengelola data Guru.
4. Mengelola data Siswa.
5. Mengatur status akun pengguna.
6. Mengelola rekap jurnal Guru.
7. Mengelola laporan Guru dan siswa.

### B. Guru
1. Login Guru.
2. Melihat Dashboard Guru.
3. Membuat dan mengelola jurnal mengajar.
4. Melihat data siswa.
5. Merekam kegiatan mengajar secara langsung.
6. Membuat laporan perkembangan siswa.
7. Mengirimkan laporan kepada Orang Tua.

### C. Orang Tua
1. Login Orang Tua.
2. Melihat Dashboard Orang Tua.
3. Melihat informasi anak.
4. Melihat laporan perkembangan siswa.
5. Mengunduh laporan dalam format PDF.

### D. Aplikasi Android Guru
1. Splash Screen.
2. Login Guru.
3. Dashboard Guru.
4. Melihat data siswa.
5. Melihat hasil rekam mengajar.
6. Melihat hasil jurnal dan laporan.

## 4. Teknologi yang Digunakan

| Teknologi | Kegunaan |
|---|---|
| Python | Bahasa pemrograman backend |
| Django | Framework backend |
| Django REST Framework | Pembuatan REST API |
| MySQL/MariaDB | Database |
| HTML | Struktur halaman web |
| CSS | Tampilan antarmuka |
| JavaScript | Interaksi halaman web |
| Kotlin | Pengembangan aplikasi Android |
| Android Studio | IDE aplikasi Android |
| Git & GitHub | Version control dan penyimpanan repository |
| Railway | Deployment backend |

## 5. Instalasi dan Menjalankan Proyek

### 5.1. Clone Repository

```bash
git clone https://github.com/sadddw2/JurnalKu.git
```

### 5.2. Masuk ke Folder Backend

```bash
cd JurnalKu/django_backend
```

### 5.3. Membuat Virtual Environment

```bash
py -3.11 -m venv venv
```

### 5.4. Mengaktifkan Virtual Environment

Untuk Windows:

```bash
venv\Scripts\activate
```

### 5.5. Menginstal Dependency

```bash
pip install -r requirements.txt
```

### 5.6. Instalasi Library PDF

Untuk mendukung fitur unduh laporan PDF, jalankan:

```bash
pip install xhtml2pdf
```

### 5.7. Konfigurasi Database

Sesuaikan konfigurasi database MySQL/MariaDB pada file `.env` dengan pengaturan database lokal.

Pastikan database sudah tersedia dan dapat diakses oleh Django.

### 5.8. Menjalankan Migrasi Database

```bash
python manage.py migrate
```

### 5.9. Menjalankan Server

```bash
python manage.py runserver
```

Aplikasi dapat diakses melalui:

```text
http://127.0.0.1:8000/
```

## 6. Repository dan Deployment

| Keterangan | Tautan |
|---|---|
| GitHub | https://github.com/sadddw2/JurnalKu |
| Railway | https://jurnalku-production.up.railway.app |

## 7. REST API Documentation

REST API JurnalKu menggunakan metode HTTP dan format JSON untuk pertukaran data. API menyediakan layanan login Guru, pengelolaan data siswa, pengambilan jurnal mengajar, laporan siswa, serta data aktivitas dan sesi IoT.

### 7.1. Base URL

**Lokal**

```text
http://127.0.0.1:8000
```

**Deployment**

```text
https://jurnalku-production.up.railway.app
```

### 7.2. Daftar Endpoint API

| Method | Endpoint | Fungsi |
|---|---|---|
| POST | `/api/login/` | Login akun Guru |
| GET | `/api/siswa/` | Menampilkan seluruh data siswa |
| POST | `/api/siswa/` | Menambahkan data siswa |
| GET | `/api/siswa/{id}/` | Melihat detail siswa |
| PUT/PATCH | `/api/siswa/{id}/` | Mengubah data siswa |
| DELETE | `/api/siswa/{id}/` | Menghapus data siswa |
| GET | `/api/jurnal/` | Menampilkan data jurnal Guru |
| GET | `/api/jurnal/{id}/` | Melihat detail jurnal |
| GET | `/api/laporan/` | Menampilkan laporan siswa |
| GET | `/api/laporan/{id}/` | Melihat detail laporan |
| GET | `/api/iot/aktivitas/` | Mengambil data aktivitas IoT |
| GET | `/api/iot/sesi/` | Mengambil data sesi IoT |

### 7.3. Penjelasan Endpoint

**A. Login Guru**
- Method: POST
- URL: `/api/login/`
- Fungsi: Memverifikasi email dan password akun Guru.

**B. Data Siswa**
- Method: GET
- URL: `/api/siswa/`
- Fungsi: Mengambil daftar siswa yang dapat diakses oleh Guru.

**C. Data Jurnal**
- Method: GET
- URL: `/api/jurnal/`
- Fungsi: Menampilkan riwayat jurnal mengajar berdasarkan Guru yang sedang login.

**D. Data Laporan**
- Method: GET
- URL: `/api/laporan/`
- Fungsi: Mengambil daftar laporan perkembangan siswa yang berkaitan dengan Guru.

**E. Data Aktivitas IoT**
- Method: GET
- URL: `/api/iot/aktivitas/`
- Fungsi: Mengambil data aktivitas dari tabel aktivitas Smart Journal.

**F. Data Sesi IoT**
- Method: GET
- URL: `/api/iot/sesi/`
- Fungsi: Mengambil data sesi Smart Journal, seperti kelas, mata pelajaran, durasi, dan status sesi.

### 7.4. Autentikasi dan Hak Akses

API menggunakan autentikasi berbasis Django Session.

Ketentuan akses:
- Guru harus login terlebih dahulu.
- Session login digunakan untuk mengenali pengguna.
- Endpoint data Guru dilindungi dengan permission `IsGuruPermission`.
- Request berikutnya harus menyertakan cookie session, terutama `sessionid`.
- Request tanpa session yang valid dapat memperoleh respons `403 Forbidden`.

### 7.5. HTTP Response Code

| Kode | Keterangan |
|---|---|
| 200 | Request berhasil |
| 201 | Data berhasil dibuat |
| 400 | Request atau data tidak valid |
| 403 | Akses ditolak |
| 404 | Data atau endpoint tidak ditemukan |
| 500 | Terjadi kesalahan pada server |

### 7.6. File Backend yang Digunakan

Lokasi utama: `django_backend/jurnal/`

| File | Fungsi |
|---|---|
| `api_urls.py` | Mendaftarkan alamat endpoint REST API |
| `api_views.py` | Mengatur proses pengambilan, penambahan, perubahan, dan penghapusan data melalui API |
| `serializers.py` | Mengubah data model Django menjadi format JSON |
| `models.py` | Mendefinisikan model dan hubungan data database |
| `views.py` | Menangani login API dan fungsi autentikasi Guru |
| `urls.py` | Menghubungkan URL aplikasi dengan URL utama Django |

### 7.7. Contoh Pengujian API

API dapat diuji menggunakan Postman atau melalui aplikasi Android.

Tahapan pengujian:

1. Kirim `POST /api/login/` dengan email dan password Guru.
2. Pastikan login berhasil dan cookie session tersimpan.
3. Kirim `GET /api/siswa/` menggunakan session yang sama.
4. Periksa apakah daftar siswa berhasil ditampilkan.
5. Uji endpoint jurnal dan laporan menggunakan session tersebut.

## 8. User Manual JurnalKu

### 8.1. Login

1. Buka website JurnalKu.
2. Masukkan email dan password.
3. Klik tombol Login.
4. Pengguna masuk ke dashboard sesuai role (Admin, Guru, atau Orang Tua).

### 8.2. Admin

1. Login sebagai Admin.
2. Buka Dashboard Admin.
3. Kelola data Guru melalui menu Data Guru.
4. Kelola data siswa melalui menu Data Siswa.
5. Cetak rekap jurnal melalui menu Rekap Jurnal.
6. Kelola data laporan melalui menu Laporan.
7. Tambahkan, ubah, atau nonaktifkan data sesuai kebutuhan.

### 8.3. Guru

1. Login sebagai Guru.
2. Buka Dashboard Guru.
3. Kelola data siswa.
4. Tambahkan atau kelola jurnal mengajar.
5. Rekam aktivitas mengajar.
6. Buat dan simpan laporan perkembangan siswa.

### 8.4. Orang Tua

1. Login menggunakan akun Orang Tua.
2. Buka Dashboard Orang Tua.
3. Lihat informasi anak.
4. Buka menu Laporan untuk melihat perkembangan anak.
5. Klik **Unduh PDF** untuk mengunduh laporan.

### 8.5. Logout

1. Klik tombol Logout.
2. Sistem mengakhiri sesi pengguna.
3. Pengguna kembali ke halaman Login.

---

## 9. Penutup

JurnalKu dikembangkan sebagai aplikasi untuk membantu pengelolaan jurnal kegiatan mengajar dan laporan perkembangan siswa. Dengan adanya sistem berbasis web dan aplikasi Android pendamping Guru, pengelolaan informasi pembelajaran diharapkan menjadi lebih terstruktur, praktis, dan mudah diakses.

**Repository GitHub:**  
https://github.com/sadddw2/JurnalKu

**Deployment Railway:**  
https://jurnalku-production.up.railway.app
