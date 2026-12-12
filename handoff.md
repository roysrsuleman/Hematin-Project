# Handoff — Melanjutkan HEMATIN untuk UTS & UAS

Dokumen ini adalah hasil wawancara dengan pemilik proyek. Isinya kesepakatan, hasil analisis kode,
dan rencana kerja konkret supaya penggarapan bisa dilanjutkan di **salinan proyek** ini.

> **Aturan penting:** proyek ini (`HEMATIN-PROJECT`) **tidak boleh diubah kodenya**.
> Semua perubahan kode, penambahan fitur, perbaikan cacat, dan pembuatan laporan dilakukan di
> salinan proyek. Dokumen ini hanya catatan serah-terima.

> **Status terkini (11 Des 2026): UTS sudah selesai** — uji BVA, bukti screenshot, dan laporan
> (PDF + DOCX) sudah ada, transkrip sesi chat UTS sudah disamarkan dan diunggah ke GitHub.
> Rincian lengkap ada di **bagian 10**; tahap berikutnya adalah **UAS** (bagian 4 & 6).

---

## 1. Identitas tugas

| Item | Isi |
| --- | --- |
| Aplikasi | HEMATIN — pencatat pengeluaran anak kos + perkiraan kapan uang habis |
| Tautan produksi | https://hematin.gt.tc |
| Repositori | https://github.com/roysrsuleman/Hematin-Project.git |
| Nama / NIM / Kelas | `[NAMA]` / `[NIM]` / `[KELAS]` (placeholder, diisi pemilik) |
| Batas waktu | Kurang dari 1 minggu |
| Keluaran | 2 laporan **PDF** (UTS & UAS), masing-masing disusun sebagai `.docx` lalu diekspor ke PDF |

Instruksi resmi ada di `instruksi_UTS.md` dan `instruksi_UAS.md` pada proyek ini. Ringkasannya:

- **UTS**: satu aturan berbatas jelas, diuji dengan *Boundary Value Analysis* (nilai tepat di bawah batas,
  tepat pada batas, tepat di atas batas), dimasukkan **lewat antarmuka**, hasil diharapkan ditulis sebelum
  eksekusi, lalu dibandingkan dengan hasil aktual.
- **UAS**: satu fungsi bercabang, digambarkan *Control Flow Graph*, dihitung kompleksitas siklomatik,
  didaftar jalur independennya, diuji per jalur, dan bila ditemukan cacat harus diperbaiki + diuji ulang.

---

## 2. Kondisi aplikasi saat ini

Fitur yang sudah berjalan (jadi syarat "sekitar tiga fitur" pada UTS sudah terlampaui):

1. Catat pengeluaran (nominal, kategori, tanggal, catatan opsional) — via AJAX tanpa reload.
2. Hapus pengeluaran — via modal konfirmasi + AJAX.
3. Atur jatah mingguan & bulanan — via AJAX.
4. Kartu ringkasan **Minggu ini** & **Bulan ini**: sisa uang, progress bar, rata-rata harian,
   perkiraan total, jatah aman per hari, perkiraan tanggal uang habis + status Aman/Waspada/Boros.
5. Riwayat pengeluaran dikelompokkan per hari (kartu harian, ikon kategori, total harian).

Tanpa login. Data contoh terisi otomatis saat tabel pengeluaran kosong (`App\Services\DemoData`).

Berkas kunci:

```
app/Http/Controllers/DashboardController.php    Halaman utama + seed demo
app/Http/Controllers/ExpenseController.php      Validasi & simpan/hapus pengeluaran
app/Http/Controllers/SettingController.php      Validasi & ubah jatah
app/Services/SpendingAnalyzer.php               Menyusun kartu mingguan & bulanan
app/Services/DemoData.php                       Data contoh (deterministik per tanggal)
app/Support/PeriodSummary.php                   Semua perhitungan & status kartu
resources/views/dashboard.blade.php             Form input + pengaturan jatah
resources/views/partials/history.blade.php      Riwayat per hari
public/js/app.js                                AJAX, modal <dialog>, toast
tests/Unit/PeriodSummaryTest.php                5 test perhitungan
tests/Feature/DashboardTest.php                 9 test fitur
```

Verifikasi awal di salinan: `php artisan test` → 14 passed / 69 assertions.

---

## 3. UTS — Uji Nilai Batas (BVA)

### 3.1 Aturan yang dipilih

> **Catatan pengeluaran maksimal 100 karakter.**

Alasan pemilihan (sudah disetujui pemilik): batasnya tegas dan tunggal, tidak tercampur aturan
`step`/`min` seperti pada nominal, dan bisa dibuktikan langsung dari antarmuka.

Letak aturan:

| Lapis | Lokasi | Perilaku |
| --- | --- | --- |
| Antarmuka | `resources/views/dashboard.blade.php:125` | `<input id="note" ... maxlength="100">` |
| Server | `app/Http/Controllers/ExpenseController.php` (aturan `'note' => ['nullable','string','max:100']`) | 422 dengan pesan `Catatan tidak boleh lebih dari 100 karakter.` (locale `id`) |

Nilai batas: **B = 100**. Kasus uji: **99** (di bawah), **100** (tepat), **101** (di atas).

### 3.2 Kontrol yang dijaga tetap

Setiap kasus memakai isian lain yang identik:

| Field | Nilai kontrol |
| --- | --- |
| Nominal | `15000` |
| Kategori | `Makan & minum` |
| Tanggal | hari ini (default form) |
| Catatan | string uji di bawah |

### 3.3 String uji (panjang pasti)

`"Nasi goreng "` = 12 karakter. Ulangi **8×** (= 96), lalu tambahkan potongan berikut:

| Kasus | Tambahan | Total karakter |
| --- | --- | --- |
| di bawah batas | `war` | 99 |
| tepat batas | `waru` | 100 |
| di atas batas | `warun` | 101 |

Sediakan skrip kecil untuk menyalin string (contoh, jalankan di terminal):

```bash
base="Nasi goreng "; s=""; for i in $(seq 8); do s="$s$base"; done; printf '%s' "$s"; echo
```

### 3.4 Tabel kasus uji (hasil diharapkan **diisi sebelum eksekusi**)

| # | Masukan catatan | Panjang | Hasil yang diharapkan | Hasil aktual | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | 8×`Nasi goreng ` + `war` | 99 | Tersimpan utuh 99 karakter, toast "Pengeluaran berhasil dicatat.", baris muncul di riwayat dengan catatan lengkap | (isi saat uji) | (isi) |
| 2 | 8×`Nasi goreng ` + `waru` | 100 | Tersimpan utuh 100 karakter, tanpa pesan galat | (isi saat uji) | (isi) |
| 3 | 8×`Nasi goreng ` + `warun` | 101 | Antarmuka menolak kelebihan: field berhenti di 100 karakter (karakter ke-101 tidak masuk), data tersimpan 100 karakter, tanpa galat | (isi saat uji) | (isi) |

