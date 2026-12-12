"""Gambar CFG bernomor untuk PeriodSummary::status() sebagai SVG dan PNG.

Jalankan dari akar proyek: python .tools/buat-cfg.py
PNG dihasilkan terpisah oleh .tools/cfg-png.mjs memakai Chrome.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG_PATH = os.path.join(ROOT, "laporan", "cfg-status.svg")

W, H = 1120, 1045
FONT = "'Segoe UI', Arial, sans-serif"
LINE = "#5b6b63"

diamonds = [
    ("N1", "allowance \u2264 0", 100),
    ("N3", "remaining < 0", 225),
    ("N4", "elapsedDays = 0", 350),
    ("N6", "spent = 0", 475),
    ("N7", "pace > 1.2", 600),
    ("N8", "pace \u2265 1.0", 725),
]
DCX, DHW, DHH = 300, 108, 38

rects = [
    ("N2", "return 'boros'", 880, 100, 190, 46, "#fdecea", "#b42318"),
    ("N5", "return 'aman'", 140, 412, 178, 42, "#e8f5ee", "#0f6b46"),
    ("N9", "return 'waspada'", 880, 725, 190, 46, "#fdf3e7", "#b54708"),
    ("N10", "return 'aman'", 300, 835, 215, 46, "#e8f5ee", "#0f6b46"),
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

# --- sisi ------------------------------------------------------------------
def line(points, arrow=False, dash=None):
    d = " ".join(f"{x},{y}" for x, y in points)
    extra = ' marker-end="url(#arrow)"' if arrow else ""
    if dash:
        extra += f' stroke-dasharray="{dash}"'
    add(f'<polyline points="{d}" fill="none" stroke="{LINE}" stroke-width="1.6"{extra}/>')

def dot(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{LINE}"/>')

def label(x, y, text, size=12.5, anchor="middle", color="#46544d", bold=False):
    weight = ' font-weight="700"' if bold else ""
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{weight}>{text}</text>')

# N1 T -> N2
line([(DCX + DHW, 100), (785, 100)], arrow=True)
label(748, 92, "T", bold=True)
# bus vertikal jalur boros
line([(700, 100), (700, 600)])
dot(700, 100)
# N3 T (bergabung ke bus)
line([(DCX + DHW, 225), (700, 225)])
dot(700, 225)
label(520, 217, "T", bold=True)
# N7 T
line([(DCX + DHW, 600), (700, 600)])
label(520, 592, "T", bold=True)

# cabang F berurutan
for (_, _, y), (_, _, ny) in zip(diamonds[:-1], diamonds[1:]):
    line([(DCX, y + DHH), (DCX, ny - DHH)], arrow=True)
    label(DCX + 12, (y + DHH + ny - DHH) / 2 + 4, "F", anchor="start", bold=True)

# N8 F -> N10
line([(DCX, 725 + DHH), (DCX, 835 - 23)], arrow=True)
label(DCX + 12, 790, "F", anchor="start", bold=True)

# N4 T -> N5 (kiri)
line([(DCX - DHW, 350), (140, 350), (140, 391)], arrow=True)
label(176, 342, "T", bold=True)
# N6 T -> N5
line([(DCX - DHW, 475), (140, 475), (140, 434)], arrow=True)
label(176, 467, "T", bold=True)
# N5 keluar -> rel bawah
line([(52, 412), (28, 412), (28, 945)])

# N8 T -> N9
line([(DCX + DHW, 725), (785, 725)], arrow=True)
label(640, 717, "T", bold=True)
# N9 keluar -> rel kanan
line([(975, 725), (1040, 725)])
dot(1040, 725)
# N2 keluar -> rel kanan
line([(975, 100), (1040, 100), (1040, 945)])
# N10 keluar
line([(300, 881), (300, 945)])
dot(300, 945)
# rel bawah menuju Keluar
line([(28, 945), (1040, 945)])
line([(534, 945), (534, 968)], arrow=True)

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

# --- keluar ----------------------------------------------------------------
add(f'<rect x="{534 - 62}" y="{990 - 22}" width="124" height="44" rx="22" fill="#f1f3f2" stroke="#6b7a72" stroke-width="1.8"/>')
add('<text x="534" y="995" font-size="13.5" text-anchor="middle" fill="#16211c"><tspan font-weight="700">N11</tspan>  keluar</text>')

# --- keterangan ------------------------------------------------------------
add(f'<text x="24" y="1032" font-size="12" fill="#6b7a72">T = kondisi benar, F = kondisi salah. '
    f'Simpul keputusan N1, N3, N4, N6 memakai operator || sehingga cabang benar masing-masing menjadi simpul terpisah.</text>')

add("</svg>")

with open(SVG_PATH, "w", encoding="utf-8") as fh:
    fh.write("\n".join(out))

print("SVG:", SVG_PATH)
