# Pipeline Harga Pangan Indonesia

Pipeline data yang mengintegrasikan data publik dari **BPS** (inflasi) dan **Badan Pangan Nasional** (harga pangan) ke dalam satu database PostgreSQL, sehingga harga pangan dan inflasi di 38 provinsi bisa dianalisis bersama. Pipeline berjalan otomatis setiap bulan dengan **Apache Airflow**, lalu data dimodelkan dan diuji dengan **dbt**.

**Tech stack:** Python · PostgreSQL · Docker · Apache Airflow · dbt · SQL · Git
**Data:** 36.000+ baris harga pangan (27 komoditas, 2021–2026) dan 1.300+ baris inflasi bulanan (38 provinsi)

## Masalah yang diselesaikan
Data harga pangan dan inflasi tersebar di instansi berbeda, dengan format, penamaan, bahkan **sistem kode wilayah** yang tidak sama.
Project ini mengotomatiskan pengambilan, pembersihan, penyatuan, dan pengujian data tersebut, sehingga hasil analisisnya bisa dipercaya.

## Arsitektur
```mermaid
flowchart LR
    A[BPS WebAPI] --> T1[inflasi_bps]
    B[Bapanas - data.go.id] --> T2[harga_bapanas]
    T1 --> R[(schema raw)]
    T2 --> R
    R --> T3[dbt_build: staging, marts, tests]
    T3 --> M[(schema marts)]
    M --> T4[perbarui_grafik]
    T4 --> E[Grafik & GitHub Pages]
    subgraph Airflow - terjadwal tiap tanggal 5
        T1
        T2
        T3
        T4
    end
```

## Yang dikerjakan
- **Extract:** mengambil data dari BPS WebAPI dengan pagination dan penanganan rate limit (retry with backoff)
- **Transform:** membersihkan format harga ("Rp12,072" → 12072), nilai kosong, spasi berlebih, dan 77 variasi nama provinsi menjadi 38
- **Load:** menyimpan ke PostgreSQL di Docker dengan `TRUNCATE` + insert dalam satu transaksi, sehingga aman bagi view dbt dan data lama tidak hilang jika load gagal
- **Integrasi:** menyatukan dua sumber lewat tabel pemetaan kode provinsi (Bapanas → BPS)
- **Data quality:** pengecekan di Python (duplikat, format bulan) dan 16 data test otomatis di dbt

## Orkestrasi (Airflow)
Pipeline dijadwalkan dengan Apache Airflow setiap tanggal 5 pukul 06:00 WIB.
Data inflasi dan harga pangan dimuat secara paralel, lalu dbt membangun model dan menjalankan test. Grafik hanya diperbarui jika semua test lulus.

![DAG Airflow](docs/airflow_dag_v2.png)

## Data modeling (dbt)
Data mentah di schema `raw` dimodelkan dengan dbt menjadi star schema:

- **Staging:** `stg_inflasi`, `stg_harga_pangan`: penyeragaman tipe data, pemetaan kode provinsi, harga 0 → NULL, pemisahan angka nasional
- **Dimensi:** `dim_provinsi` (38 provinsi), `dim_komoditas` (27 komoditas)
- **Fakta:** `fct_harga_bulanan`, `fct_inflasi_bulanan`
- **Mart:** `mart_harga_vs_inflasi`, siap dipakai untuk analisis dan grafik

Pemetaan kode provinsi disimpan sebagai seed ([`dbt/seeds/map_kode_provinsi.csv`](dbt/seeds/map_kode_provinsi.csv)).
Data test mencakup `unique`, `not_null`, `relationships` antar tabel, serta test khusus: harga tidak boleh nol/negatif dan tidak ada duplikat provinsi–komoditas–bulan.

## Contoh hasil
Query [`sql/beras_vs_inflasi.sql`](sql/beras_vs_inflasi.sql) mengambil data dari mart dbt. Grafik di bawah dibuat otomatis oleh [`buat_grafik.py`](buat_grafik.py) sebagai task terakhir di Airflow.

![Harga beras vs inflasi per provinsi](docs/hasil_beras_vs_inflasi.png)

