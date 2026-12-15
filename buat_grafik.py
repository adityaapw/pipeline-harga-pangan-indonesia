import os
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from sqlalchemy import create_engine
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

query = """
WITH beras AS (
    SELECT kode_bps, nama_provinsi, AVG(harga) AS harga
    FROM raw.harga_pangan_provinsi
    WHERE komoditas = 'Beras Premium'
      AND tanggal BETWEEN '2025-01-01' AND '2025-12-01'
    GROUP BY kode_bps, nama_provinsi
),
inflasi AS (
    SELECT kode_bps, AVG(inflasi_yoy) AS inflasi
    FROM raw.inflasi_yoy_provinsi
    WHERE tanggal BETWEEN '2025-01-01' AND '2025-12-01'
    GROUP BY kode_bps
)
SELECT b.nama_provinsi, b.harga, i.inflasi
FROM beras b JOIN inflasi i USING (kode_bps)
"""
df = pd.read_sql(query, engine)
print("Jumlah provinsi:", len(df))

# Warna & gaya
BIRU, TEKS, TEKS2, GRID = "#257de0", "#191919", "#666666", "#e7e7e7"

fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
ax.scatter(df["harga"], df["inflasi"], s=60, color=BIRU,
           edgecolor="white", linewidth=1.5, zorder=3)

# Label hanya untuk provinsi yang menarik
sorot = pd.concat([
    df.nlargest(2, "harga"),     # harga tertinggi
    df.nlargest(1, "inflasi"),   # inflasi tertinggi
    df.nsmallest(1, "inflasi"),  # inflasi terendah
]).drop_duplicates()
for _, r in sorot.iterrows():
    ax.annotate(r["nama_provinsi"], (r["harga"], r["inflasi"]),
                xytext=(7, 5), textcoords="offset points",
                fontsize=9, color=TEKS)

# Judul langsung menyampaikan temuan
ax.set_title("Harga beras tinggi tidak selalu berarti inflasi tinggi",
             loc="left", fontsize=14, color=TEKS, fontweight="bold", pad=24)
ax.text(0, 1.02, "Rata-rata 2025 per provinsi (38 provinsi) · Sumber: Bapanas & BPS",
        transform=ax.transAxes, fontsize=9, color=TEKS2)

ax.set_xlabel("Harga beras premium (Rp/kg)", color=TEKS2)
ax.set_ylabel("Inflasi tahunan (%)", color=TEKS2)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", ".")))

ax.grid(color=GRID, linewidth=0.8, zorder=0)
for sisi in ["top", "right", "left"]:
    ax.spines[sisi].set_visible(False)
ax.spines["bottom"].set_color("#c2c2c2")
ax.tick_params(colors=TEKS2, length=0)

os.makedirs("docs", exist_ok=True)
plt.tight_layout()
plt.savefig("docs/hasil_beras_vs_inflasi.png", facecolor="white")
print("Grafik tersimpan di docs/hasil_beras_vs_inflasi.png")

fig2 = px.scatter(
    df, x="harga", y="inflasi",
    hover_name="nama_provinsi",
    hover_data={"harga": ":,.0f", "inflasi": ":.2f"},
    labels={"harga": "Harga beras premium (Rp/kg)", "inflasi": "Inflasi tahunan (%)"},
    title="Harga beras tinggi tidak selalu berarti inflasi tinggi<br>"
          "<sup>Rata-rata 2025 per provinsi (38 provinsi) · Sumber: Bapanas & BPS · "
          "Arahkan kursor ke titik untuk melihat nama provinsi</sup>",
)
fig2.update_traces(marker=dict(size=11, color="#257de0",
                               line=dict(width=1.5, color="white")))
fig2.update_layout(template="plotly_white", font=dict(color="#191919"),
                   separators=",.")
fig2.write_html("docs/index.html", include_plotlyjs="cdn")
print("Grafik interaktif tersimpan di docs/index.html")