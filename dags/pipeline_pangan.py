import os
from datetime import datetime
from airflow.sdk import dag, task

PROJECT_DIR = "/opt/airflow"


@dag(
    schedule="0 6 5 * *",          # setiap tanggal 5, jam 06:00
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["pangan", "bps", "bapanas", "dbt"],
)
def pipeline_pangan():

    @task
    def inflasi_bps():
        os.chdir(PROJECT_DIR)
        from src import bps_inflasi
        bps_inflasi.run()

    @task
    def harga_bapanas():
        os.chdir(PROJECT_DIR)
        from src import bapanas
        bapanas.run()

    @task.bash
    def dbt_build():
        return "cd /opt/airflow/dbt && dbt build --project-dir . --profiles-dir ."

    @task
    def perbarui_grafik():
        os.chdir(PROJECT_DIR)
        import buat_grafik
        buat_grafik.main()

    [inflasi_bps(), harga_bapanas()] >> dbt_build() >> perbarui_grafik()


pipeline_pangan()