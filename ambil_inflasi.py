import os
import csv
import time
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("API_KEY")

BASE = "https://webapi.bps.go.id/v1/api/list/model"
DOMAIN = "0000"
VAR_ID = 2263       # Inflasi Y-on-Y 38 Provinsi (2022=100)
JUMLAH_TAHUN = 3    # ambil 3 tahun terakhir


def get_json(url, params=None, max_coba=5):
    for coba in range(1, max_coba + 1):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * coba)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Gagal setelah beberapa kali coba")


# 1. Cari ID tahun yang tersedia untuk variabel ini
resp_th = get_json(f"{BASE}/th/domain/{DOMAIN}/key/{key}", params={"var": VAR_ID})
daftar_th = resp_th["data"][1]
print("Tahun tersedia:", [t.get("th") for t in daftar_th])

daftar_th = sorted(daftar_th, key=lambda t: int(t["th"]))[-JUMLAH_TAHUN:]
th_param = ";".join(str(t["th_id"]) for t in daftar_th)

# 2. Ambil datanya
time.sleep(1)
data = get_json(f"{BASE}/data/domain/{DOMAIN}/var/{VAR_ID}/th/{th_param}/key/{key}")
isi = data["datacontent"]
print("Jumlah titik data:", len(isi))

# 3. Uraikan datacontent jadi baris tabel
#    key = vervar + var + turvar + th + turth
turvar_list = data.get("turvar") or [{"val": 0, "label": "-"}]
turth_list = data.get("turtahun") or [{"val": 0, "label": "-"}]

baris = []
for prov in data["vervar"]:
    for tv in turvar_list:
        for th in data["tahun"]:
            for bln in turth_list:
                k = f"{prov['val']}{VAR_ID}{tv['val']}{th['val']}{bln['val']}"
                if k in isi:
                    baris.append({
                        "kode_bps": prov["val"],
                        "provinsi": prov["label"],
                        "tahun": th["label"],
                        "periode": bln["label"],
                        "inflasi_yoy": isi[k],
                    })

print("Jumlah baris:", len(baris))
for b in baris[:5]:
    print(b)

# 4. Simpan ke CSV
os.makedirs("data/raw", exist_ok=True)
with open("data/raw/inflasi_yoy_provinsi.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["kode_bps", "provinsi", "tahun", "periode", "inflasi_yoy"])
    writer.writeheader()
    writer.writerows(baris)
print("Tersimpan di data/raw/inflasi_yoy_provinsi.csv")