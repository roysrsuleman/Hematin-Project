"""Samarkan kredensial pada transkrip sesi chat sebelum diunggah ke repositori.

Skrip ini tidak menyimpan kredensial apa pun: semua pola dikenali dari bentuknya,
sehingga berkas ini aman ikut di-commit.

Jalankan dari akar proyek:
    python .tools/samarkan-uas.py <berkas-masukan> [berkas-keluaran]

Contoh:
    python .tools/samarkan-uas.py sesichat_uas "SESI CHAT LLM/sesichat_uas"

Setelah dijalankan, periksa manual bagian "nilai yang masih menempel pada kata
kunci sensitif" sebelum berkas diunggah.
"""
import os
import re
import sys

# (pola, pengganti, keterangan). Semua pengganti memakai *** agar bentuk perintah
# tetap terbaca di transkrip.
RULES = [
    # curl -u "pengguna:sandi"  ->  curl -u "pengguna:***"
    (rb"(-u\s+[\"']?[^\"':\s]+:)([^\"'\s]{4,})", rb"\1***", "sandi pada opsi curl -u"),
    # kredensial di dalam variabel: C="pengguna:sandi" (URL berskema tidak ikut kena)
    (rb"(=\s*[\"']?[A-Za-z0-9_.-]{3,}:)([^\s\"'/]{6,})([\"'])", rb"\1***\3",
     "sandi pada variabel pengguna:sandi"),
    # PASSWORD=..., DB_PASSWORD=..., MYSQL_PASSWORD=...
    (rb"(?i)((?:db_|mysql_)?password\s*[=:]\s*[\"']?)(?!\*\*\*|null|true|false)([^\s\"'`\\,]{6,})",
     rb"\1***", "nilai PASSWORD="),
    # APP_KEY=base64:...
    (rb"(?i)(app_key\s*[=:]\s*)(base64:)?[A-Za-z0-9+/=]{20,}", rb"\1\2***", "APP_KEY"),
    # base64 panjang yang berdiri sendiri (kunci enkripsi Laravel)
    (rb"(?i)(?<!base64:)\bbase64:[A-Za-z0-9+/=]{30,}", b"base64:***", "nilai base64 panjang"),
    # token pemasang sementara
    (rb"hmt-[0-9a-f]{8,}", b"hmt-***", "token pemasang"),
    (rb"init-[0-9a-f]{6,}", b"init-***", "token nama berkas pemasang"),
    # token layanan lain yang umum
    (rb"(ghp_|gho_|github_pat_)[A-Za-z0-9_]{20,}", rb"\1***", "token GitHub"),
    (rb"sk-[A-Za-z0-9]{20,}", b"sk-***", "API key gaya OpenAI"),
    (rb"xox[bp]-[A-Za-z0-9-]{10,}", b"xox-***", "token Slack"),
]

LOOKS_SENSITIVE = re.compile(
    rb"(?i)(password|passwd|pass|sandi|secret|token|api[_-]?key|app[_-]?key)\s*[:=]\s*"
    rb"[\"']?([A-Za-z0-9!@#$%^&*_+=./-]{6,})"
)
ALLOWED = {b"***", b"null", b"true", b"false", b"password", b"base64", b"newpass", b"secret"}


def samarkan(masukan, keluaran):
    data = open(masukan, "rb").read()

    print("== penggantian ==")
    for pattern, replacement, label in RULES:
        data, count = re.subn(pattern, replacement, data)
        print(f"{label:34} {count}x")

    open(keluaran, "wb").write(data)
    print("\nTersimpan:", keluaran)

    print("\n== nilai yang masih menempel pada kata kunci sensitif ==")
    found = {}
    for match in LOOKS_SENSITIVE.finditer(data):
        value = match.group(2)
        if value.lower() in ALLOWED or value.startswith(b"$"):
            continue
        found[value] = found.get(value, 0) + 1

    for value, count in sorted(found.items(), key=lambda kv: -kv[1])[:20]:
        print(f"  {value.decode('utf-8', 'replace')[:60]:60} {count}x")
    print(f"  total nilai berbeda: {len(found)}")
    print("\nPeriksa daftar di atas; selain istilah kode biasa, semua nilai harus ***.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    sumber = sys.argv[1]
    tujuan = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        "SESI CHAT LLM", os.path.basename(sumber)
    )
    samarkan(sumber, tujuan)
