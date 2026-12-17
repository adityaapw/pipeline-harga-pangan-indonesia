select
    p.kode_bps,
    p.nama_provinsi,
    k.komoditas,
    f.tanggal,
    f.harga,
    i.inflasi_yoy
from {{ ref('fct_harga_bulanan') }} f
join {{ ref('dim_provinsi') }} p using (kode_bps)
join {{ ref('dim_komoditas') }} k using (komoditas_id)
left join {{ ref('fct_inflasi_bulanan') }} i
    on i.kode_bps = f.kode_bps
   and i.tanggal = f.tanggal