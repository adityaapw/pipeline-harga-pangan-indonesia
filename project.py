import os
import json
import csv
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("API_KEY")

# 1. Extract: ambil data dari API BPS
url = f"https://webapi.bps.go.id/v1/api/domain/type/prov/key/{key}"
r = requests.get(url, timeout=30)
r.raise_for_status()
response = r.json()

# Struktur respons BPS: data[0] = info halaman, data[1] = daftar provinsi
provinsi = response["data"][1]
print(f"Jumlah provinsi: {len(provinsi)}")

# 2. Simpan data mentah (raw) apa adanya, diberi tanggal
os.makedirs("data/raw", exist_ok=True)
tanggal = datetime.now().strftime("%Y%m%d")
with open(f"data/raw/provinsi_{tanggal}.json", "w", encoding="utf-8") as f:
    json.dump(response, f, ensure_ascii=False, indent=2)

# 3. Simpan versi rapi ke CSV
with open("data/raw/provinsi.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["domain_id", "domain_name", "domain_url"])
    writer.writeheader()
    writer.writerows(provinsi)

# Tampilkan 5 baris pertama
for p in provinsi[:5]:
    print(p["domain_id"], "-", p["domain_name"])