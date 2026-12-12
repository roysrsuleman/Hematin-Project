"""Gambar CFG bernomor untuk PeriodSummary::status() sebagai SVG dan PNG.

Penomoran mengikuti panduan Bab 2: N1 adalah simpul Masuk, simpul terakhir adalah
Keluar, dan setiap panah keluar dari simpul keputusan diberi label Ya/Tidak.

Jalankan dari akar proyek: python .tools/buat-cfg.py
PNG dihasilkan terpisah oleh .tools/cfg-png.mjs memakai Chrome.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_PATH = os.path.join(ROOT, "laporan", "cfg-status.svg")

W, H = 1120, 1090
FONT = "'Segoe UI', Arial, sans-serif"
LINE = "#5b6b63"

# y pusat tiap simpul keputusan, mengikuti urutan eksekusi pada kode
diamonds = [
    ("N2", "allowance \u2264 0", 140),
    ("N4", "remaining < 0", 265),
    ("N5", "elapsedDays = 0", 390),
    ("N7", "spent = 0", 515),
    ("N8", "pace > 1.2", 640),
    ("N10", "pace \u2265 1.0", 765),
]
DCX, DHW, DHH = 300, 108, 38

rects = [
    ("N3", "return 'boros'", 880, 140, 190, 46, "#fdecea", "#b42318"),
    ("N6", "return 'aman'", 140, 452, 178, 42, "#e8f5ee", "#0f6b46"),
    ("N9", "return 'waspada'", 880, 765, 190, 46, "#fdf3e7", "#b54708"),
    ("N11", "return 'aman'", 300, 875, 215, 46, "#e8f5ee", "#0f6b46"),
]

out = []
add = out.append


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
add("""<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="#5b6b63"/>
  </marker>
</defs>""")
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')


def line(points, arrow=False):
    d = " ".join(f"{x},{y}" for x, y in points)
    extra = ' marker-end="url(#arrow)"' if arrow else ""
    add(f'<polyline points="{d}" fill="none" stroke="{LINE}" stroke-width="1.6"{extra}/>')


def dot(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{LINE}"/>')


def label(x, y, text, size=12.5, anchor="middle", color="#46544d", bold=True):
    weight = ' font-weight="700"' if bold else ""
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{weight}>{text}</text>')


# --- sisi ------------------------------------------------------------------
# Masuk -> N2
line([(DCX, 66), (DCX, 102)], arrow=True)

# N2 Ya -> N3, N2 Tidak -> N4
line([(DCX + DHW, 140), (785, 140)], arrow=True)
label(742, 132, "Ya")
line([(DCX, 178), (DCX, 227)], arrow=True)
label(DCX + 12, 206, "Tidak", anchor="start")

# jalur boros: bus vertikal x=700 dari N2 ke N8
line([(700, 140), (700, 640)])
dot(700, 140)
line([(DCX + DHW, 265), (700, 265)])
dot(700, 265)
label(520, 257, "Ya")
line([(DCX + DHW, 640), (700, 640)])
label(520, 632, "Ya")

# N4 Tidak -> N5, N5 Tidak -> N7, N7 Tidak -> N8, N10 Tidak -> N11
line([(DCX, 303), (DCX, 352)], arrow=True)
label(DCX + 12, 331, "Tidak", anchor="start")
line([(DCX, 428), (DCX, 477)], arrow=True)
label(DCX + 12, 456, "Tidak", anchor="start")
line([(DCX, 553), (DCX, 602)], arrow=True)
label(DCX + 12, 581, "Tidak", anchor="start")
line([(DCX, 678), (DCX, 727)], arrow=True)
label(DCX + 12, 706, "Tidak", anchor="start")
line([(DCX, 803), (DCX, 852)], arrow=True)
label(DCX + 12, 831, "Tidak", anchor="start")

# N5 Ya -> N6 (return aman)
line([(DCX - DHW, 390), (140, 390), (140, 431)], arrow=True)
label(176, 382, "Ya")
# N7 Ya -> N6
line([(DCX - DHW, 515), (140, 515), (140, 473)], arrow=True)
label(176, 507, "Ya")
# N6 keluar -> rel bawah
line([(51, 452), (28, 452), (28, 985)])

# N10 Ya -> N9 (return waspada)
line([(DCX + DHW, 765), (785, 765)], arrow=True)
label(640, 757, "Ya")
line([(975, 765), (1040, 765)])
dot(1040, 765)

# N3 keluar -> rel kanan
line([(975, 140), (1040, 140), (1040, 985)])
# N11 keluar
line([(300, 898), (300, 985)])
dot(300, 985)
# rel bawah menuju Keluar
line([(28, 985), (1040, 985)])
line([(534, 985), (534, 1008)], arrow=True)

# --- simpul keputusan ------------------------------------------------------
for name, cond, y in diamonds:
    pts = f"{DCX},{y - DHH} {DCX + DHW},{y} {DCX},{y + DHH} {DCX - DHW},{y}"
    add(f'<polygon points="{pts}" fill="#eaf3ee" stroke="#0f6b46" stroke-width="1.8"/>')
    add(f'<text x="{DCX}" y="{y + 5}" font-size="14.5" text-anchor="middle" fill="#16211c">'
        f'<tspan font-weight="700">{name}</tspan>  {esc(cond)}</text>')

# --- simpul hasil ----------------------------------------------------------
for name, text, cx, cy, w, h, fill, stroke in rects:
    x, y = cx - w / 2, cy - h / 2
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>')
    add(f'<text x="{cx}" y="{cy + 5}" font-size="14" text-anchor="middle" fill="#16211c">'
        f'<tspan font-weight="700">{name}</tspan>  {esc(text)}</text>')

# --- masuk dan keluar ------------------------------------------------------
add(f'<rect x="{DCX - 60}" y="26" width="120" height="40" rx="20" fill="#f1f3f2" stroke="#6b7a72" stroke-width="1.8"/>')
add(f'<text x="{DCX}" y="52" font-size="13.5" text-anchor="middle" fill="#16211c"><tspan font-weight="700">N1</tspan>  masuk</text>')

add(f'<rect x="{534 - 62}" y="{1030 - 22}" width="124" height="44" rx="22" fill="#f1f3f2" stroke="#6b7a72" stroke-width="1.8"/>')
add('<text x="534" y="1035" font-size="13.5" text-anchor="middle" fill="#16211c"><tspan font-weight="700">N12</tspan>  keluar</text>')

# --- keterangan ------------------------------------------------------------
add('<text x="24" y="1075" font-size="12" fill="#6b7a72">Ya = kondisi benar, Tidak = kondisi salah. '
    'Empat kondisi memakai operator || sehingga cabang benar masing-masing menjadi simpul terpisah.</text>')

add("</svg>")

with open(SVG_PATH, "w", encoding="utf-8") as fh:
    fh.write("\n".join(out))

print("SVG:", SVG_PATH)
