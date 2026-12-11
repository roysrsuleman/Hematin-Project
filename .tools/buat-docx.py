"""Bangun laporan/Laporan-UTS-HEMATIN-final.docx dari isi laporan UTS (setara PDF final).

Jalankan dari akar proyek:  python .tools/buat-docx.py
Butuh: python-docx (pip install python-docx)
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "laporan", "Laporan-UTS-HEMATIN-final.docx")

GREEN = RGBColor(0x0F, 0x6B, 0x46)
DARK = RGBColor(0x16, 0x21, 0x1C)
MUTED = RGBColor(0x4C, 0x5A, 0x53)
BORDER = "B9C6BF"
HEAD_FILL = "EAF3EE"
ALT_FILL = "F7FAF8"
NOTE_FILL = "F4F7F5"

doc = Document()

# --- Halaman A4 dan margin -------------------------------------------------
sec = doc.sections[0]
sec.page_width = Mm(210)
sec.page_height = Mm(297)
sec.top_margin = Mm(18)
sec.bottom_margin = Mm(16)
sec.left_margin = Mm(16)
sec.right_margin = Mm(16)

# --- Gaya dasar ------------------------------------------------------------
normal = doc.styles["Normal"]
normal.font.name = "Segoe UI"
normal.font.size = Pt(10.5)
normal.font.color.rgb = DARK
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
pf = normal.paragraph_format
pf.space_after = Pt(6)
pf.line_spacing = 1.15

for name, size in (("Heading 1", 19), ("Heading 2", 12.5), ("Heading 3", 10.8)):
    st = doc.styles[name]
    st.font.name = "Segoe UI"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = DARK if name == "Heading 1" else (GREEN if name == "Heading 2" else DARK)
    st.font.italic = False
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
    st.paragraph_format.space_before = Pt(2 if name == "Heading 1" else 12)
    st.paragraph_format.space_after = Pt(4 if name == "Heading 1" else 6)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.line_spacing = 1.1

doc.core_properties.title = "Laporan UTS — Pengujian Nilai Batas HEMATIN"
doc.core_properties.author = "Roys R. Suleman"


# --- Pembantu --------------------------------------------------------------
def add_hyperlink(paragraph, url, text, size=None):
    r_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi"):
        fonts.set(qn(attr), "Segoe UI")
    rpr.append(fonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0F5C3F")
    rpr.append(color)
    if size:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(size * 2)))
        rpr.append(sz)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(u)
    run.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    link.append(run)
    paragraph._p.append(link)


INLINE = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)")


def add_runs(paragraph, text, size=None, color=None, bold=False):
    """Tulis teks dengan markup sederhana: `kode`, **tebal**, *miring*."""
    for token in INLINE.split(text):
        if not token:
            continue
        if token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.font.size = Pt(size - 1.2 if size else 8.8)
        elif token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            run.italic = True
        else:
            run = paragraph.add_run(token)
        if size:
            run.font.size = Pt(size)
        if color is not None:
            run.font.color.rgb = color
        if bold:
            run.bold = True
    return paragraph


def para(text="", style=None, size=None, color=None, bold=False, after=6,
         align=None, keep_next=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_after = Pt(after)
    if keep_next:
        p.paragraph_format.keep_with_next = True
    if align is not None:
        p.alignment = align
    if text:
        add_runs(p, text, size=size, color=color, bold=bold)
    return p


def h2(text):
    p = doc.add_heading(level=2)
    add_runs(p, text)
    # garis bawah hijau
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), "0F6B46")
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p


def h3(text):
    p = doc.add_heading(level=3)
    add_runs(p, text)
    return p


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def header_repeat(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def fill_cell(cell, text, size=9.2, bold=False, fill=None, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.line_spacing = 1.05
    add_runs(p, text, size=size, color=color, bold=bold)
    if fill:
        shade(cell, fill)


def make_table(headers, rows, widths, size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    hdr = table.rows[0]
    header_repeat(hdr)
    for i, text in enumerate(headers):
        fill_cell(hdr.cells[i], text, size=size, bold=True, fill=HEAD_FILL)
    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        fill = ALT_FILL if r_idx % 2 == 1 else None
        for i, value in enumerate(row):
            fill_cell(cells[i], value, size=size, fill=fill)
    for row in table.rows:
        no_split(row)
        for i, width in enumerate(widths):
            row.cells[i].width = Cm(width)
    # jarak setelah tabel
    para("", after=4)
    return table


def note_box(lines):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = table.rows[0].cells[0]
    cell.width = Cm(17.8)
    cell.text = ""
    shade(cell, NOTE_FILL)
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz, color in (("top", 4, NOTE_FILL), ("bottom", 4, NOTE_FILL),
                            ("right", 4, NOTE_FILL), ("left", 18, "0F6B46")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.1
        add_runs(p, line, size=9.3)
    para("", after=4)


def figure(path, caption, width_cm=14.2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(ROOT, path), width=Cm(width_cm))
    cap = para(caption, size=8.8, color=MUTED, after=10)
    return cap


# --- Judul -----------------------------------------------------------------
k = para("LAPORAN UJIAN TENGAH SEMESTER — PENGUJIAN PERANGKAT LUNAK",
         size=8.5, color=GREEN, bold=True, after=4)
for run in k.runs:
    rPr = run._element.get_or_add_rPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:val"), "24")
    rPr.append(spacing)

h1 = doc.add_heading(level=1)
add_runs(h1, "Pengujian Nilai Batas Aturan Panjang Catatan pada Aplikasi HEMATIN")
para("Metode *Boundary Value Analysis* pada formulir “Catat pengeluaran”",
     size=11, color=MUTED, after=14)

# --- 1. Identitas ----------------------------------------------------------
h2("1. Identitas dan aplikasi")
identitas = [
    ("Nama", "Roys R. Suleman"),
    ("NIM", "531424006"),
    ("Kelas", "A — Sistem Informasi"),
    ("Nama aplikasi", "HEMATIN — pencatat pengeluaran anak kos dan perkiraan kapan uang habis"),
    ("Repositori GitHub", ("https://github.com/roysrsuleman/Hematin-Project.git",
                           "https://github.com/roysrsuleman/Hematin-Project.git")),
    ("Aplikasi berjalan", ("https://hematin.gt.tc", "https://hematin.gt.tc")),
    ("Tanggal pengujian", "11 Desember 2026"),
]
t = doc.add_table(rows=0, cols=2)
t.style = "Table Grid"
t.autofit = False
for label, value in identitas:
    ident_row = t.add_row()
    no_split(ident_row)
    cells = ident_row.cells
    fill_cell(cells[0], label, size=9.5, bold=True, fill=ALT_FILL)
    cells[0].width = Cm(5.7)
    cells[1].width = Cm(12.1)
    cells[1].text = ""
    p = cells[1].paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    if isinstance(value, tuple):
        add_hyperlink(p, value[0], value[1], size=9.5)
    else:
        add_runs(p, value, size=9.5)
para("", after=4)

para("Aplikasi HEMATIN dipakai mahasiswa untuk mencatat pengeluaran harian. Pengguna mengisi "
     "nominal, kategori, tanggal, dan catatan opsional pada formulir “Catat pengeluaran”. Data "
     "tersimpan tanpa memuat ulang halaman, lalu kartu ringkasan dan riwayat pengeluaran ikut "
     "diperbarui.")
para("Lingkungan eksekusi: Windows 11 · PHP 8.5.10 · Laravel 12.76.0 · basis data SQLite · "
     "Google Chrome 160 · lebar jendela 1280 × 1000 piksel.", size=8.8, color=MUTED, after=12)

# --- 2. Fitur dan aturan ---------------------------------------------------
h2("2. Fitur dan aturan batas")
h3("2.1 Fitur yang diuji")
para("Formulir **Catat pengeluaran**, khususnya isian **Catatan** (kolom `note`). Isian ini "
     "opsional, tetapi bila diisi panjangnya dibatasi.")

h3("2.2 Aturan batas")
note_box([
    "**Aturan:** catatan pengeluaran maksimal **100 karakter**.",
    "**Nilai batas:** B = 100.",
    "**Nilai uji:** 99 (tepat di bawah batas), 100 (tepat pada batas), 101 (tepat di atas batas).",
])
para("Aturan ini ditegakkan pada dua lapis:")
make_table(
    ["Lapis", "Letak", "Perilaku"],
    [
        ["Antarmuka",
         "`resources/views/dashboard.blade.php`, elemen `<input id=\"note\" maxlength=\"100\">`",
         "Peramban menahan ketikan ke-101, sehingga isian berhenti pada 100 karakter."],
        ["Server",
         "`app/Http/Controllers/ExpenseController.php`, aturan validasi `'note' => ['nullable','string','max:100']`",
         "Permintaan dengan catatan lebih dari 100 karakter ditolak dengan status 422 dan data tidak disimpan."],
    ],
    widths=[3.2, 7.5, 7.1],
)

h3("2.3 Isian kontrol")
para("Agar hasil hanya dipengaruhi oleh panjang catatan, isian lain dijaga tetap sama pada ketiga kasus:")
make_table(
    ["Isian", "Nilai"],
    [
        ["Nominal", "15000"],
        ["Kategori", "Makan & minum"],
        ["Tanggal", "11 Desember 2026 (nilai bawaan formulir, yaitu hari pengujian)"],
        ["Catatan", "String uji pada tabel 3, panjang berbeda tiap kasus"],
    ],
    widths=[5.3, 12.5],
)

h3("2.4 String uji")
para("Potongan `\"Nasi goreng \"` memiliki 12 karakter, termasuk spasi di akhir. Potongan diulang "
     "8 kali sehingga panjangnya 96 karakter, lalu ditambah penggalan berikut agar panjangnya tepat "
     "satu karakter di sekitar batas:")
make_table(
    ["Kasus", "Tambahan", "Panjang total"],
    [
        ["Di bawah batas", "`war`", "96 + 3 = 99 karakter"],
        ["Tepat pada batas", "`waru`", "96 + 4 = 100 karakter"],
        ["Di atas batas", "`warun`", "96 + 5 = 101 karakter"],
    ],
    widths=[4.6, 5.6, 7.6],
)

# --- 3. Tabel kasus uji ----------------------------------------------------
h2("3. Tabel kasus uji")
para("Hasil yang diharapkan ditulis sebelum eksekusi. Setiap nilai dimasukkan lewat antarmuka "
     "aplikasi, bukan lewat pengujian otomatis atau permintaan langsung ke server, sehingga perilaku "
     "yang tercatat adalah perilaku yang dialami pengguna.")
make_table(
    ["No", "Masukan catatan", "Hasil yang diharapkan", "Hasil aktual", "Status"],
    [
        ["1",
         "8×`\"Nasi goreng \"` + `war`\n(99 karakter)",
         "Tersimpan utuh 99 karakter, muncul notifikasi “Pengeluaran berhasil dicatat.”, dan baris baru di riwayat memuat catatan lengkap.",
         "Isian menerima 99 karakter; notifikasi “Pengeluaran berhasil dicatat.” muncul; baris riwayat teratas memuat catatan sepanjang **99 karakter** (diakhiri `war`).",
         "Lulus"],
        ["2",
         "8×`\"Nasi goreng \"` + `waru`\n(100 karakter)",
         "Tersimpan utuh 100 karakter tanpa pesan galat, notifikasi sukses muncul, baris riwayat memuat catatan lengkap.",
         "Isian menerima 100 karakter; notifikasi sukses muncul tanpa galat; baris riwayat teratas memuat catatan sepanjang **100 karakter** (diakhiri `waru`).",
         "Lulus"],
        ["3",
         "8×`\"Nasi goreng \"` + `warun`\n(101 karakter)",
         "Antarmuka menolak kelebihan: isian berhenti pada 100 karakter, karakter ke-101 tidak masuk, data tersimpan 100 karakter, tanpa pesan galat.",
         "Setelah 101 karakter diketik, isian berhenti pada **100 karakter**; data tersimpan 100 karakter (diakhiri `waru`, huruf `n` tidak masuk); notifikasi sukses muncul tanpa galat.",
         "Lulus"],
        ["4",
         "*Tambahan* — 101 karakter dikirim tanpa melewati batas antarmuka (atribut `maxlength` dilepas)",
         "Lapisan server menolak: status 422, pesan galat pada isian catatan, dan tidak ada baris baru yang tersimpan.",
         "Permintaan ditolak dengan status 422; galat tampil di bawah isian catatan; jumlah transaksi tetap 33 (tidak bertambah), sehingga data tidak tersimpan.",
         "Lulus"],
    ],
    widths=[1.0, 3.4, 4.6, 6.2, 1.4],
)
for row in doc.tables[-1].rows[1:]:
    shade(row.cells[-1], HEAD_FILL)
    for p in row.cells[-1].paragraphs:
        for run in p.runs:
            run.font.color.rgb = GREEN
            run.bold = True

p = para("", after=10)
add_runs(p, "**Catatan pengamatan (bukan kegagalan kasus).** Pesan galat dari lapisan server tampil "
            "dalam bahasa Inggris, yaitu “The note field must not be greater than 100 characters.”, "
            "padahal antarmuka seluruhnya berbahasa Indonesia dan `APP_LOCALE` sudah disetel `id`. "
            "Penyebabnya, folder `lang/` belum ada sehingga Laravel memakai berkas terjemahan bawaan "
            "berbahasa Inggris. Isi pesan tidak memengaruhi hasil pengujian karena yang diuji adalah "
            "diterima atau ditolaknya data. Perbaikan yang disarankan: menambahkan "
            "`lang/id/validation.php` agar pesan konsisten berbahasa Indonesia.", size=9.3)

# --- 4. Bukti dan kesimpulan ----------------------------------------------
h2("4. Bukti dan kesimpulan")

h3("4.1 Kasus 1 — 99 karakter (di bawah batas)")
figure("bukti/uts-01-masukan.png",
       "Gambar 1. Formulir sebelum dikirim. Keterangan pada gambar mencatat panjang isian (99 karakter), "
       "nilai `maxlength`, dan teks catatan yang tersimpan di isian.")
figure("bukti/uts-01-hasil.png",
       "Gambar 2. Setelah pengiriman: notifikasi “Pengeluaran berhasil dicatat.” dan baris riwayat "
       "teratas dengan catatan 99 karakter.")

h3("4.2 Kasus 2 — 100 karakter (tepat pada batas)")
figure("bukti/uts-02-masukan.png",
       "Gambar 3. Isian menerima tepat 100 karakter; tidak ada peringatan yang muncul.")
figure("bukti/uts-02-hasil.png",
       "Gambar 4. Catatan 100 karakter tersimpan utuh dan tampil pada baris riwayat.")

h3("4.3 Kasus 3 — 101 karakter (di atas batas)")
figure("bukti/uts-03-masukan.png",
       "Gambar 5. Sebanyak 101 karakter diketik, tetapi isian berhenti pada 100 karakter karena "
       "atribut `maxlength=\"100\"`.")
figure("bukti/uts-03-hasil.png",
       "Gambar 6. Data yang tersimpan 100 karakter (huruf ke-101 tidak masuk) dan tidak ada pesan "
       "galat, sesuai perilaku lapisan antarmuka.")

h3("4.4 Bukti tambahan — lapisan server menolak 101 karakter")
figure("bukti/uts-04-server-101.png",
       "Gambar 7. Atribut `maxlength` dilepas lewat alat pengembang peramban, 101 karakter dikirim, "
       "lalu server menolak dan menampilkan pesan galat pada isian catatan. Jumlah transaksi tidak "
       "bertambah, jadi data tidak tersimpan.")

h3("4.5 Hubungan bukti dengan kasus uji")
make_table(
    ["Kasus", "Bukti", "Yang dibuktikan"],
    [
        ["1", "Gambar 1–2", "Catatan 99 karakter diterima dan tersimpan tanpa pemotongan."],
        ["2", "Gambar 3–4", "Batas 100 karakter masih diterima; tidak ada penolakan yang salah."],
        ["3", "Gambar 5–6", "Kelebihan satu karakter sudah tidak dapat masuk lewat antarmuka."],
        ["4", "Gambar 7", "Bila antarmuka dilewati, server tetap menolak sehingga batas tidak bisa dilanggar."],
    ],
    widths=[2.1, 4.4, 11.3],
)

h3("4.6 Kesimpulan")
para("Seluruh kasus uji berstatus **lulus**. Hasil aktual sama dengan hasil yang diharapkan pada "
     "ketiga nilai batas: 99 dan 100 karakter diterima serta tersimpan utuh, sedangkan 101 karakter "
     "tertahan di antarmuka pada 100 karakter. Aturan “catatan maksimal 100 karakter” karena itu "
     "terpenuhi, dan ditegakkan pada dua lapis yang saling menutup:")
for text in (
    "**Lapisan antarmuka** mencegah pengguna biasa memasukkan lebih dari 100 karakter, sehingga "
    "kelebihan tidak pernah terkirim.",
    "**Lapisan server** tetap menolak bila batas antarmuka dilewati (misalnya lewat alat pengembang "
    "atau permintaan buatan), sehingga data yang tersimpan selalu ≤ 100 karakter.",
):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(3)
    add_runs(p, text)
para("Karena kasus 3 “lulus” melalui penahanan di antarmuka, kasus 4 ditambahkan untuk memastikan "
     "bahwa kelulusan tersebut bukan kebetulan dan bukan satu-satunya pertahanan. Tidak ditemukan "
     "cacat pada aturan ini. Satu-satunya temuan adalah pesan galat server yang masih berbahasa "
     "Inggris (bagian 3), yang bersifat tampilan dan tidak memengaruhi penegakan aturan.")

# --- Lampiran --------------------------------------------------------------
h2("Lampiran — sesi chat LLM")
para("Sesi chat LLM yang dipakai selama pengembangan dan pengujian aplikasi tersimpan pada "
     "repositori dan sudah disamarkan: kata sandi FTP, kunci aplikasi (`APP_KEY`), serta token "
     "pemasangan diganti menjadi `***`.")
for label, link_text, url, note in (
    ("Arsip sesi pengembangan aplikasi (bagian 1): ", "SESI CHAT LLM/sesichat",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesichat",
     " (± 16.700 baris)"),
    ("Arsip sesi pengembangan aplikasi (bagian 2): ", "SESI CHAT LLM/sesi_chat01",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesi_chat01",
     " (± 11.100 baris)"),
):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    add_runs(p, label)
    add_hyperlink(p, url, link_text)
    add_runs(p, note)
para("Berkas transkrip berukuran besar sehingga dilampirkan sebagai tautan langsung, sesuai "
     "petunjuk tugas. Transkrip sesi pengujian UTS ini dilampirkan terpisah dalam berkas ekspor "
     "sesi chat.")

doc.save(OUT)
print("Tersimpan:", OUT)