Catatan penting untuk laporan: kasus 3 adalah bukti **pertahanan dua lapis**. Lapisan browser
(`maxlength`) mencegah 101 karakter masuk, sedangkan lapisan server menolak bila 101 karakter
dikirim tanpa melewati input. Keduanya harus dijelaskan agar status "lulus" tidak terlihat seperti
kebetulan.

### 3.5 Bukti tambahan lapisan server (tanpa mengubah kode)

Di halaman produksi/lokal, buka DevTools → hapus atribut `maxlength` pada `#note` (atau jalankan
`document.querySelector('#note').removeAttribute('maxlength')`), isi 101 karakter, lalu submit.
Hasil yang diharapkan: galat inline `Catatan tidak boleh lebih dari 100 karakter.` dan data **tidak**
tersimpan. Ini sisi "di atas batas" untuk lapisan server dan boleh dimasukkan sebagai catatan
tambahan pada tabel (bukan menggantikan kasus 3).

### 3.6 Lokasi pengujian & data

Sesuai kesepakatan: **lokal untuk eksperimen, produksi untuk bukti akhir.**

1. Lokal: `php artisan serve`, lalu ulangi tiga kasus untuk memastikan hasilnya konsisten.
2. Produksi: ulangi tiga kasus di https://hematin.gt.tc untuk screenshot laporan.
3. Setelah selesai: data produksi **dibiarkan apa adanya** (tidak di-reset). Pemilik ingin tombol
   reset demo tersedia di aplikasi (lihat bagian 5), jadi pembersihan dilakukan manual bila perlu.

Bukti berupa **screenshot antarmuka** (pilihan pemilik). Simpan dengan pola nama:

```
bukti/uts-01-note-99.png      form terisi 99 karakter + toast sukses
bukti/uts-02-note-100.png     form terisi 100 karakter + toast sukses
bukti/uts-03-note-101.png     field tertahan di 100 + baris riwayat hasil simpan
bukti/uts-04-server-101.png   (opsional) galat server saat maxlength dilepas
```

Setiap screenshot sebaiknya memperlihatkan nilai field dan pesan hasil dalam satu frame. Bila
karakter tidak terlihat utuh, tambahkan keterangan panjang karakter (mis. lewat DevTools
`document.querySelector('#note').value.length`) atau sorot jumlah karakter pada laporan.

---

## 4. UAS — CFG & uji jalur

### 4.1 Fungsi yang dipilih

`App\Support\PeriodSummary::status()` — `app/Support/PeriodSummary.php` (mulai baris 121).

Perilaku yang diharapkan (dari README): status kartu ditentukan oleh sisa uang dan laju pengeluaran
dibanding laju ideal.

- **Boros** — jatah ≤ 0, atau sisa uang minus, atau laju > 120% laju ideal.
- **Waspada** — laju 100%–120% laju ideal.
- **Aman** — laju < 100% laju ideal, atau belum ada hari berjalan / belum ada pengeluaran.

### 4.2 Pseudocode

```
status():
  if (allowance <= 0 || remaining() < 0)      -> 'boros'
  if (elapsedDays() == 0 || spent == 0)       -> 'aman'
  if (pace() > 1.2)                           -> 'boros'
  if (pace() >= 1.0)                          -> 'waspada'
                                              -> 'aman'
```

`pace() = spent / (allowance * elapsedDays / totalDays)` (0 bila laju ideal ≤ 0).

### 4.3 CFG berlabel

```
        [N1] allowance <= 0 ? --T--> [N2] boros --+
              |F                                  |
        [N3] remaining < 0 ? ---T----------------+
              |F                                  |
        [N4] elapsedDays == 0 ? --T--> [N5] aman -+
              |F                                  |
        [N6] spent == 0 ? ------T----------------+
              |F                                  |
        [N7] pace > 1.2 ? ------T----------------+
              |F                                  |
        [N8] pace >= 1.0 ? ----T--> [N9] waspada -+
              |F                                  |
        [N10] aman -------------------------------+
                                                  |
                                             [N11] selesai
```

- Simpul: **11** (N1–N11)
- Sisi: **16**
- Kompleksitas siklomatik: `M = E − N + 2 = 16 − 11 + 2 = 7`
- Pemeriksaan kedua: 6 simpul predikat (N1, N3, N4, N6, N7, N8) → `M = P + 1 = 7` ✔

### 4.4 Jalur independen & hasil yang diharapkan

Basis data uji bersama (dipakai di unit test): periode mingguan **7–13 Des 2026**, hari ini
**10 Des 2026** → `totalDays = 7`, `elapsedDays = 4`, laju ideal = `allowance × 4/7`.

| Jalur | Urutan simpul | Masukan | Hasil diharapkan |
| --- | --- | --- | --- |
| P1 | N1→N2→N11 | `allowance = 0`, `spent = 0` | `boros` |
| P2 | N1→N3→N2→N11 | `allowance = 300000`, `spent = 320000` | `boros` (sisa −20.000) |
| P3 | N1→N3→N4→N5→N11 | `allowance = 300000`, `spent = 0`, hari ini **6 Des** (sebelum periode) | `aman` (elapsed 0) |
| P4 | N1→N3→N4→N6→N5→N11 | `allowance = 300000`, `spent = 0` | `aman` |
| P5 | N1→N3→N4→N6→N7→N2→N11 | `allowance = 300000`, `spent = 210000` (pace 1,225; sisa +90.000) | `boros` |
| P6 | N1→N3→N4→N6→N7→N8→N9→N11 | `allowance = 300000`, `spent = 200000` (pace 1,167) | `waspada` |
| P7 | N1→N3→N4→N6→N7→N8→N10→N11 | `allowance = 300000`, `spent = 150000` (pace 0,875) | `aman` |

Catatan: P4 dan P7 dua-duanya berakhir `aman` tetapi melewati cabang berbeda; P2 dan P5 dua-duanya
`boros` tetapi lewat kondisi berbeda (`remaining < 0` vs `pace > 1.2`). Perbedaan ini wajib
ditunjukkan di laporan agar jalur terlihat benar-benar independen.

### 4.5 Jalur yang tidak dapat dijalankan lewat antarmuka

