import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv

load_dotenv()
engine = create_engine(URL.create(
    "postgresql+psycopg",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host="localhost", port=5433,
    database=os.getenv("POSTGRES_DB"),
))

BULAN = {"Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6,
         "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10,
         "November": 11, "Desember": 12}

# 1. Extract
df = pd.read_csv("data/raw/bapanas/harga_konsumen_provinsi_2021_2026.csv")
df.columns = ["kode_prov", "nama_provinsi", "komoditas", "tahun", "bulan", "harga"]
print("Baris mentah:", len(df))

# 2. Transform
for kol in ["nama_provinsi", "komoditas", "bulan", "harga"]:
    df[kol] = df[kol].astype(str).str.strip()

df["bulan_num"] = df["bulan"].map(BULAN)
print("Bulan tidak dikenali:", df["bulan_num"].isna().sum())

# Harga: "Rp12,072" -> 12072, "-" -> NULL
df["harga"] = pd.to_numeric(
    df["harga"].str.replace("Rp", "", regex=False).str.replace(",", "", regex=False),
    errors="coerce",
)
print("Harga NULL:", df["harga"].isna().sum())

df["tanggal"] = pd.to_datetime(dict(year=df["tahun"], month=df["bulan_num"], day=1))
df["kode_bps"] = df["kode_prov"] * 100   # 11 -> 1100, cocok dengan kode BPS

# Pilih satu nama provinsi baku per kode (yang paling sering muncul)
nama_baku = df.groupby("kode_prov")["nama_provinsi"].agg(lambda s: s.mode()[0])
df["nama_provinsi"] = df["kode_prov"].map(nama_baku)
print("Jumlah kode provinsi:", df["kode_prov"].nunique())
print("Jumlah nama provinsi setelah dibakukan:", df["nama_provinsi"].nunique())

df = df[["kode_bps", "nama_provinsi", "komoditas", "tanggal", "harga"]]

# Cek duplikat: satu provinsi + komoditas + bulan seharusnya hanya 1 baris
dup = df.duplicated(subset=["kode_bps", "komoditas", "tanggal"]).sum()
print("Baris duplikat:", dup)

# 3. Load
with engine.begin() as conn:
    conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))
df.to_sql("harga_pangan_provinsi", engine, schema="raw", if_exists="replace", index=False)

with engine.connect() as conn:
    n = conn.execute(text("SELECT COUNT(*) FROM raw.harga_pangan_provinsi")).scalar()
print(f"\nBerhasil! {n} baris tersimpan di raw.harga_pangan_provinsi")