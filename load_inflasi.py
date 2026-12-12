import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv

load_dotenv()

# Koneksi ke PostgreSQL di Docker (port 5433)
url = URL.create(
    "postgresql+psycopg",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host="localhost",
    port=5433,
    database=os.getenv("POSTGRES_DB"),
)
engine = create_engine(url)

# 1. Extract: baca data mentah
df = pd.read_csv("data/raw/inflasi_yoy_provinsi.csv")
print("Baris mentah:", len(df))

# 2. Transform: bersihkan data
BULAN = {
    "Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6,
    "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10,
    "November": 11, "Desember": 12,
}

# Buang periode yang bukan nama bulan (misalnya baris tahunan, kalau ada)
df = df[df["periode"].isin(BULAN.keys())].copy()

df["provinsi"] = df["provinsi"].str.replace("PROV ", "", regex=False).str.strip()
df["bulan"] = df["periode"].map(BULAN)
df["tanggal"] = pd.to_datetime(dict(year=df["tahun"], month=df["bulan"], day=1))
df = df[["kode_bps", "provinsi", "tanggal", "inflasi_yoy"]].sort_values(["kode_bps", "tanggal"])
print("Baris bersih:", len(df))
print(df.head())

# 3. Load: simpan ke PostgreSQL
with engine.begin() as conn:
    conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))

df.to_sql("inflasi_yoy_provinsi", engine, schema="raw",
          if_exists="replace", index=False)

with engine.connect() as conn:
    jumlah = conn.execute(text("SELECT COUNT(*) FROM raw.inflasi_yoy_provinsi")).scalar()
print(f"\nBerhasil! {jumlah} baris tersimpan di tabel raw.inflasi_yoy_provinsi")