| Jalur | Alasan |
| --- | --- |
| P1 | Jatah minimum di form dan validasi server adalah Rp10.000 (`SettingController`), sehingga `allowance ≤ 0` tak mungkin terjadi dari UI. Hanya bisa dicapai dengan konstruksi objek langsung di unit test. |
| P3 | Kartu selalu dibangun untuk periode hari ini (`SpendingAnalyzer::summaries()`), jadi `elapsedDays()` tidak pernah 0 dari UI. |

Jelaskan pula bahwa jalur `boros` berbasis `pace > 1.2` (P5) hanya bisa tercapai ketika sisa uang
masih positif; bila sisa minus, P2 sudah menangkap lebih dulu.

### 4.6 Cara menguji

- **Unit test** untuk 7 jalur: tambah `tests/Unit/PeriodSummaryStatusTest.php` di salinan proyek,
  bangun `PeriodSummary` langsung (seperti `tests/Unit/PeriodSummaryTest.php`), satu test per jalur,
  dan pastikan yang gagal/berhasil tercatat apa adanya.
- **Screenshot antarmuka** sebagai bukti tambahan untuk jalur yang bisa dicapai lewat UI (P2, P4, P5,
  P6, P7). Kunci pengaturannya adalah **jatah mingguan**, karena `pace` bergantung pada
  `allowance`. Rumus cepat untuk target laju `p`:

  `allowance = total_pengeluaran_minggu_ini × 7 / (4 × p)`

  Contoh: bila kartu "Minggu ini" menunjukkan pengeluaran Rp180.000, maka
  `allowance = 180000 × 7 / (4 × 1,1) ≈ 286.364` → dibulatkan ke Rp290.000 untuk dapat `waspada`.

  Simpan bukti sebagai `bukti/uas-p2-boros-minus.png`, `bukti/uas-p5-boros-pace.png`, dst.

### 4.7 Kebijakan bila ditemukan cacat

Sesuai kesepakatan: **perbaiki di kode, uji ulang, lalu deploy** ke produksi, dan laporkan
penyebab + hasil uji ulang. Perbaikan tetap hanya di salinan proyek.

Beberapa perilaku yang layak diperiksa hati-hati (belum tentu cacat — verifikasi dulu):

1. `remaining() == 0` pada hari terakhir periode menghasilkan `waspada`, bukan status "uang habis".
   Apakah ini sesuai aturan README ("boros bila sisa minus") atau perlu disesuaikan, putuskan di laporan.
2. `daysLeft()` mengembalikan **1** ketika hari ini sudah melewati akhir periode
   (`totalDays − elapsedDays + 1`), padahal semestinya 0. Di aplikasi kondisi ini tidak terjadi karena
   periode selalu periode berjalan — catat sebagai keterbatasan, bukan cacat produksi.
3. `safeDailyRounded()` memakai `floor` pada pembagian float; nilai batas seperti Rp500/Rp1.000
   bisa meleset satu langkah karena presisi float. Uji dengan angka bulat untuk memastikan.

Bila tidak ada cacat yang terbukti, laporan tetap sah: tuliskan bahwa seluruh jalur teruji berperilaku
sesuai aturan, dan sebutkan temuan pada poin 1–3 sebagai catatan pengamatan.

---

## 5. Fitur tambahan yang diminta: tombol "Reset ke data demo"

Pemilik ingin bisa mengembalikan tampilan ke data demo yang bersih tanpa membuka panel hosting.

> Fitur ini **di luar** dua fitur pengembangan UAS pada bagian 6. Kerjakan hanya bila waktu tersisa.

Perilaku yang disepakati:

- Tombol kecil (gaya sekunder/ghost) di area riwayat atau pengaturan, teks mis. **"Reset data demo"**.
- Wajib lewat **modal konfirmasi** (pakai pola `<dialog>` yang sudah ada di `public/js/app.js` dan
  `resources/views/dashboard.blade.php`), dengan penjelasan bahwa semua pengeluaran akan dihapus dan
  diganti data contoh.
- Proses lewat **AJAX** tanpa reload: hapus semua baris `expenses`, kembalikan `settings` ke nilai
  demo (350.000 / 1.200.000), seed ulang, lalu perbarui kartu ringkasan, riwayat, dan field jatah —
  pola respons sama seperti `ExpenseController::dashboardPayload()`.
- Ada fallback non-JS (redirect + flash message) agar konsisten dengan endpoint lain.
- **Risiko diterima pemilik:** aplikasi tanpa login, jadi siapa pun yang tahu tombolnya bisa
  mereset data. Cukup dijaga modal konfirmasi; tidak perlu kunci/kata sandi. Sebutkan risiko ini
  singkat di laporan/README salinan.

Rancangan teknis yang disarankan (di salinan proyek):

```
routes/web.php                       Route::post('/demo/reset', [DemoController::class, 'reset'])->name('demo.reset');
app/Http/Controllers/DemoController.php   reset(): DemoData::reset() lalu kembalikan JSON/redirect
app/Services/DemoData.php            tambah reset(): DB::transaction { Expense::query()->delete(); Setting::current()->update([...nilai demo]); $this->seedIfEmpty(); }
public/js/app.js                     tangani data-confirm-reset / modal baru, kirim POST + CSRF, tampilkan toast
resources/views/dashboard.blade.php  tombol + <dialog> konfirmasi
README.md                            dokumentasikan tombol + peringatan reset
```

---

## 6. Fitur pengembangan untuk UAS (dua fitur baru)

Dua fitur di bawah adalah pekerjaan pengembangan utama untuk UAS: keduanya **jelas terlihat**, tidak
mengubah skema database, dan tidak menambah dependensi. Objek CFG UAS **tetap**
`App\Support\PeriodSummary::status()` — fitur baru ini bukan pengganti objek yang sudah ditetapkan.

### 6.1 Keputusan wawancara

| Topik | Keputusan |
| --- | --- |
| Paket fitur | **Filter & pencarian riwayat** + **Halaman perbandingan periode** |
| Perubahan database | **Tidak ada** (tanpa tabel/kolom baru) |
| Halaman perbandingan | **Halaman terpisah**, dibuka lewat tombol di **header**, agar beranda tetap clean |
| Isi halaman perbandingan | Angka + **grafik** (CSS murni, tanpa library) |
| Pilihan periode | Toggle **Minggu / Bulan**, selalu mulai dari **Minggu** |
| Label selisih | **Naik / Turun / Sama** (tanpa label berjenjang) |
| Data pembanding kosong | Tampilkan **"Belum ada data pembanding"** |
| Kriteria filter | **Kategori + kata kunci** (tanpa rentang tanggal) |
| Reaksi filter | **AJAX + URL ikut berubah** (bisa di-refresh/dibagikan) |
| Cakupan filter | **Hanya riwayat**; kartu ringkasan tidak terpengaruh |
| Pencarian | **Live saat mengetik**, jeda 300 ms |
| Hasil filter kosong | **Kartu kosong + tombol "Reset filter"** |
| Setelah simpan/hapus | **Filter direset otomatis** |
| Test otomatis | **Ya, untuk kedua fitur** (PHPUnit) |
| Deploy | **Langsung setelah teruji** ke https://hematin.gt.tc |

