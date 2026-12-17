select
    kode_bps::int                 as kode_bps,
    provinsi                      as nama_provinsi_bps,
    tanggal::date                 as tanggal,
    inflasi_yoy::numeric(6, 2)    as inflasi_yoy
from {{ source('raw', 'inflasi_yoy_provinsi') }}
where kode_bps::int <> 9999   -- 9999 = angka nasional, bukan provinsi