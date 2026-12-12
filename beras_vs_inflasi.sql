-- Harga beras premium vs inflasi per provinsi, tahun 2025
-- Sumber: Bapanas (raw.harga_pangan_provinsi) dan BPS (raw.inflasi_yoy_provinsi)
-- Join memakai kode_bps (kode provinsi Bapanas x 100 = kode BPS)

WITH beras AS (
    SELECT kode_bps, nama_provinsi, ROUND(AVG(harga)::numeric, 0) AS harga_beras_2025
    FROM raw.harga_pangan_provinsi
    WHERE komoditas = 'Beras Premium'
      AND tanggal BETWEEN '2025-01-01' AND '2025-12-01'
    GROUP BY kode_bps, nama_provinsi
),
inflasi AS (
    SELECT kode_bps, ROUND(AVG(inflasi_yoy)::numeric, 2) AS inflasi_2025
    FROM raw.inflasi_yoy_provinsi
    WHERE tanggal BETWEEN '2025-01-01' AND '2025-12-01'
    GROUP BY kode_bps
)
SELECT b.nama_provinsi, b.harga_beras_2025, i.inflasi_2025
FROM beras b
JOIN inflasi i USING (kode_bps)
ORDER BY b.harga_beras_2025 DESC
LIMIT 10;