### 6.2 Fitur 1 — Filter & pencarian riwayat

**Antarmuka.** Di dalam kartu riwayat (`#riwayat`), di atas daftar hari:

1. **Chip kategori** yang bisa di-scroll horizontal di mobile:
   `Semua` · 🍚 Makan & minum · 🧋 Jajan · ⛽ Bensin · 📄 Fotokopi · 🧾 Lainnya.
   Satu chip aktif pada satu waktu, aktif secara default `Semua`, memakai `aria-pressed`.
2. **Kotak cari** berikon kaca pembesar, placeholder `Cari catatan…`, tombol ✕ untuk mengosongkan
   (muncul hanya bila ada teks).
3. **Baris info hasil**: `Menampilkan N transaksi · total RpX` saat filter aktif; bila tidak aktif,
   kembali ke teks lama (`Semua pengeluaran yang sudah kamu catat.` /
   `Menampilkan 40 transaksi terbaru dari N transaksi.`).

**Perilaku.**

| Aksi | Perilaku |
| --- | --- |
| Klik chip kategori | Riwayat diperbarui via AJAX tanpa reload, URL menjadi `?kategori=jajan` |
| Mengetik kata kunci | Menunggu jeda **300 ms** sejak ketikan terakhir, lalu AJAX; nilai di-`trim` |
| Kata kunci < 2 karakter | Dianggap kosong |
| Kata kunci kosong + `Semua` | Kembali ke tampilan default, parameter URL dihapus |
| Kombinasi kategori + kata kunci | Berlaku bersamaan (AND) |
| Tombol ✕ / `Reset filter` | Kategori ke `Semua`, kata kunci kosong, riwayat dimuat ulang |
| Simpan / hapus pengeluaran | **Filter direset otomatis** agar data terbaru langsung terlihat |
| Refresh atau buka URL hasil salin | Filter tetap sama karena dibaca dari query string |
| Hasil kosong | Kartu kosong: ikon 🔍, `Tidak ada transaksi yang cocok`, saran ubah filter, tombol `Reset filter` |

Pencocokan kata kunci: case-insensitive, hanya pada kolom `note`, memakai `LIKE %kata%`
(aman untuk SQLite & MySQL). Catatan `null` tidak ikut cocok.

**URL & permintaan.**

- `/` dengan query `?kategori=<key>&q=<kata>`.
  `kategori` kosong/`semua` = semua; nilai di luar `Category::keys()` diabaikan tanpa error;
  `q` dipotong maksimal 50 karakter.
- AJAX: `GET /riwayat?kategori=…&q=…` + header `Accept: application/json` →
  `{ "history": "<html partial>", "count": 12, "total": "Rp240.000" }`.
- Non-AJAX: `GET /` tetap merender halaman penuh terfilter (jalan tanpa JS).
- JS memakai `history.pushState()` dan menangani `popstate` agar tombol back/forward ikut benar.

**Rancangan teknis.**

```
routes/web.php            Route::get('/riwayat', HistoryController::class)->name('history.index');
app/Http/Controllers/HistoryController.php   __invoke: validasi kategori & q, filter, kirim JSON
app/Models/Expense.php    scopeFiltered(Builder, ?string $category, ?string $keyword): Builder
app/Http/Controllers/DashboardController.php baca query string yang sama untuk SSR awal
resources/views/partials/history-filters.blade.php   (baru) chip + kotak cari + reset
resources/views/partials/history.blade.php           (ubah) include filter + kartu kosong
dashboard.blade.php / public/js/app.js / public/css/app.css   (ubah) state, JS, gaya
```

Catatan: total hasil dihitung dari **seluruh** hasil filter, bukan hanya 40 baris `Expense::recent()`;
endpoint ini tidak mengirim ulang ringkasan; setelah simpan/hapus JS memanggil `GET /riwayat` tanpa
parameter agar filter benar-benar bersih.

### 6.3 Fitur 2 — Halaman "Perbandingan"

**Navigasi.** `GET /perbandingan` → `ComparisonController` → `resources/views/comparison.blade.php`.
Tombol di **header** beranda: `Lihat perbandingan` (gaya sekunder + ikon panah), tetap terlihat di
mobile. Halaman perbandingan punya tautan balik `← Kembali ke dashboard`.

**Isi halaman.**

1. Judul + kalimat penjelas: "Bandingkan pengeluaran periode ini dengan periode sebelumnya."
2. **Toggle** `Minggu` | `Bulan` bergaya segmented control, default Minggu, tercermin di URL
   (`?periode=bulan`) sehingga bisa di-refresh.
3. **Dua angka besar** (periode ini vs sebelumnya) dengan label tanggal, mis. `7–13 Des 2026` vs
   `30 Nov–6 Des 2026`; untuk bulanan `Desember 2026` vs `November 2026`.
4. **Pil selisih**: `↑ Naik Rp45.000 (18%)` (warna bahaya), `↓ Turun Rp20.000 (9%)` (warna aman),
   atau `= Sama dengan periode lalu` (netral), dan `Belum ada data pembanding` bila pembanding Rp0.
5. **Grafik CSS murni**: dua batang (periode lalu vs sekarang) dengan tinggi relatif terhadap nilai
   maksimum, label nominal, animasi tumbuh saat dimuat; plus batang harian 7 atau 30 kolom dengan
   hari ini disorot. Legenda sederhana + `aria-label`.
6. Catatan kecil: "Perbandingan memakai total pengeluaran pada periode berjalan, bukan proyeksi."
7. Bila kedua periode kosong: keadaan kosong ramah + tombol kembali ke dashboard.

**Aturan & kasus pinggir.**

| Kondisi | Tampilan |
| --- | --- |
| Lalu Rp0, ini > Rp0 | Nominal ini tampil; pil berbunyi **"Belum ada data pembanding"** (tanpa panah/persen) |
| Ini Rp0, lalu > Rp0 | `Turun 100%` |
| Keduanya Rp0 | Keadaan kosong, tanpa perhitungan |
| Nominal sama (> 0) | `Sama dengan periode lalu`, tanpa persentase |
| Persentase > 999% | Ditampilkan `>999%` agar layout aman |
| Pembulatan | Persen ke bilangan bulat; nominal lewat `Rupiah::format()` |

