"""Bangun laporan/Laporan-UAS-HEMATIN-final.docx dari isi laporan UTS (setara PDF final).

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
OUT = os.path.join(ROOT, "laporan", "Laporan-UAS-HEMATIN-final.docx")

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

doc.core_properties.title = "Laporan UAS — Pengujian White-Box HEMATIN"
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


# --- Isi laporan UAS (digabung ke .tools/buat-docx.py oleh .tools/buat-docx-uas.py) ---


def pre_block(lines, size=8.2):
    from docx.enum.text import WD_LINE_SPACING

    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), NOTE_FILL)
    pPr.append(shd)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.keep_together = True
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    for i, line in enumerate(lines):
        run = p.add_run(line)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(size)
        if i < len(lines) - 1:
            run.add_break()
    return p


def numbered(items, start=1):
    """Daftar bernomor manual supaya penomoran tidak melanjutkan daftar sebelumnya."""
    for i, text in enumerate(items, start):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(3)
        add_runs(p, f"{i}.  " + text)


def bullets(items):
    for text in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(3)
        add_runs(p, "\u2022  " + text)


# --- Judul -----------------------------------------------------------------
k = para("LAPORAN UJIAN AKHIR SEMESTER — PENGUJIAN PERANGKAT LUNAK",
         size=8.5, color=GREEN, bold=True, after=4)
for run in k.runs:
    rPr = run._element.get_or_add_rPr()
    spacing = OxmlElement("w:spacing")
    spacing.set(qn("w:val"), "24")
    rPr.append(spacing)

h1 = doc.add_heading(level=1)
add_runs(h1, "Pengujian White-Box Fungsi Penentu Status pada Aplikasi HEMATIN")
para("Metode *basis path testing* pada fungsi `App\\Support\\PeriodSummary::status()`",
     size=11, color=MUTED, after=14)

# --- 1. Identitas, aplikasi, fungsi ----------------------------------------
h2("1. Identitas, aplikasi, dan fungsi")
identitas = [
    ("Nama", "Roys R. Suleman"),
    ("NIM", "531424006"),
    ("Kelas", "A — Sistem Informasi"),
    ("Nama aplikasi", "HEMATIN — pencatat pengeluaran anak kos dan perkiraan kapan uang habis"),
    ("Repositori GitHub", ("https://github.com/roysrsuleman/Hematin-Project.git",
                           "https://github.com/roysrsuleman/Hematin-Project.git")),
    ("Aplikasi berjalan", ("https://hematin.gt.tc", "https://hematin.gt.tc")),
    ("Tanggal pengujian", "12 Desember 2026"),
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

para("HEMATIN mencatat pengeluaran harian mahasiswa dan menampilkan dua kartu ringkasan, "
     "**Minggu ini** dan **Bulan ini**. Tiap kartu memuat sisa uang, progress pemakaian jatah, "
     "rata-rata harian, perkiraan total, jatah aman per hari, perkiraan tanggal uang habis, serta "
     "satu badge status: **Aman**, **Waspada**, atau **Boros**. Badge itulah yang dipakai pengguna "
     "untuk memutuskan apakah pengeluaran berikutnya perlu ditahan, sehingga kesalahan penilaian "
     "status langsung mengubah keputusan harian.")
para("Lingkungan eksekusi: Windows 11 · PHP 8.5.10 · Laravel 12.76.0 · PHPUnit (melalui "
     "`php artisan test`) · basis data SQLite · Google Chrome 160 · lebar jendela 1440 × 1200 piksel.",
     size=8.8, color=MUTED, after=12)

h3("1.1 Fungsi yang diuji")
make_table(
    ["Hal", "Keterangan"],
    [
        ["Nama fungsi", "`PeriodSummary::status(): string`"],
        ["Letak kode", "`app/Support/PeriodSummary.php`, baris 121–140 (20 baris)"],
        ["Dipanggil dari", "`resources/views/partials/summary-card.blade.php` (badge, warna kartu, "
                           "pesan status) melalui `statusLabel()` dan `statusMessage()`"],
        ["Masukan", "Properti objek: `allowance` (jatah periode), `spent` (pengeluaran periode), "
                    "`start`, `end`, `today`; nilai turunan `remaining()`, `elapsedDays()`, "
                    "`totalDays()`, dan `pace()` dihitung di kelas yang sama"],
        ["Keluaran", "Satu dari tiga string: `'aman'`, `'waspada'`, `'boros'`"],
        ["Alasan pemilihan", "Menentukan keputusan yang terlihat pengguna, memiliki enam simpul "
                             "keputusan biner (empat di antaranya memakai `||` sehingga bercabang "
                             "dua kali), dan dipakai kedua kartu ringkasan"],
    ],
    widths=[4.4, 13.4],
    size=8.8,
)

pre_block([
    "public function status(): string",
    "{",
    "    if ($this->allowance <= 0 || $this->remaining() < 0) {",
    "        return 'boros';",
    "    }",
    "",
    "    if ($this->elapsedDays() === 0 || $this->spent === 0) {",
    "        return 'aman';",
    "    }",
    "",
    "    if ($this->pace() > 1.2) {",
    "        return 'boros';",
    "    }",
    "",
    "    if ($this->pace() >= 1.0) {",
    "        return 'waspada';",
    "    }",
    "",
    "    return 'aman';",
    "}",
])

h3("1.2 Perilaku yang diharapkan")
para("Aturan status tercatat pada `README.md` baris 43–48 dan menjadi dasar penentuan hasil yang "
     "diharapkan. Laju ideal adalah jatah yang seharusnya sudah terpakai sampai hari ini bila "
     "pengeluaran dibagi rata sepanjang periode.")
note_box([
    "**laju ideal** = jatah × hari berjalan ÷ jumlah hari periode",
    "**laju (pace)** = pengeluaran periode ÷ laju ideal (bernilai 0 bila laju ideal ≤ 0)",
])
make_table(
    ["Status", "Aturan", "Arti bagi pengguna"],
    [
        ["Aman", "Laju ≤ 100% laju ideal, atau belum ada hari berjalan, atau belum ada pengeluaran.",
         "Pengeluaran masih sesuai jalur."],
        ["Waspada", "Laju 100%–120% laju ideal.",
         "Sedikit di atas batas aman; kurangi jajan beberapa hari ke depan."],
        ["Boros", "Jatah ≤ 0, atau sisa uang minus, atau laju > 120% laju ideal.",
         "Jatah sudah terlewati, atau dengan pola ini uang habis sebelum periode selesai."],
    ],
    widths=[2.6, 8.6, 6.6],
)

# --- 2. CFG ----------------------------------------------------------------
h2("2. Graf alur kontrol dan kompleksitas")
h3("2.1 Graf alur kontrol (CFG) bernomor")
para("Graf disusun langsung dari kode pada bagian 1.1, mengikuti cara pada panduan: setiap simpul "
     "diberi nomor, penomoran dimulai dari simpul **Masuk** (N1) dan diakhiri simpul **Keluar** (N12), "
     "serta setiap panah keluar dari simpul keputusan diberi label **Ya** atau **Tidak**. Kondisi yang "
     "dihubungkan operator `||` dipecah menjadi dua simpul keputusan agar cabang benar masing-masing "
     "dapat dirujuk. Simpul yang memuat `return` digambar terpisah (N3, N6, N9, N11) karena eksekusi "
     "berhenti di situ.")
figure("laporan/cfg-status.png",
       "Gambar 1. CFG `PeriodSummary::status()`. N1 = Masuk, N2/N4/N5/N7/N8/N10 = simpul keputusan, "
       "N3/N6/N9/N11 = simpul hasil (`return`), N12 = Keluar. Ya = kondisi benar, Tidak = kondisi salah.",
       width_cm=15.0)

h3("2.2 Daftar simpul")
make_table(
    ["Simpul", "Isi", "Baris", "Keterangan"],
    [
        ["N1", "masuk fungsi", "121", "Simpul Masuk"],
        ["N2", "`allowance <= 0`", "123", "Keputusan 1 (bagian kiri `||`)"],
        ["N3", "`return 'boros'`", "124, 132", "Hasil boros dari N2, N4, atau N8"],
        ["N4", "`remaining() < 0`", "123", "Keputusan 2 (bagian kanan `||`)"],
        ["N5", "`elapsedDays() === 0`", "127", "Keputusan 3"],
        ["N6", "`return 'aman'`", "128", "Hasil aman dari N5 atau N7"],
        ["N7", "`spent === 0`", "127", "Keputusan 4 (bagian kanan `||`)"],
        ["N8", "`pace() > 1.2`", "131", "Keputusan 5"],
        ["N9", "`return 'waspada'`", "136", "Hasil waspada dari N10"],
        ["N10", "`pace() >= 1.0`", "135", "Keputusan 6"],
        ["N11", "`return 'aman'`", "139", "Jalur lolos semua pemeriksaan"],
        ["N12", "keluar fungsi", "140", "Simpul Keluar, tujuan semua `return`"],
    ],
    widths=[1.6, 5.4, 2.4, 8.4],
    size=8.6,
)

h3("2.3 Kompleksitas siklomatik")
pre_block([
    "N = 12 simpul   (1 masuk + 6 keputusan + 4 hasil + 1 keluar)",
    "E = 17 sisi     (12 sisi keluar dari 6 keputusan + 4 sisi menuju N12 + 1 sisi masuk)",
    "",
    "V(G) = E - N + 2 = 17 - 12 + 2 = 7",
    "Periksa silang: V(G) = P + 1 = 6 + 1 = 7",
])
para("Jadi ada **tujuh jalur independen** yang harus diuji. Tabel sisi berikut dipakai sekaligus "
     "sebagai kendali cakupan: sebuah jalur dianggap menambah cakupan hanya bila melewati sisi yang "
     "belum pernah dilalui jalur sebelumnya.")
make_table(
    ["Sisi", "Dari → ke", "Label", "Pemicu di kode", "Dilalui jalur"],
    [
        ["E1", "N1 → N2", "—", "memasuki fungsi", "P1–P7"],
        ["E2", "N2 → N3", "Ya", "jatah ≤ 0", "P1"],
        ["E3", "N2 → N4", "Tidak", "jatah > 0", "P2–P7"],
        ["E4", "N4 → N3", "Ya", "sisa minus", "P2"],
        ["E5", "N4 → N5", "Tidak", "sisa ≥ 0", "P3–P7"],
        ["E6", "N5 → N6", "Ya", "belum ada hari berjalan", "P3"],
        ["E7", "N5 → N7", "Tidak", "hari berjalan > 0", "P4–P7"],
        ["E8", "N7 → N6", "Ya", "belum ada pengeluaran", "P4"],
        ["E9", "N7 → N8", "Tidak", "ada pengeluaran", "P5–P7"],
        ["E10", "N8 → N3", "Ya", "laju > 120%", "P5"],
        ["E11", "N8 → N10", "Tidak", "laju ≤ 120%", "P6–P7"],
        ["E12", "N10 → N9", "Ya", "laju ≥ 100%", "P6"],
        ["E13", "N10 → N11", "Tidak", "laju < 100%", "P7"],
        ["E14", "N3 → N12", "—", "kembali dari hasil boros", "P1, P2, P5"],
        ["E15", "N6 → N12", "—", "kembali dari hasil aman", "P3, P4"],
        ["E16", "N9 → N12", "—", "kembali dari hasil waspada", "P6"],
        ["E17", "N11 → N12", "—", "kembali dari hasil aman akhir", "P7"],
    ],
    widths=[1.4, 3.2, 1.6, 7.2, 4.4],
    size=8.6,
)

h3("2.4 Tujuh jalur independen")
para("Setiap jalur menambahkan minimal satu sisi yang belum tercakup jalur sebelumnya, sesuai urutan "
     "pemilihan pada *basis path testing*.")
make_table(
    ["Jalur", "Urutan simpul", "Sisi baru", "Kondisi yang dijalankan"],
    [
        ["P1", "N1 → N2 → N3 → N12", "E1, E2, E14", "Jatah nol."],
        ["P2", "N1 → N2 → N4 → N3 → N12", "E4", "Jatah positif, sisa uang minus."],
        ["P3", "N1 → N2 → N4 → N5 → N6 → N12", "E6", "Periode belum dimulai, belum ada hari berjalan."],
        ["P4", "N1 → N2 → N4 → N5 → N7 → N6 → N12", "E8", "Periode berjalan, belum ada pengeluaran."],
        ["P5", "N1 → N2 → N4 → N5 → N7 → N8 → N3 → N12", "E10", "Laju > 120% tetapi sisa masih positif."],
        ["P6", "N1 → N2 → N4 → N5 → N7 → N8 → N10 → N9 → N12", "E12, E16", "Laju 100%–120%."],
        ["P7", "N1 → N2 → N4 → N5 → N7 → N8 → N10 → N11 → N12", "E13, E17", "Laju < 100%."],
    ],
    widths=[1.2, 6.6, 2.8, 7.2],
    size=8.6,
)
note_box([
    "**Mengapa P2 dan P5 harus dibedakan.** Keduanya menghasilkan `'boros'`, tetapi P2 sudah keluar "
    "di N4 sehingga laju tidak pernah diperiksa, sedangkan P5 baru menghasilkan boros di N8. "
    "Pemilihan datanya pun berbeda: P2 memakai pengeluaran yang melebihi jatah (sisa minus), P5 "
    "memakai pengeluaran yang masih di bawah jatah tetapi lajunya terlalu cepat. Hal yang sama "
    "berlaku untuk P4 dan P7: keduanya `'aman'`, tetapi P4 berhenti di N7 (belum ada pengeluaran) "
    "sedangkan P7 lolos sampai N11.",
])

# --- 3. Jalur dan hasil uji ------------------------------------------------
h2("3. Jalur dan hasil uji")
h3("3.1 Cara eksekusi")
para("Ketujuh jalur dijalankan lewat pengujian unit pada salinan proyek, dengan berkas "
     "`tests/Unit/PeriodSummaryStatusTest.php`. Objek `PeriodSummary` dibangun langsung dengan "
     "tanggal tetap agar hasil dapat diulang kapan pun. Lingkup pengujian hanya fungsi `status()`; "
     "fungsi bantu yang dipanggilnya dihitung sebagai bagian dari jalur, bukan diuji terpisah.")
pre_block([
    "periode      : 7 - 13 Desember 2026 (Senin-Minggu)",
    "hari ini     : 10 Desember 2026",
    "totalDays    : 7",
    "elapsedDays  : 4",
    "laju ideal   : jatah x 4 / 7        (jatah Rp350.000 -> Rp200.000)",
    "",
    "perintah     : php artisan test --filter=PeriodSummaryStatusTest",
    "hasil        : 14 passed (56 assertions), 0 gagal",
    "log lengkap  : bukti/uas-log-uji-jalur.txt",
    "penyebut     : 17 sisi CFG (tabel 2.3) dan 12 simpul (tabel 2.2)",
])
para("Mesin PHP pada lingkungan ini tidak memasang pengukur cakupan (*xdebug*/*pcov*), sehingga "
     "cakupan dihitung manual dengan rumus *sisi dilalui ÷ total sisi × 100%*, dan cabang yang "
     "dilewati dibuktikan dengan tiga cara yang saling menguatkan:")
numbered([
    "setiap uji memeriksa nilai tiap predikat (`allowance`, `remaining()`, `elapsedDays()`, "
    "`spent`, `pace()`) sehingga kombinasi Ya/Tidak pada N2–N10 dapat dibaca langsung;",
    "dua jalur `'boros'` menghasilkan pesan berbeda (`statusMessage()` memeriksa "
    "`remaining() < 0`), yang menandai apakah eksekusi berhenti di N4 atau di N8;",
    "badge pada antarmuka diperiksa lewat tangkapan layar (bagian 3.4).",
])

h3("3.2 Hasil uji tujuh jalur")
para("Hasil yang diharapkan sudah ditetapkan dari aturan pada bagian 1.2 sebelum eksekusi.")
make_table(
    ["No", "Jalur", "Masukan", "Hasil yang diharapkan", "Hasil aktual", "Status"],
    [
        ["1", "P1", "jatah Rp0, pengeluaran Rp0", "`boros`; sisa Rp0",
         "`boros`; sisa Rp0; laju 0,0 (tidak dihitung karena jatah tidak valid)", "Lulus"],
        ["2", "P2", "jatah Rp300.000, pengeluaran Rp320.000", "`boros` lewat “sisa minus”",
         "`boros`; sisa −Rp20.000; pesan “Jatah periode ini sudah terlewati…” (cabang N4, bukan N8)",
         "Lulus"],
        ["3", "P3", "jatah Rp300.000, pengeluaran Rp0, hari ini 6 Des (sebelum periode)",
         "`aman` karena belum ada hari berjalan",
         "`aman`; `elapsedDays()` = 0; sisa Rp300.000", "Lulus"],
        ["4", "P4", "jatah Rp300.000, pengeluaran Rp0, hari ini 10 Des",
         "`aman` karena belum ada pengeluaran",
         "`aman`; `elapsedDays()` = 4; `spent` = 0; laju 0,0", "Lulus"],
        ["5", "P5", "jatah Rp300.000, pengeluaran Rp210.000 (laju 122,5%, sisa Rp90.000)",
         "`boros` lewat laju > 120%; sisa positif",
         "`boros`; sisa Rp90.000; pesan “Dengan pola ini, uang habis sebelum periode selesai.”",
         "Lulus"],
        ["6", "P6", "jatah Rp300.000, pengeluaran Rp200.000 (laju 116,7%)", "`waspada`",
         "`waspada`; sisa Rp100.000", "Lulus"],
        ["7", "P7", "jatah Rp300.000, pengeluaran Rp150.000 (laju 87,5%)", "`aman`",
         "`aman`; sisa Rp150.000; pesan “Pengeluaran masih sesuai jalur…”", "Lulus"],
    ],
    widths=[0.9, 1.1, 4.6, 4.2, 5.8, 1.2],
    size=8.2,
)

h3("3.3 Hasil uji tambahan pada nilai tepat di batas")
para("Tujuh kasus tambahan memastikan ambang N8 (`>`) dan N10 (`>=`) tidak tertukar. Tanggal sama "
     "(hari ke-4 dari 7), jatah Rp350.000 sehingga laju ideal Rp200.000.")
make_table(
    ["No", "Masukan", "Hasil yang diharapkan", "Hasil aktual", "Status"],
    [
        ["B1", "Rp200.000 (laju tepat 100%)", "`waspada`", "`waspada`", "Lulus"],
        ["B2", "Rp199.999 (laju 99,9995%)", "`aman`", "`aman`", "Lulus"],
        ["B3", "Rp240.000 (laju tepat 120%)", "`waspada`", "`waspada` (N8 memakai `>`)", "Lulus"],
        ["B4", "Rp240.001 (laju 120,0005%)", "`boros`", "`boros` lewat N8", "Lulus"],
        ["B5", "Rp350.000 = jatah (sisa Rp0)", "`boros` lewat laju, bukan “sisa minus”",
         "`boros`; sisa Rp0; pesan laju", "Lulus"],
        ["B6", "hari terakhir (13 Des), Rp350.000 = jatah",
         "`waspada` (boros hanya bila minus atau laju > 120%)", "`waspada`; sisa Rp0 (pengamatan 2)",
         "Lulus"],
        ["B7", "hari ke-2 (8 Des), Rp350.000 = jatah", "`boros` lewat laju", "`boros`; pesan laju",
         "Lulus"],
    ],
    widths=[1.1, 5.4, 5.0, 4.9, 1.4],
    size=8.4,
)

h3("3.4 Bukti eksekusi pada antarmuka")
para("Untuk jalur yang dapat dicapai pengguna, bukti diambil dari kartu ringkasan pada server lokal "
     "dengan data yang disiapkan khusus. Data disiapkan lewat basis data langsung, lalu halaman "
     "dimuat ulang tanpa mengubah kode aplikasi. Tanggal pengujian 12 Desember 2026, sehingga kartu "
     "mingguan berjalan pada hari ke-6 dari 7 dan kartu bulanan pada hari ke-12 dari 31.")
figure("bukti/uas-p2-boros-sisa-minus.png",
       "Gambar 2. Jalur P2 — jatah Rp350.000, pengeluaran minggu ini Rp370.000. Badge **Boros**, "
       "sisa −Rp20.000, dan pesan “Jatah periode ini sudah terlewati…” yang hanya keluar dari cabang N3.",
       width_cm=9.2)
figure("bukti/uas-p4-aman-belum-ada-pengeluaran.png",
       "Gambar 3. Jalur P4 — belum ada pengeluaran pada minggu berjalan. Badge **Aman**, terpakai "
       "Rp0, laju 0%. Pembanding untuk P7 yang juga berstatus Aman.", width_cm=9.2)
figure("bukti/uas-p5-boros-laju-bulanan.png",
       "Gambar 4. Jalur P5 — kartu bulanan: jatah Rp1.200.000, terpakai Rp603.900, sisa masih "
       "**positif** Rp596.100, tetapi laju 130% sehingga badge **Boros** dan pesan memakai kalimat "
       "laju, bukan kalimat “sudah terlewati”. Inilah bukti P5 berbeda dari P2.", width_cm=9.2)
figure("bukti/uas-p6-waspada.png",
       "Gambar 5. Jalur P6 — jatah Rp350.000, terpakai Rp330.000, laju 110%. Badge **Waspada** dan "
       "sisa Rp20.000 sesuai rentang 100%–120%.", width_cm=9.2)
figure("bukti/uas-p7-aman.png",
       "Gambar 6. Jalur P7 — jatah Rp350.000, terpakai Rp240.000, laju 80%. Badge **Aman** dengan "
       "sisa Rp110.000.", width_cm=9.2)

make_table(
    ["Jalur", "Bukti", "Yang dibuktikan"],
    [
        ["P2", "Gambar 2", "Sisa minus menghasilkan Boros dengan pesan “jatah sudah terlewati”, "
                            "walaupun laju juga melebihi 120%."],
        ["P4", "Gambar 3", "Tanpa pengeluaran, kartu tetap Aman dan tidak dianggap Boros."],
        ["P5", "Gambar 4", "Sisa masih positif tetapi laju di atas 120% sudah cukup untuk status "
                            "Boros, dengan pesan berbeda dari P2."],
        ["P6", "Gambar 5", "Laju 110% berada di rentang Waspada."],
        ["P7", "Gambar 6", "Laju 80% tetap Aman meski ada pengeluaran."],
    ],
    widths=[1.6, 1.8, 14.4],
    size=8.6,
)

h3("3.5 Jalur yang tidak dapat dijalankan lewat antarmuka")
para("Panduan membedakan tiga sebab jalur tidak tercapai: data ujinya belum ada, jalur mustahil pada "
     "konfigurasi tertentu, dan aturan wajib yang terhalang. Pada fungsi ini hanya sebab kedua yang "
     "terjadi, yaitu konfigurasi antarmuka HEMATIN tidak dapat menghasilkan masukan untuk dua jalur:")
make_table(
    ["Jalur", "Alasan berdasarkan kode", "Sebab menurut panduan", "Cara pembuktian"],
    [
        ["P1", "Jatah tidak mungkin ≤ 0 dari antarmuka. Formulir pengaturan jatah dan validasi "
               "server (`SettingController`, baris 17–18) menetapkan `min:10000`, dan kartu selalu "
               "dibangun dari `Setting::current()`.", "Jalur mustahil pada konfigurasi antarmuka",
         "Uji unit dengan objek langsung (baris 1 tabel 3.2)"],
        ["P3", "`elapsedDays()` bernilai 0 hanya bila hari ini sebelum tanggal mulai. "
               "`SpendingAnalyzer::summaries()` selalu memakai `today` sebagai acuan dan membangun "
               "periode yang memuat hari ini.", "Jalur mustahil pada konfigurasi antarmuka",
         "Uji unit dengan tanggal tetap (baris 3 tabel 3.2)"],
    ],
    widths=[1.1, 7.5, 4.4, 4.8],
    size=8.4,
)
note_box([
    "**Batas pengujian pada tanggal ini.** Jalur P5 tidak mungkin muncul pada kartu *mingguan* saat "
    "pengujian, karena hari ke-6 dari 7 berarti sisa yang masih positif membatasi laju maksimum pada "
    "7 ÷ 6 = 116,7%, di bawah ambang 120%. Karena itu P5 dibuktikan pada kartu *bulanan* (hari ke-12 "
    "dari 31), yang laju maksimumnya masih 258%. Tidak ada jalur yang terhalang oleh aturan wajib, "
    "dan seluruh data uji pada tabel 3.2 serta 3.3 tersedia. Konfigurasi untuk mengulang hasil "
    "(tanggal, jatah, pengeluaran) tercantum pada bagian 3.1 dan 3.4.",
])

h3("3.6 Cakupan")
para("Cakupan dihitung dari jalur yang benar-benar dieksekusi pada tabel 3.2: *sisi dilalui ÷ total "
     "sisi × 100%* = 17 ÷ 17 × 100% = **100%**.")
make_table(
    ["Ukuran", "Hasil", "Dasar"],
    [
        ["Cakupan simpul", "12 dari 12 (100%)", "Ketujuh jalur melewati setiap simpul N1–N12 minimal sekali."],
        ["Cakupan sisi", "17 dari 17 (100%)", "Setiap sisi E1–E17 pada tabel 2.3 dilalui minimal satu "
                                             "jalur yang dieksekusi."],
        ["Cakupan jalur basis", "7 dari 7 (100%)", "Sama dengan V(G) hasil perhitungan bagian 2.3."],
        ["Jalur lengkap berbeda", "7 jalur", "P1–P7 pada tabel 3.2, ditambah 7 kasus batas pada tabel 3.3."],
        ["Kasus nilai batas", "7 kasus, semua lulus", "Tabel 3.3, termasuk laju tepat 100% dan tepat 120%."],
    ],
    widths=[3.8, 4.2, 9.8],
    size=8.6,
)

# --- 4. Kesimpulan ---------------------------------------------------------
h2("4. Kesimpulan dan tindak lanjut")
h3("4.1 Perilaku fungsi yang berhasil diperiksa")
para("Dari 14 uji (7 jalur basis + 7 kasus batas, 56 asersi) seluruhnya lulus dan sesuai aturan pada "
     "bagian 1.2. Perilaku yang terverifikasi:")
numbered([
    "Jatah tidak valid (< Rp1) atau sisa uang minus selalu menghasilkan **Boros** lebih dulu, sebelum "
    "laju diperiksa (P1, P2).",
    "Periode yang belum berjalan atau periode tanpa pengeluaran selalu **Aman**, tanpa pembagian nol "
    "(P3, P4).",
    "Ambang laju bekerja tepat pada batasnya: 100% dan 120% masih **Waspada**; satu rupiah di atas "
    "120% menjadi **Boros**; satu rupiah di bawah 100% tetap **Aman** (B1–B4).",
    "Status Boros punya dua sebab yang dapat dibedakan dari pesannya: sisa minus dan laju terlalu "
    "cepat (P2 vs P5), sehingga pengguna menerima saran yang berbeda.",
    "Nilai batas sisa uang tepat Rp0 tidak dianggap minus; status ditentukan oleh laju (B5, B6).",
])

h3("4.2 Cacat dan pengamatan")
para("**Tidak ditemukan cacat** pada fungsi `status()`: setiap jalur yang dijalankan menghasilkan "
     "nilai yang sama dengan aturan tertulis. Karena itu tidak ada perbaikan kode yang dilakukan, dan "
     "berkas aplikasi tidak berubah — satu-satunya berkas baru adalah berkas uji "
     "`tests/Unit/PeriodSummaryStatusTest.php`. Empat hal berikut dicatat sebagai pengamatan, bukan "
     "kegagalan, beserta alasannya:")
make_table(
    ["No", "Pengamatan", "Sebab", "Penilaian"],
    [
        ["1", "Pada laju tepat 100%, README dapat dibaca sebagai Aman (“≤ 100%”) sekaligus Waspada "
              "(“100%–120%”).",
         "Rentang pada dua baris README bertumpuk di satu titik; kode memilih **Waspada** karena "
         "memakai `>= 1.0`.",
         "Bukan cacat kode. Perbaikan yang disarankan bersifat dokumentasi: tulis “Aman: laju < 100%” "
         "agar tidak ada titik yang masuk dua kelompok."],
        ["2", "Sisa tepat Rp0 pada hari terakhir berstatus **Waspada** dengan pesan “Sedikit di atas "
              "batas aman”, padahal uang sudah habis (B6).",
         "Cabang Boros mensyaratkan sisa *minus* (`remaining() < 0`) dan laju 100% tidak melewati "
         "ambang 120%, sehingga eksekusi jatuh ke Waspada.",
         "Sesuai aturan tertulis, jadi bukan pelanggaran. Tetapi kalimat saran menjadi kurang tepat. "
         "Usulan lanjutan (belum dikerjakan karena mengubah aturan status): tambahkan keadaan "
         "“habis” bila sisa 0 dan hari tersisa ≤ 1."],
        ["3", "`daysLeft()` bernilai 1 ketika hari ini sudah melewati akhir periode, padahal "
              "seharusnya 0.",
         "Rumus `totalDays − elapsedDays + 1` dengan `elapsedDays` yang dibatasi pada `totalDays`.",
         "Tidak terjangkau dari antarmuka karena kartu selalu memakai periode berjalan, dan tidak "
         "memengaruhi `status()`. Dicatat sebagai keterbatasan fungsi bantu."],
        ["4", "`daysLeft()` bernilai 8 pada periode 7 hari yang belum dimulai.",
         "Rumus yang sama menambahkan satu hari ketika `elapsedDays` = 0.",
         "Sama seperti pengamatan 3: hanya dapat dicapai lewat objek buatan, tidak memengaruhi badge "
         "status."],
    ],
    widths=[0.9, 5.2, 5.4, 6.3],
    size=8.4,
)

h3("4.3 Tindak lanjut")
bullets([
    "Memperjelas kalimat README pada batas 100% agar tidak bertumpuk (pengamatan 1).",
    "Mempertimbangkan keadaan “jatah habis” untuk sisa tepat Rp0 pada hari terakhir (pengamatan 2) "
    "pada versi berikutnya, bersama penyesuaian uji jalurnya.",
    "Memasang *xdebug* atau *pcov* pada lingkungan pengujian agar cakupan sisi dapat dilaporkan "
    "langsung oleh alat, bukan dihitung dari daftar jalur.",
    "Menambahkan uji serupa untuk `runOutDate()` dan `runOutCaption()` yang memakai `daysLeft()`, "
    "karena pengamatan 3 dan 4 menyentuh fungsi tersebut.",
])

# --- Lampiran --------------------------------------------------------------
h2("Lampiran — sesi chat LLM")
para("Pengembangan dan pengujian aplikasi dibantu LLM. Transkrip sesi disimpan pada repositori dan "
     "sudah disamarkan: kata sandi FTP, kunci aplikasi (`APP_KEY`), serta token pemasangan diganti "
     "menjadi `***`.")
for label, link_text, url in (
    ("Arsip sesi pengembangan aplikasi (bagian 1): ", "SESI CHAT LLM/sesichat",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesichat"),
    ("Arsip sesi pengembangan aplikasi (bagian 2): ", "SESI CHAT LLM/sesi_chat01",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesi_chat01"),
    ("Arsip sesi pengujian UTS: ", "SESI CHAT LLM/sesichat_uts",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesichat_uts"),
    ("Arsip sesi pengujian UAS (pengujian white-box dan penyusunan laporan ini): ",
     "SESI CHAT LLM/sesichat_uas",
     "https://github.com/roysrsuleman/Hematin-Project/blob/main/SESI%20CHAT%20LLM/sesichat_uas"),
):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    add_runs(p, label)
    add_hyperlink(p, url, link_text)
para("Berkas transkrip berukuran besar sehingga dilampirkan sebagai tautan langsung sesuai petunjuk "
     "tugas. Salinan tersamarkan dari sesi UAS disimpan pada repositori yang sama dengan nama "
     "`SESI CHAT LLM/sesichat_uas`.")

doc.save(OUT)
print("Tersimpan:", OUT)
