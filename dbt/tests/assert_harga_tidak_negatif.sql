-- Harga pangan tidak boleh nol atau negatif
select *
from {{ ref('fct_harga_bulanan') }}
where harga <= 0