Definisi periode mengikuti aplikasi: minggu Senin–Minggu (pembanding = 7 hari sebelumnya); bulan
kalender (pembanding = bulan penuh sebelumnya); hari ini dihitung sebagai hari berjalan.

**Rancangan teknis.**

```
routes/web.php            Route::get('/perbandingan', ComparisonController::class)->name('comparison');
app/Services/PeriodComparison.php   build(CarbonImmutable $today, string $period, Setting $setting)
                                    -> current/previous start-end, currentTotal, previousTotal,
                                       difference, percentChange (null bila pembanding 0),
                                       direction (naik|turun|sama|tanpa-pembanding), caption, dailySeries
app/Support/Comparison.php          value object hasil perhitungan
resources/views/comparison.blade.php              (baru) halaman + toggle
resources/views/partials/comparison-chart.blade.php (baru) dua batang + batang harian
resources/views/partials/summary-grid.blade.php     (ubah) tombol di header
public/css/app.css                                  (ubah) blok .comparison-*
```

Tinggi batang dihitung di server sebagai persentase (`height: X%`) + transisi CSS, jadi tidak butuh
JS untuk layout. Tanpa tabel/kolom baru, hanya query agregat `expenses`. Halaman tetap benar tanpa JS
(toggle = tautan `?periode=…`).

### 6.4 Batasan desain

- **Tanpa dependensi baru** (tanpa Chart.js/Alpine/npm); CSS + vanilla JS yang sudah ada.
- Konsisten dengan bahasa visual sekarang: kartu `border-radius` besar, label `eyebrow`, badge/pil,
  warna status yang sudah ada (`aman`, `waspada`, `boros`).
- Teks isi tidak di bawah 14 px, kontras cukup, target sentuh ≥ 40 px, mobile-first.
- Aksesibilitas: chip `aria-pressed`, input cari berlabel, grafik `role="img"` + `aria-label`,
  tombol reset berteks jelas.
- **Jangan mengubah** `PeriodSummary::status()` dan perhitungan ringkasan — laporan UAS bergantung padanya.

### 6.5 Rencana pengujian

Test otomatis wajib untuk kedua fitur. Target: 14 test lama tetap lulus + ±15 test baru.

`tests/Feature/HistoryFilterTest.php`
- filter kategori saja; kata kunci saja (case-insensitive); kombinasi (AND);
  kategori tidak valid diabaikan; kata kunci 1 karakter dianggap kosong;
  hasil kosong menampilkan kartu + tombol reset; JSON `{history, count, total}` benar
  (total seluruh hasil, bukan hanya 40 baris); kata kunci berisi HTML di-escape.

`tests/Unit/PeriodComparisonTest.php`
- naik/turun/sama; pembanding nol → `tanpa-pembanding` + persen `null`; ini nol & lalu > 0 → turun 100%;
  keduanya nol → kosong; batas minggu (Senin) dan bulan (awal/akhir bulan, pergantian tahun); persen > 999%.

`tests/Feature/ComparisonPageTest.php`
- halaman 200 dan memuat dua nominal + pil selisih; `?periode=bulan` mengganti label;
  `?periode=ngawur` jatuh ke minggu; tautan "Lihat perbandingan" ada di dashboard.

Uji manual + screenshot bukti:

| Kode | Skenario | Berkas |
| --- | --- | --- |
| F1 | Chip `Jajan` aktif, URL berubah | `bukti/fitur1-kategori.png` |
| F2 | Kata kunci `kopi` | `bukti/fitur1-cari.png` |
| F3 | Kombinasi kategori + kata kunci | `bukti/fitur1-kombinasi.png` |
| F4 | Hasil kosong + reset berfungsi | `bukti/fitur1-kosong.png` |
| F5 | Simpan saat filter aktif → filter bersih | `bukti/fitur1-reset-setelah-simpan.png` |
| F6 | Halaman perbandingan mode Minggu | `bukti/fitur2-minggu.png` |
| F7 | Toggle Bulan | `bukti/fitur2-bulan.png` |
| F8 | Kondisi "Belum ada data pembanding" | `bukti/fitur2-tanpa-pembanding.png` |
| F9 | Tampilan mobile | `bukti/fitur2-mobile.png` |

Untuk memaksa kondisi "Belum ada data pembanding": pakai test otomatis + data uji sementara di lokal
(data demo selalu terisi sejak awal bulan, jadi pembanding hanya kosong pada tanggal 1–7). Catat cara
yang dipakai di laporan agar jujur.

### 6.6 Deploy setelah teruji (InfinityFree)

1. `php artisan test` di salinan; semua harus lulus.
2. Unggah berkas yang berubah via FTP: `routes/web.php`, controller baru, service/support baru, view
   baru + view yang diubah, `public/css/app.css`, `public/js/app.js`.
3. Hapus `storage/framework/views/*.php` agar Blade baru dipakai.
4. Tidak ada migrasi (tanpa perubahan skema).
5. Verifikasi di https://hematin.gt.tc: filter (AJAX + URL), `/perbandingan`, toggle, grafik,
   `?v=` aset berubah, halaman 200, route tak dikenal 404, serta simpan & hapus tidak regresi.
6. Bersihkan berkas sementara di server.

### 6.7 Asumsi terbuka

| Hal | Asumsi |
| --- | --- |
| Panjang minimum kata kunci | 2 karakter |
| Nama parameter | `kategori`, `q`, `periode` (`minggu`/`bulan`) |
| Batas 40 baris riwayat | Tetap; info hasil menghitung seluruh hasil filter |
| Warna selisih | Naik = warna bahaya (merah), turun = warna aman |
| Judul halaman | "Perbandingan pengeluaran" |
| Grafik harian | Batang per hari periode berjalan (7/30 kolom) |
| Commit | Satu commit per fitur, pesan Indonesia sesuai kebiasaan repo |

## 7. Laporan (dua berkas `.docx` → PDF)

Format mengikuti struktur pada instruksi, **ringkas** (bukan bab panjang), dan memakai placeholder
`[NAMA]`, `[NIM]`, `[KELAS]`.

