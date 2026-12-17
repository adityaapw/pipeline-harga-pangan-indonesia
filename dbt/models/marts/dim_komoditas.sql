select
    row_number() over (order by komoditas) as komoditas_id,
    komoditas
from (
    select distinct komoditas
    from {{ ref('stg_harga_pangan') }}
) k