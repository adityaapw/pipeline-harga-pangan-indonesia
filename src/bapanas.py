import pandas as pd
from sqlalchemy import text
from src.config import BULAN, get_engine

FILE_BAPANAS = "data/raw/bapanas/harga_konsumen_provinsi_2021_2026.csv"


def extract(path=FILE_BAPANAS):
    df = pd.read_csv(path)
    df.columns = ["kode_prov", "nama_provinsi", "komoditas", "tahun", "bulan", "harga"]
    print(f"[extract] bapanas: {len(df)} baris")
    return df


def transform(df):
    df = df.copy()
    for kol in ["nama_provinsi", "komoditas", "bulan", "harga"]:
        df[kol] = df[kol].astype(str).str.strip()

    df["bulan_num"] = df["bulan"].map(BULAN)
    tidak_dikenal = df["bulan_num"].isna().sum()
    if tidak_dikenal:
        raise ValueError(f"{tidak_dikenal} baris punya nama bulan yang tidak dikenali")

    # "Rp12,072" -> 12072, "-" atau kosong -> NULL
    df["harga"] = pd.to_numeric(
        df["harga"].str.replace("Rp", "", regex=False).str.replace(",", "", regex=False),
        errors="coerce")

    df["tanggal"] = pd.to_datetime(dict(year=df["tahun"], month=df["bulan_num"], day=1))
    df["kode_bps"] = df["kode_prov"] * 100

    # Satu nama baku per kode provinsi
    nama_baku = df.groupby("kode_prov")["nama_provinsi"].agg(lambda s: s.mode()[0])
    df["nama_provinsi"] = df["kode_prov"].map(nama_baku)

    df = df[["kode_bps", "nama_provinsi", "komoditas", "tanggal", "harga"]]
    dup = df.duplicated(subset=["kode_bps", "komoditas", "tanggal"]).sum()
    if dup:
        raise ValueError(f"Ditemukan {dup} baris duplikat")

    print(f"[transform] bapanas: {len(df)} baris, {df['harga'].isna().sum()} harga NULL")
    return df


def load(df, engine=None):
    engine = engine or get_engine()
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))
    df.to_sql("harga_pangan_provinsi", engine, schema="raw", if_exists="replace", index=False)
    print(f"[load] bapanas: {len(df)} baris tersimpan")


def run():
    load(transform(extract()))


if __name__ == "__main__":
    run()