**Laporan UTS** — 4 bagian:
1. Identitas & aplikasi (nama, NIM, kelas, nama aplikasi, tautan GitHub, tautan produksi).
2. Fitur & aturan batas (fitur "Catat pengeluaran", aturan 100 karakter, nilai batas 100, alasan).
3. Tabel kasus uji (99/100/101 dengan kolom masukan, hasil diharapkan, hasil aktual, status).
4. Bukti & kesimpulan (screenshot bernomor yang dirujuk tabel + penjelasan dua lapis validasi).

**Laporan UAS** — 4 bagian:
1. Identitas, aplikasi (tautan InfinityFree + GitHub), fungsi `PeriodSummary::status()`, letak kode
   (`app/Support/PeriodSummary.php:121`), dan perilaku yang diharapkan.
2. CFG berlabel N1–N11 + perhitungan `M = 16 − 11 + 2 = 7` (tunjukkan juga `P + 1`).
3. Tabel jalur P1–P7: urutan simpul, masukan, hasil diharapkan, hasil aktual, bukti, dan alasan
   untuk P1 & P3 yang tidak dapat dijalankan lewat UI.
4. Kesimpulan & tindak lanjut (perilaku yang terverifikasi; bila ada cacat: penyebab, perbaikan,
   hasil uji ulang).

**Lampiran sesi chat LLM:** sertakan **keduanya** —

- tautan langsung ke berkas transkrip di GitHub (agar dosen bisa membuka bila terlalu besar), dan
- salinan tersamarkan sebagai cadangan.

Wajib disamarkan sebelum dipublikasikan: kata sandi panel hosting, kata sandi FTP, kata sandi MySQL,
serta token/kunci apa pun. Transkrip di folder `SESI CHAT LLM/` **mengandung kredensial asli** —
jangan pernah dilampirkan apa adanya. Buat `SESI CHAT LLM/sesi_chat_tersamarkan.md` di salinan proyek,
ganti nilai sensitif dengan `***`, lalu tautkan berkas itu.

---

## 8. Urutan kerja yang disarankan

1. Salin proyek, jalankan `composer install`, `php artisan migrate --seed`, `php artisan serve`,
   pastikan `php artisan test` hijau (14 passed).
2. UTS dulu (paling cepat selesai):
   a. Jalankan tiga kasus BVA di lokal, catat hasil.
   b. Ulangi di produksi, ambil screenshot.
   c. Susun `.docx` UTS, ekspor PDF.
3. Fitur 1 — filter & pencarian riwayat: endpoint + partial + JS + CSS → test → uji manual.
4. Fitur 2 — halaman perbandingan: service + value object → controller + view + grafik → test →
   uji manual. Jalankan seluruh test (lama + baru).
5. Deploy kedua fitur ke InfinityFree, verifikasi, ambil screenshot bukti (F1–F9).
6. UAS:
   a. Tambah unit test 7 jalur `status()`, jalankan, catat hasil aktual.
   b. Ambil screenshot kartu status untuk P2/P4/P5/P6/P7 di lokal lalu produksi.
   c. Bila ada cacat: perbaiki, uji ulang, deploy, dokumentasikan.
   d. Susun `.docx` UAS, ekspor PDF.
7. Fitur reset demo + penghitung karakter (opsional, bila waktu mencukupi): implementasi, uji, deploy,
   perbarui README salinan.
8. Samarkan transkrip, tautkan di lampiran kedua laporan.

---

## 9. Keputusan & asumsi yang masih terbuka

| Hal | Status |
| --- | --- |
| Aturan BVA | Diputuskan: catatan 100 karakter. |
| Fungsi UAS | Diputuskan: `PeriodSummary::status()`. |
| Bukti uji | Diputuskan: screenshot antarmuka. Unit test PHPUnit dipakai sebagai alat bantu pengujian, bukan bukti utama — konfirmasi ulang bila dosen meminta kode test. |
| Diagram CFG | Diputuskan: teks (ASCII/Mermaid) di dalam dokumen, bukan gambar. |
| Data produksi setelah uji | Dibiarkan apa adanya, dengan tombol reset demo disediakan di aplikasi. |
| Alat pembuat `.docx` | Belum diputuskan (pandoc, python-docx, atau penyusunan manual). Pilih yang tersedia di mesin; bila tidak ada, tulis teks + tabel siap tempel ke Word. |
| Screenshot di laporan | Diasumsikan ditempel langsung ke `.docx` dengan nomor gambar dan dirujuk di tabel. |
| Tambahan penanda panjang karakter di form | Diusulkan (bukan syarat) agar bukti 99/100/101 lebih mudah dibaca, mis. penghitung `x/100` di bawah field catatan — hanya di salinan proyek. |
| Identitas | Placeholder `[NAMA]`, `[NIM]`, `[KELAS]`; diisi pemilik sebelum ekspor PDF. |
| Dua fitur UAS | Diputuskan: filter & pencarian riwayat + halaman perbandingan (rincian di bagian 6). |
| Halaman perbandingan | Diputuskan: halaman terpisah `/perbandingan` dengan tombol di header. |
| Database | Diputuskan: tidak ada perubahan skema untuk kedua fitur. |

---

## 10. Status pengerjaan — yang sudah selesai (per 11 Desember 2026)

Bagian ini hanya mencatat **apa yang sudah dikerjakan di salinan proyek**, supaya pengerjaan UAS
(atau pengulangan laporan) tidak perlu mengulang pekerjaan yang sama. Aturan, keputusan, dan
rencana pada bagian 1–9 tidak berubah.

### 10.1 UTS — selesai

- Aturan yang diuji tetap **catatan maksimal 100 karakter** (B = 100), dijalankan **lewat antarmuka**
  di server lokal (`php artisan serve`), dengan nilai kontrol sesuai bagian 3.2.
- Empat pengujian dijalankan dan semuanya **lulus**:
  | # | Kasus | Hasil aktual |
  | --- | --- | --- |
  | 1 | 99 karakter | tersimpan utuh 99 karakter, toast "Pengeluaran berhasil dicatat." |
  | 2 | 100 karakter | tersimpan utuh 100 karakter, tanpa galat |
  | 3 | 101 karakter lewat form | field berhenti di 100 karakter; data tersimpan 100 karakter |
  | 4 | 101 karakter dengan `maxlength` dilepas | server menolak, galat `The note field must not be greater than 100 characters.`, data tidak tersimpan |
- Bukti screenshot (7 berkas) ada di `bukti/`: `uts-01-masukan.png`, `uts-01-hasil.png`,
  `uts-02-masukan.png`, `uts-02-hasil.png`, `uts-03-masukan.png`, `uts-03-hasil.png`,
  `uts-04-server-101.png`. Nama berkas berbeda dari usulan bagian 3.6 karena tiap kasus dipisah
  menjadi "masukan" dan "hasil".
