select
    h.kode_bps,
    k.komoditas_id,
    h.tanggal,
    h.harga
from {{ ref('stg_harga_pangan') }} h
join {{ ref('dim_komoditas') }} k using (komoditas)