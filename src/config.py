import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy import inspect, text

load_dotenv()

BPS_API_KEY = os.getenv("API_KEY")

BULAN = {
    "Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6,
    "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10,
    "November": 11, "Desember": 12,
}


def get_engine():
    """Koneksi ke PostgreSQL, semua pengaturan dibaca dari .env."""
    url = URL.create(
        os.getenv("POSTGRES_DRIVER", "postgresql+psycopg"),
        username=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database=os.getenv("POSTGRES_DB"),
    )
    return create_engine(url)

def replace_table(df, table, schema="raw", engine=None):
    """Ganti isi tabel tanpa menghapus tabelnya (aman untuk view dbt)."""
    engine = engine or get_engine()
    with engine.begin() as conn:  # satu transaksi: gagal = batal semua
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))
        if inspect(conn).has_table(table, schema=schema):
            conn.execute(text(f"TRUNCATE TABLE {schema}.{table}"))
            df.to_sql(table, conn, schema=schema, if_exists="append", index=False)
        else:
            df.to_sql(table, conn, schema=schema, if_exists="fail", index=False)