- Catatan jujur untuk laporan: pesan galat server masih berbahasa Inggris karena folder `lang/`
  belum ada (bagian 3.1 menyebut pesan `id`); ini **bukan** cacat yang perlu diperbaiki untuk UAS.

### 10.2 Laporan UTS — selesai (PDF & DOCX)

- `laporan/Laporan-UTS-HEMATIN-final.pdf` — 7 halaman, memuat bagian 1–4 + lampiran sesuai
  bagian 7, gambar bukti tertempel dengan nomor dan dirujuk tabel.
- `laporan/Laporan-UTS-HEMATIN-final.docx` — versi Word dengan isi identik (dibuat ulang, bukan
  konversi), 7 halaman, 55 paragraf, 7 tabel, 7 gambar, hyperlink aktif. Baris tabel diberi
  `w:cantSplit` agar tidak terpotong antar halaman.
- `laporan/laporan-uts.html` — sumber laporan (CSS A4) yang dipakai untuk mencetak PDF.
- Alur pembuatan ulang: `python .tools/buat-docx.py` → DOCX; PDF dicetak dari HTML lewat
  `.tools/cetak-laporan.mjs`; pemeriksaan DOCX lewat Word COM (`.tools/cek-docx.ps1`) lalu render
  per halaman (`.tools/pratinjau-pdf.mjs` / pypdfium2).
- **Masih memakai domain `https://hematin.gt.tc`** (v1). Bila v2 sudah di-deploy, perbarui domain di
  `laporan/laporan-uts.html`, cetak ulang PDF, lalu jalankan ulang `python .tools/buat-docx.py`.

### 10.3 Transkrip sesi chat — sudah disamarkan & diunggah

- `SESI CHAT LLM/sesichat_uts` (transkrip sesi UTS) sudah diunggah ke GitHub: commit `042f824`,
  lalu dipindahkan ke dalam folder `SESI CHAT LLM/` pada commit `9c4dbe0`.
- Kredensial di dalamnya sudah diganti `***` sebelum unggah dan diverifikasi 0 sisa kemunculan:
  kata sandi FTP, `APP_KEY` Laravel, serta token pemasangan `hmt-…`.
- `SESI CHAT LLM/sesichat` juga sudah disamarkan di salinan kerja (sandi FTP 16×, `APP_KEY` 2×,
  token installer) tetapi **perubahannya belum di-commit**.
- Peringatan lama tetap berlaku: riwayat git masih menyimpan kredensial asli, jadi sandi FTP
  InfinityFree sebaiknya diganti.

### 10.4 Berkas bantu & kondisi repo

- `.tools/`: `uji-uts.mjs` (menjalankan 4 kasus BVA lewat browser + screenshot), `buat-docx.py`,
  `cek-docx.ps1`, `cetak-laporan.mjs`, `pratinjau-pdf.mjs` (folder ini di-gitignore).
- `.gitignore` diperbarui untuk mengecualikan `.tools/`. Perubahan ini **belum di-commit**.
- Sudah ter-commit & ter-push: `SESI CHAT LLM/sesichat_uts` (lihat 10.3).
- **Belum di-commit** (masih untracked/modified): `laporan/`, `bukti/`, `.tools/`, `handoff.md`,
  `instruksi_UTS.md`, `instruksi_UAS.md`, panduan HTML dosen, `.gitignore`, dan `SESI CHAT LLM/sesichat`.
- Server lokal sudah dimatikan; data uji tidak di-reset karena tidak dibutuhkan.

### 10.5 Yang belum dikerjakan (titik mulai untuk UAS)

1. **UAS — uji white-box** `PeriodSummary::status()`: buat `tests/Unit/PeriodSummaryStatusTest.php`
   untuk 7 jalur P1–P7 (bagian 4.4), jalankan, catat hasil aktual, ambil screenshot kartu status
   untuk jalur yang bisa dicapai lewat UI (P2, P4, P5, P6, P7).
2. **Dua fitur pengembangan UAS** (bagian 6): filter & pencarian riwayat, lalu halaman
   `/perbandingan`. Belum ada satu baris pun yang dibuat.
3. **Deploy v2 ke `hematinv2.gt.tc`** belum dilakukan; setelah deploy, jalankan ulang
   `BASE_URL=https://hematinv2.gt.tc node .tools/uji-uts.mjs` dan perbarui domain di laporan.
4. **Laporan UAS** (`PDF` + `DOCX`) belum dibuat; struktur 4 bagian ada di bagian 7. Skrip
   `buat-docx.py` bisa disalin/diadaptasi sebagai kerangka.
5. Fitur opsional "Reset data demo" (bagian 5) belum dibuat.

### 11. Status pengerjaan — UAS white-box (12 Desember 2026)

Bagian ini hanya mencatat apa yang sudah dikerjakan. Aturan dan rencana pada bagian 1–9 tetap
berlaku, kecuali tiga keputusan di 11.1 yang mengubah cakupan.

#### 11.1 Keputusan wawancara 12 Des 2026

| Topik | Keputusan |
| --- | --- |
| Tautan aplikasi di laporan UAS | `https://hematin.gt.tc` (kode v2 sudah live di domain ini; `hematinv2.gt.tc` tidak dibuat) |
| Cakupan UAS | **Hanya uji white-box + laporan.** Dua fitur pengembangan pada bagian 6 (filter riwayat, halaman perbandingan) **tidak** dikerjakan |
| Bila ditemukan cacat | Perbaiki bila terbukti. Hasil pengujian: tidak ada cacat yang terbukti, jadi kode aplikasi tidak diubah |

#### 11.2 Yang sudah dikerjakan

- **Unit test jalur** `tests/Unit/PeriodSummaryStatusTest.php`: 14 uji (P1–P7 + 7 kasus tepat di batas),
  56 asersi, semuanya lulus. Log eksekusi: `bukti/uas-log-uji-jalur.txt`.
- **CFG bernomor** untuk `PeriodSummary::status()`: 12 simpul (N1 Masuk, enam keputusan, empat
  hasil, N12 Keluar), 17 sisi, `V(G) = 17 − 12 + 2 = 7` (`P + 1 = 6 + 1 = 7`). Penomoran dan label
  panah (Ya/Tidak) mengikuti panduan Bab 2. Diagram dibuat oleh `.tools/buat-cfg.py` →
  `laporan/cfg-status.svg`, lalu `node .tools/cfg-png.mjs` → `laporan/cfg-status.png` untuk DOCX.
