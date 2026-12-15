import os
import time
import requests
import pandas as pd
from sqlalchemy import text
from src.config import BPS_API_KEY, BULAN, get_engine

BASE = "https://webapi.bps.go.id/v1/api/list/model"
VAR_INFLASI_YOY = 2263  # Inflasi Y-on-Y 38 Provinsi (2022=100)


def _get_json(url, params=None, max_coba=5):
    """GET dengan retry kalau kena rate limit (429)."""
    for coba in range(1, max_coba + 1):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * coba)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"Gagal mengambil {url.split('/key/')[0]} setelah {max_coba} kali coba")


def extract(var_id=VAR_INFLASI_YOY, jumlah_tahun=3, domain="0000"):
    """Ambil data inflasi dari BPS WebAPI, simpan mentahnya ke CSV."""
    resp_th = _get_json(f"{BASE}/th/domain/{domain}/key/{BPS_API_KEY}", params={"var": var_id})
    daftar_th = sorted(resp_th["data"][1], key=lambda t: int(t["th"]))[-jumlah_tahun:]
    th_param = ";".join(str(t["th_id"]) for t in daftar_th)

    time.sleep(1)
    data = _get_json(f"{BASE}/data/domain/{domain}/var/{var_id}/th/{th_param}/key/{BPS_API_KEY}")
    isi = data["datacontent"]
    turvar_list = data.get("turvar") or [{"val": 0, "label": "-"}]
    turth_list = data.get("turtahun") or [{"val": 0, "label": "-"}]

    rows = []
    for prov in data["vervar"]:
        for tv in turvar_list:
            for th in data["tahun"]:
                for bln in turth_list:
                    k = f"{prov['val']}{var_id}{tv['val']}{th['val']}{bln['val']}"
                    if k in isi:
                        rows.append({
                            "kode_bps": prov["val"],
                            "provinsi": prov["label"],
                            "tahun": th["label"],
                            "periode": bln["label"],
                            "inflasi_yoy": isi[k],
                        })

    df = pd.DataFrame(rows)
    os.makedirs("data/raw", exist_ok=True)
    df.to_csv("data/raw/inflasi_yoy_provinsi.csv", index=False)
    print(f"[extract] inflasi: {len(df)} baris")
    return df


def transform(df):
    """Bersihkan nama provinsi dan ubah bulan menjadi tanggal."""
    df = df[df["periode"].isin(BULAN.keys())].copy()
    df["provinsi"] = df["provinsi"].str.replace("PROV ", "", regex=False).str.strip()
    df["tanggal"] = pd.to_datetime(dict(
        year=df["tahun"].astype(int), month=df["periode"].map(BULAN), day=1))
    df = df[["kode_bps", "provinsi", "tanggal", "inflasi_yoy"]].sort_values(["kode_bps", "tanggal"])
    print(f"[transform] inflasi: {len(df)} baris")
    return df


def load(df, engine=None):
    """Simpan ke tabel raw.inflasi_yoy_provinsi."""
    engine = engine or get_engine()
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))
    df.to_sql("inflasi_yoy_provinsi", engine, schema="raw", if_exists="replace", index=False)
    print(f"[load] inflasi: {len(df)} baris tersimpan")


def run():
    load(transform(extract()))


if __name__ == "__main__":
    run()