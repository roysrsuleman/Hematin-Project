# HEMATIN

Aplikasi web sederhana untuk mencatat pengeluaran harian anak kos dan memperkirakan kapan uang saku **mingguan** maupun **bulanan** habis.

Tanpa login, tanpa data pribadi. Data contoh sudah terisi otomatis saat halaman pertama kali dibuka, jadi semua fitur bisa langsung dicoba.

## Latar belakang

Mahasiswa perantau sering tidak mencatat pengeluaran kecil: makan, jajan, bensin, fotokopi. Akibatnya uang sering habis sebelum akhir minggu dan sulit tahu pengeluaran mana yang paling menguras uang saku.

HEMATIN mempermudah dua hal:

1. Mencatat pengeluaran harian dengan cepat.
2. Langsung melihat sisa uang dan perkiraan kapan uang habis.

## Fitur utama

Dua kartu ringkasan — **Minggu ini** dan **Bulan ini** — masing-masing menampilkan:

| Informasi | Keterangan |
| --- | --- |
| Sisa uang & progress bar | Sisa jatah dari total jatah periode, plus penanda waktu periode yang sudah berjalan |
| Rata-rata pengeluaran per hari | Total pengeluaran dibagi jumlah hari yang sudah berjalan |
| Perkiraan total pengeluaran satu periode | Rata-rata harian dikali jumlah hari dalam periode |
| Jatah aman per hari | Sisa uang dibagi jumlah hari tersisa (termasuk hari ini) |
| Perkiraan tanggal uang habis + status | Proyeksi tanggal uang habis dan status **Aman / Waspada / Boros** |

Fitur pendukung:

- Catat pengeluaran: nominal, kategori (makan, jajan, bensin, fotokopi, lainnya), tanggal, dan catatan opsional.
- Hapus pengeluaran dari riwayat.
- Atur jatah mingguan dan bulanan.
- Riwayat pengeluaran dikelompokkan per hari.

## Cara perhitungan

- Periode mingguan berjalan **Senin–Minggu**; periode bulanan mengikuti kalender.
- `sisa uang = jatah − total pengeluaran periode`
- `rata-rata harian = total pengeluaran ÷ hari berjalan`
- `perkiraan total = rata-rata harian × jumlah hari periode`
- `jatah aman per hari = sisa uang ÷ hari tersisa` (dibulatkan ke bawah per Rp500)
- `perkiraan uang habis = tanggal mulai + (jatah ÷ rata-rata harian)`
- Status:
  - **Aman** — laju pengeluaran ≤ 100% dari laju ideal.
  - **Waspada** — 100%–120% dari laju ideal.
  - **Boros** — lebih dari 120%, atau sisa jatah sudah minus.

Laju ideal adalah jatah yang seharusnya terpakai sampai hari ini jika pengeluaran dibagi rata sepanjang periode.

## Teknologi

- PHP 8.2+ / Laravel 12
- SQLite (tanpa konfigurasi database tambahan)
- Blade + CSS murni (tanpa build tool / npm)

## Instalasi

```bash
composer install
cp .env.example .env        # lewati jika .env sudah ada
php artisan key:generate
touch database/database.sqlite
php artisan migrate --seed
php artisan serve
```

Buka `http://127.0.0.1:8000`.

Data contoh otomatis dibuat juga saat halaman pertama dibuka jika tabel pengeluaran masih kosong.

### Mengatur ulang data contoh

```bash
php artisan migrate:fresh --seed
```

## Struktur penting

```
app/Http/Controllers/DashboardController.php   Halaman utama
app/Http/Controllers/ExpenseController.php     Simpan & hapus pengeluaran
app/Http/Controllers/SettingController.php     Ubah jatah
app/Services/SpendingAnalyzer.php              Menyusun ringkasan mingguan & bulanan
app/Services/DemoData.php                      Data contoh saat pertama dibuka
app/Support/PeriodSummary.php                  Semua perhitungan & status kartu
resources/views/dashboard.blade.php            Tampilan dashboard
public/css/app.css                             Seluruh gaya tampilan
```

## Pengujian

```bash
php artisan test
```

Tersedia pengujian perhitungan periode dan pengujian fitur (tampilan dashboard, simpan/hapus pengeluaran, validasi, ubah jatah).