- **Bukti antarmuka** (data disiapkan `.tools/uas-siapkan-data.php`, dipotret `.tools/tangkap-uas.mjs`):
  `bukti/uas-p2-boros-sisa-minus.png`, `bukti/uas-p4-aman-belum-ada-pengeluaran.png`,
  `bukti/uas-p5-boros-laju-bulanan.png`, `bukti/uas-p6-waspada.png`, `bukti/uas-p7-aman.png`.
- **Laporan UAS**: `laporan/laporan-uas.html` (sumber A4) → `laporan/Laporan-UAS-HEMATIN.pdf`
  (11 halaman) dan `laporan/Laporan-UAS-HEMATIN-final.docx` (11 halaman, 7 tabel, 6 gambar,
  hyperlink aktif). DOCX dibangun `.tools/buat-docx-uas.py` yang menggabungkan `buat-docx.py`
  dengan isi `uas-docx-body.py`.
- Perintah ulang: `python .tools/buat-cfg.py` → `node .tools/cfg-png.mjs` →
  `node .tools/cetak-laporan.mjs laporan/laporan-uas.html laporan/Laporan-UAS-HEMATIN.pdf` →
  `python .tools/buat-docx-uas.py` → `powershell -File .tools/cek-docx-uas.ps1`.

#### 11.3 Hasil pengujian dan pengamatan

Ketujuh jalur menghasilkan status sesuai aturan (Aman/Waspada/Boros), termasuk nilai batas laju
tepat 100% dan tepat 120% yang tetap Waspada. Cakupan yang dilaporkan: 12 dari 12 simpul dan 17 dari
17 sisi (100%), dihitung manual karena tidak ada xdebug/pcov. **Tidak ditemukan cacat**, sehingga tidak ada
perbaikan kode; satu-satunya berkas baru adalah berkas uji. Empat pengamatan dicatat di laporan
bagian 4.2 (bukan cacat): README tumpang tindih di tepat 100%, sisa Rp0 pada hari terakhir berstatus
Waspada, `daysLeft()` bernilai 1 saat hari melewati akhir periode, dan `daysLeft()` bernilai 8 saat
periode belum dimulai.

#### 11.4 Catatan teknis yang perlu diingat

- PHP di mesin ini tidak memasang **xdebug/pcov**, jadi cakupan sisi dihitung dari jalur yang
  dieksekusi (16 dari 16 sisi) dan cabang dibuktikan lewat nilai predikat, perbedaan pesan
  `statusMessage()`, serta badge pada tangkapan layar.
- Pada 12 Des kartu mingguan berada di hari ke-6 dari 7, sehingga jalur P5 (laju > 120% dengan sisa
  positif) mustahil muncul di kartu mingguan (maksimum 116,7%); P5 dibuktikan pada kartu bulanan.
  P1 dan P3 hanya dapat dicapai lewat objek buatan (lihat laporan bagian 3.5).
- Data uji lokal diubah lewat PDO lalu dipulihkan dari `.tools/database.backup.sqlite`; data
  produksi tidak disentuh.

#### 11.5 Transkrip sesi dan repo

- Transkrip sesi UAS disamarkan dengan `.tools/samarkan-uas.py` (sandi FTP 48×, APP_KEY 14× termasuk
  potongannya, token pemasang 15×, token nama berkas 8× → `***`), lalu disalin ke
  `SESI CHAT LLM/sesichat_uas`. Verifikasi ulang: 0 sisa kredensial.
- Commit `477ba5f` memuat berkas uji, bukti, laporan, transkrip, dan skrip `.tools`; bersama commit
  desain `a5ab842` sudah di-push ke `origin/main` (`9c4dbe0..477ba5f`).
- Berkas asli `sesichat_uas` di akar proyek masih berisi kredensial asli dan di-gitignore
  (`/sesichat_uas`). Jangan pernah di-commit; boleh dihapus setelah transkrip tersamarkan aman.

#### 11.6 Yang belum dikerjakan

- Dua fitur pengembangan bagian 6 dan fitur "Reset data demo" (bagian 5) tidak dikerjakan.

### 12. Pembersihan riwayat git (12 Desember 2026)

Bagian ini mencatat pekerjaan pembersihan kredensial pada riwayat repositori. Tidak ada aturan
permainan pada bagian 1–10 yang berubah.

#### 12.1 Masalah

Sandi FTP/panel, `APP_KEY`, token pemasang (`hmt-…`), dan token nama berkas pemasang (`init-…`)
pernah ikut ter-commit, yaitu pada `.tools/samarkan-uas.py` (commit `477ba5f`) dan pada transkrip
`SESI CHAT LLM/sesichat` serta `SESI CHAT LLM/sesichat_uts` versi lama. Berkas transkrip tetap
memuat nilai asli karena isinya merekam perintah penyamaran itu sendiri.

#### 12.2 Cara dibersihkan

- `.tools/bersihkan-tree.py` mengganti pola kredensial pada semua berkas teks. Pola **tidak**
  ditulis di skrip, melainkan dibaca dari `.tools/_pola.txt` yang di-gitignore dan sudah dihapus.
- Skrip itu dipakai dua kali: untuk merapikan berkas kerja (`init-…` di transkrip UTS), lalu sebagai
  `git filter-branch --tree-filter` atas seluruh commit `main`.
- Pemeriksaan: keempat pola dicari dengan `git grep` pada setiap commit (`git rev-list main`).

#### 12.3 Hasil

- Seluruh 17 commit di `main` bersih: 0 kemunculan keempat pola.
- Isi berkas pada `HEAD` tetap sama dengan kondisi kerja sebelum penulisan ulang; hanya teks
  kredensial yang berubah.
- Force push dilakukan dengan `--force-with-lease`: `main` berpindah dari `bcabcf2` ke `77eaf62`.
  **Semua hash commit berubah**, jadi tautan commit lama di catatan/laporan tidak berlaku lagi.
- Berkas cadangan (`cadangan-riwayat-lama`, `refs/original`, dan bundle lokal) sudah dihapus.

#### 12.4 Batasan yang perlu diingat

Commit lama masih dapat dibuka lewat URL SHA langsung (mis. `bcabcf2`, `477ba5f`) karena GitHub
menyimpan objek tak terjangkau untuk sementara. Karena itu **sandi FTP/panel tetap harus diganti**
di InfinityFree; bila perlu benar-benar hilang, minta GitHub Support membersihkan *cached views*
commit tersebut. Setiap ekspor transkrip baru harus disamarkan dulu dengan
`python .tools/samarkan-uas.py <masukan> "SESI CHAT LLM/<nama>"` sebelum di-commit.
