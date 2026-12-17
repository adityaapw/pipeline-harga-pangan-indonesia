select
    m.kode_bps,
    m.nama_provinsi,
    h.komoditas,
    h.tanggal::date                       as tanggal,
    nullif(h.harga, 0)::numeric(12, 2)    as harga  -- harga 0 = tidak dilaporkan
from {{ source('raw', 'harga_pangan_provinsi') }} h
join {{ ref('map_kode_provinsi') }} m
    on m.kode_bapanas = h.kode_bps / 100