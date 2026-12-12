"""Samarkan kredensial pada transkrip sesi UAS, lalu simpan ke SESI CHAT LLM/sesichat_uas.

Jalankan dari akar proyek: python .tools/samarkan-uas.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "sesichat_uas")
OUT = os.path.join(ROOT, "SESI CHAT LLM", "sesichat_uas")

APP_KEY = "***"

# (pola regex, pengganti, keterangan)
RULES = [
    (rb"***", b"***", "sandi FTP/panel InfinityFree"),
    (rb"base64:" + APP_KEY.encode() + rb"=", b"base64:***", "APP_KEY Laravel"),
    (APP_KEY.encode(), b"***", "APP_KEY tanpa awalan"),
    (APP_KEY.encode()[:10], b"***", "potongan awal APP_KEY"),
    (APP_KEY.encode()[10:], b"***", "potongan akhir APP_KEY"),
    (rb"hmt-[0-9a-f]{8,}", b"hmt-***", "token pemasang"),
    (rb"init-[0-9a-f]{6,}", b"init-***", "token nama berkas pemasang"),
]

raw = open(SRC, "rb").read()
text = raw

print("== penggantian ==")
for pattern, replacement, label in RULES:
    text, count = re.subn(pattern, replacement, text)
    print(f"{label:34} {count}x")

open(OUT, "wb").write(text)
print("Tersimpan:", OUT)

# --- verifikasi pola kredensial yang diketahui ------------------------------
print("\n== verifikasi ==")
verify = [
    (rb"***", "sandi FTP"),
    (APP_KEY.encode()[:10], "potongan APP_KEY"),
    (rb"hmt-[0-9a-f]{8,}", "token pemasang"),
    (rb"init-[0-9a-f]{6,}", "token nama berkas"),
    (rb"(ghp_|gho_|sk-|xox[bp]-)[A-Za-z0-9_-]{10,}", "token layanan lain"),
]
dirty = 0
for pattern, label in verify:
    left = len(re.findall(pattern, text))
    dirty += left
    print(f"sisa {label:28} {left}")

# --- verifikasi nilai yang menempel pada kata kunci sensitif ---------------
print("\n== nilai yang masih menempel pada kata kunci sensitif ==")
looks = re.compile(
    rb"(?i)(password|passwd|pass|sandi|secret|token|api[_-]?key|app[_-]?key)\s*[:=]\s*"
    rb"['\"]?([A-Za-z0-9!@#$%^&*_+=./-]{6,})"
)
allowed = {b"***", b"null", b"true", b"false", b"password", b"base64", b"newpass", b"secret"}
found = {}
for match in looks.finditer(text):
    value = match.group(2)
    if value.lower() in allowed or value.startswith(b"$"):
        continue
    found[value] = found.get(value, 0) + 1

for value, count in sorted(found.items(), key=lambda kv: -kv[1])[:20]:
    print(f"  {value.decode('utf-8', 'replace')[:60]:60} {count}x")
print(f"  total nilai berbeda: {len(found)}")

print("\nBERSIH" if dirty == 0 else "\nMASIH ADA KREDENSIAL YANG DIKENAL")
