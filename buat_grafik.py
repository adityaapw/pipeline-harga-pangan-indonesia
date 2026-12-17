import os
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from src.config import get_engine

QUERY = """
SELECT
    nama_provinsi,
    AVG(harga)        AS harga,
    AVG(inflasi_yoy)  AS inflasi
FROM analytics_marts.mart_harga_vs_inflasi
WHERE komoditas = 'Beras Premium'
  AND tanggal BETWEEN '2025-01-01' AND '2025-12-01'
GROUP BY nama_provinsi
HAVING AVG(inflasi_yoy) IS NOT NULL
"""

BIRU, TEKS, TEKS2, GRID = "#257de0", "#191919", "#666666", "#e7e7e7"


def grafik_png(df):
    r = df["harga"].corr(df["inflasi"])   # korelasi harga vs inflasi

    fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
    ax.scatter(df["harga"], df["inflasi"], s=60, color=BIRU,
               edgecolor="white", linewidth=1.5, zorder=3)

    sorot = pd.concat([
        df.nlargest(2, "harga"),     # harga tertinggi
        df.nlargest(2, "inflasi"),   # 2 inflasi tertinggi
        df.nsmallest(1, "inflasi"),  # inflasi terendah
        df.nsmallest(1, "harga"),    # harga termurah
    ]).drop_duplicates()
    for _, row in sorot.iterrows():
        ax.annotate(row["nama_provinsi"], (row["harga"], row["inflasi"]),
                    xytext=(7, 5), textcoords="offset points",
                    fontsize=9, color=TEKS)

    ax.set_title("Harga beras dan inflasi per provinsi, 2025",
                 loc="left", fontsize=14, color=TEKS, fontweight="bold", pad=24)
    ax.text(0, 1.02,
            f"Rata-rata 2025, {len(df)} provinsi · Korelasi harga–inflasi: r = {r:.2f} · Sumber: Bapanas & BPS",
            transform=ax.transAxes, fontsize=9, color=TEKS2)
    ax.set_xlabel("Harga beras premium (Rp/kg)", color=TEKS2)
    ax.set_ylabel("Inflasi tahunan (%)", color=TEKS2)
    ax.xaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", ".")))

    ax.grid(color=GRID, linewidth=0.8, zorder=0)
    for sisi in ["top", "right", "left"]:
        ax.spines[sisi].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(colors=TEKS2, length=0)

    plt.tight_layout()
    plt.savefig("docs/hasil_beras_vs_inflasi.png", facecolor="white")
    plt.close(fig)
    print(f"[grafik] docs/hasil_beras_vs_inflasi.png (r = {r:.2f})")


def grafik_interaktif(df):
    fig = px.scatter(
        df, x="harga", y="inflasi",
        hover_name="nama_provinsi",
        hover_data={"harga": ":,.0f", "inflasi": ":.2f"},
        labels={"harga": "Harga beras premium (Rp/kg)", "inflasi": "Inflasi tahunan (%)"},
        title="Harga beras tinggi tidak selalu berarti inflasi tinggi<br>"
              "<sup>Rata-rata 2025 per provinsi (38 provinsi) · Sumber: Bapanas & BPS · "
              "Arahkan kursor ke titik untuk melihat nama provinsi</sup>",
    )
    fig.update_traces(marker=dict(size=11, color=BIRU, line=dict(width=1.5, color="white")))
    fig.update_layout(template="plotly_white", font=dict(color=TEKS), separators=",.")
    fig.write_html("docs/index.html", include_plotlyjs="cdn")
    print("[grafik] docs/index.html")


def main():
    df = pd.read_sql(QUERY, get_engine())
    tanpa_outlier = df[df["nama_provinsi"] != "Papua Pegunungan"]
    print(f"r tanpa Papua Pegunungan: {tanpa_outlier['harga'].corr(tanpa_outlier['inflasi']):.2f}")
    os.makedirs("docs", exist_ok=True)
    grafik_png(df)
    grafik_interaktif(df)


if __name__ == "__main__":
    main()