-- Satu provinsi + komoditas + bulan hanya boleh punya satu harga
select kode_bps, komoditas_id, tanggal, count(*) as jumlah
from {{ ref('fct_harga_bulanan') }}
group by kode_bps, komoditas_id, tanggal
having count(*) > 1