import pandas as pd

df = pd.read_csv("data/raw/bapanas/harga_konsumen_provinsi_2021_2026.csv")

print("Jumlah baris & kolom:", df.shape)
print("Jumlah provinsi:", df["Nama Provinsi"].nunique())
print("Jumlah komoditas:", df["Komoditas"].nunique())
print("Harga kosong ('-'):", (df["Harga"].astype(str).str.strip() == "-").sum(), "baris")

# Cari format harga yang bukan "Rp..." dan bukan "-"
h = df["Harga"].astype(str).str.strip()
aneh = h[(h != "-") & ~h.str.match(r"^Rp[\d,]+$")]
print("\nJumlah format harga lain:", len(aneh))
print(aneh.value_counts().head(15))
print("Sel harga benar-benar kosong:", df["Harga"].isna().sum())