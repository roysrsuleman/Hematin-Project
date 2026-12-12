"""Ganti pola kredensial pada semua berkas teks di direktori kerja saat ini.

Dipakai dua cara:
  1. membersihkan berkas di direktori proyek (dijalankan dari akar proyek),
  2. sebagai --tree-filter git filter-branch saat menulis ulang riwayat.

Skrip ini tidak memuat kredensial: pola dibaca dari berkas teks di sebelahnya,
satu baris per aturan, dipisah TAB: <pola><TAB><pengganti>.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
POLA = os.path.join(HERE, "_pola.txt")

rules = []
with open(POLA, "rb") as fh:
    for line in fh.read().splitlines():
        line = line.rstrip(b"\r")
        if not line or line.startswith(b"#"):
            continue
        pattern, replacement = line.split(b"\t", 1)
        rules.append((pattern, replacement))

SKIP_DIRS = {".git", "vendor", "node_modules", "storage", "build", ".tools/node_modules"}
TEKS = {
    ".md", ".txt", ".php", ".py", ".js", ".mjs", ".json", ".html", ".css", ".svg",
    ".yml", ".yaml", ".ps1", ".xml", ".lock", ".gitignore", ".env.example", ".editorconfig",
}

changed = []
for dirpath, dirnames, filenames in os.walk("."):
    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
    for name in filenames:
        path = os.path.join(dirpath, name)
        if os.path.abspath(path) == os.path.abspath(POLA):
            continue
        ext = os.path.splitext(name)[1].lower()
        # berkas tanpa ekstensi (mis. transkrip "sesichat") tetap diproses
        if ext and ext not in TEKS and name not in TEKS:
            continue
        try:
            data = open(path, "rb").read()
        except OSError:
            continue
        if b"\x00" in data[:4096]:
            continue
        new = data
        for pattern, replacement in rules:
            new = new.replace(pattern, replacement)
        if new != data:
            with open(path, "wb") as out:
                out.write(new)
            changed.append(path)

print(f"berkas diubah: {len(changed)}")
for path in changed[:10]:
    print("  ", path)
