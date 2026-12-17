select distinct
    kode_bps,
    nama_provinsi
from {{ ref('stg_harga_pangan') }}