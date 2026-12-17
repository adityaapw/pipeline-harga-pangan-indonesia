-- Harga beras premium vs inflasi per provinsi, tahun 2025
-- Sumber: mart dbt (analytics_marts.mart_harga_vs_inflasi)

SELECT
    nama_provinsi,
    ROUND(AVG(harga), 0)        AS harga_beras_2025,
    ROUND(AVG(inflasi_yoy), 2)  AS inflasi_2025
FROM analytics_marts.mart_harga_vs_inflasi
WHERE komoditas = 'Beras Premium'
  AND tanggal BETWEEN '2025-01-01' AND '2025-12-01'
GROUP BY nama_provinsi
ORDER BY harga_beras_2025 DESC
LIMIT 10;