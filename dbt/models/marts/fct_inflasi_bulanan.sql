select
    kode_bps,
    tanggal,
    inflasi_yoy
from {{ ref('stg_inflasi') }}