👉 [Lihat grafik interaktif](https://adityaapw.github.io/pipeline-harga-pangan-indonesia/) (arahkan kursor ke titik untuk melihat nama provinsi)

**Temuan:** secara keseluruhan, harga beras dan inflasi berkorelasi positif lemah–sedang (r = 0,39). Namun korelasi ini sepenuhnya disebabkan oleh satu provinsi, **Papua Pegunungan**, yang memiliki harga beras premium tertinggi (~Rp27.800/kg) sekaligus inflasi tertinggi (~4,7%). Tanpa Papua Pegunungan, korelasinya berbalik menjadi negatif lemah (r = −0,22).
Kesimpulannya, untuk sebagian besar provinsi harga beras dan inflasi praktis tidak berhubungan. Ini menunjukkan pentingnya memeriksa outlier sebelum menarik kesimpulan dari satu angka korelasi.

## Catatan kualitas data
- **Kode provinsi Papua berbeda antara Bapanas dan BPS.** Bapanas memakai kode wilayah Kemendagri (mis. 95 = Papua Pegunungan), sedangkan BPS memakai kode sendiri (9700 = Papua Pegunungan). Versi awal pipeline memakai rumus "kode Bapanas × 100", sehingga lima provinsi Papua tergabung dengan provinsi yang salah. Kesalahan ini terdeteksi oleh test `relationships` di dbt, lalu diperbaiki dengan tabel pemetaan kode. Perbaikan ini mengubah kesimpulan analisis untuk wilayah Papua.
- 1.210 dari 36.348 baris harga (3,3%) tidak memiliki nilai (465 bertanda "-", 745 sel kosong), disimpan sebagai NULL.
- 4 baris harga bernilai Rp0 (Jagung Tingkat Peternak dan Ikan Bandeng) terdeteksi oleh test dbt dan diperlakukan sebagai NULL.
- Nama provinsi di data Bapanas tidak konsisten (77 variasi untuk 38 provinsi), sehingga penggabungan memakai kode, bukan nama.
- Sebagian nama bulan di data Bapanas mengandung spasi berlebih, dibersihkan sebelum diproses.
- Data inflasi BPS menyertakan angka nasional (kode 9999), yang dipisahkan dari data provinsi.
- Daftar domain provinsi di BPS WebAPI hanya memuat 34 provinsi, sedangkan data inflasinya sudah mencakup 38 provinsi.

## Roadmap
- [x] Ingest data inflasi per provinsi (BPS WebAPI)
- [x] Ingest harga pangan per provinsi (Bapanas)
- [x] Simpan dan integrasikan di PostgreSQL (Docker)
- [x] Orkestrasi otomatis dengan Airflow
- [x] Data modeling & data testing dengan dbt
- [ ] Otomatisasi pengambilan data Bapanas (tanpa unduh manual)
- [ ] Incremental load (hanya memuat data baru)

## Struktur folder
```
├── dags/             # DAG Airflow
├── dbt/              # model dbt (staging, marts), seed, dan test
├── src/              # kode pipeline (extract, transform, load)
│   ├── config.py     # koneksi database & pengaturan
│   ├── bps_inflasi.py
│   └── bapanas.py
├── scripts/          # script eksplorasi data
├── sql/              # query analisis
├── docs/             # grafik & halaman interaktif (GitHub Pages)
├── buat_grafik.py    # membuat grafik dari mart dbt
├── run_pipeline.py   # menjalankan pipeline tanpa Airflow
└── docker-compose.yml
```

## Cara menjalankan
1. Buat virtual environment dan install dependencies:
   ```
   py -V:3.14 -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Buat file `.env`:
   ```
   API_KEY=key_bps_kamu
   POSTGRES_USER=de_user
   POSTGRES_PASSWORD=password_kamu
   POSTGRES_DB=pangan
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5433
   ```
   API key BPS bisa didapat di webapi.bps.go.id/developer.
3. Unduh dataset "Rata-rata Harga Pangan Bulanan Tingkat Konsumen Provinsi" dari data.go.id, lalu simpan sebagai `data/raw/bapanas/harga_konsumen_provinsi_2021_2026.csv`.
4. Jalankan PostgreSQL dan Airflow:
   ```
   docker compose up -d
   docker exec pangan_postgres psql -U de_user -d pangan -c "CREATE DATABASE airflow;"
   ```
   Perintah kedua hanya perlu dijalankan sekali.
5. Buka Airflow di http://localhost:8080, aktifkan DAG `pipeline_pangan`, lalu klik Trigger.

   Atau, tanpa Airflow:
   ```
   python run_pipeline.py
   dotenv run -- dbt build --project-dir dbt --profiles-dir dbt
   python buat_grafik.py
   ```

## Catatan teknis
- PostgreSQL berjalan di Docker pada port 5433, karena port 5432 sudah dipakai PostgreSQL lokal di Windows.
- Airflow berjalan dalam mode standalone dengan LocalExecutor agar ringan (laptop 12 GB RAM). Metadata Airflow disimpan di database `airflow` pada PostgreSQL yang sama.
- Data BPS diambil otomatis lewat API. Data Bapanas masih perlu diunduh manual dari data.go.id karena belum tersedia API publik; Airflow memuat ulang file CSV terbaru di `data/raw/bapanas/`.
- Load memakai `TRUNCATE` + insert (bukan `DROP TABLE`), karena view dbt bergantung pada tabel di schema `raw`.