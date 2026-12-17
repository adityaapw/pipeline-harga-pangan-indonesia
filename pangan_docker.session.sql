select kode_bps / 100 as kode_bapanas, nama_provinsi
from analytics_marts.dim_provinsi
where kode_bps >= 9100
order by kode_bps;