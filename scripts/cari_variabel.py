import os
import csv
import time
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("API_KEY")

KATA_KUNCI = "inflasi"
DOMAIN = "0000"  # 0000 = nasional
JEDA = 1         # detik antar request


def ambil_halaman(page, max_coba=5):
    """Ambil satu halaman, coba ulang kalau kena rate limit (429)."""
    url = f"https://webapi.bps.go.id/v1/api/list/model/var/domain/{DOMAIN}/key/{key}"
    for coba in range(1, max_coba + 1):
        r = requests.get(url, params={"page": page}, timeout=30)
        if r.status_code == 429:
            tunggu = 5 * coba
            print(f"\nKena rate limit di halaman {page}, tunggu {tunggu} detik...")
            time.sleep(tunggu)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"Gagal ambil halaman {page} setelah {max_coba} kali coba")


page = 1
hasil = []

while True:
    resp = ambil_halaman(page)
    info, records = resp["data"][0], resp["data"][1]
    print(f"Halaman {page}/{info['pages']}", end="\r")

    for v in records:
        if KATA_KUNCI in str(v.get("title", "")).lower():
            hasil.append(v)

    if page >= info["pages"]:
        break
    page += 1
    time.sleep(JEDA)

print(f"\n\nDitemukan {len(hasil)} variabel berisi '{KATA_KUNCI}':\n")
for v in hasil:
    print(v["var_id"], "-", v["title"], "|", v.get("sub_name"))

# Simpan hasil supaya tidak perlu mengulang pencarian
os.makedirs("data", exist_ok=True)
with open("data/variabel_inflasi.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["var_id", "title", "sub_name", "unit"],
                            extrasaction="ignore")
    writer.writeheader()
    writer.writerows(hasil)
print("\nTersimpan di data/variabel_inflasi.csv")