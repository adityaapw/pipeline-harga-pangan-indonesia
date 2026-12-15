# Pipeline Harga Pangan Indonesia

Pipeline data yang mengintegrasikan data publik dari **BPS** (inflasi) dan **Badan Pangan Nasional** (harga pangan) ke dalam satu database PostgreSQL, sehingga harga pangan dan inflasi di 38 provinsi bisa dianalisis bersama.

**Tech stack:** Python · PostgreSQL · Docker · SQL · Git
**Data:** 36.000+ baris harga pangan (27 komoditas, 2021–2026) dan 1.300+ baris inflasi bulanan

## Masalah yang diselesaikan
Data harga pangan dan inflasi tersebar di instansi berbeda, dengan format dan penamaan yang tidak konsisten.
Project ini mengotomatiskan pengambilan, pembersihan, dan penyatuan data tersebut.

## Arsitektur
```mermaid
flowchart LR
    A[BPS WebAPI] -->|Python + retry| C[Data mentah CSV/JSON]
    B[Bapanas - data.go.id] -->|CSV| C
    C -->|Transform: pembersihan| D[(PostgreSQL di Docker)]
    D -->|SQL| E[Analisis]
```

## Yang dikerjakan
- **Extract:** mengambil data dari BPS WebAPI dengan pagination dan penanganan rate limit (retry with backoff)
- **Transform:** membersihkan format harga ("Rp12,072" → 12072), nilai kosong, spasi berlebih, dan 77 variasi nama provinsi menjadi 38
- **Integrasi:** menyatukan dua sumber lewat kode provinsi (kode Bapanas × 100 = kode BPS)
- **Load:** menyimpan ke PostgreSQL yang berjalan di Docker

## Contoh hasil
Query [`sql/beras_vs_inflasi.sql`](sql/beras_vs_inflasi.sql) menggabungkan harga beras premium (Bapanas) dan inflasi (BPS) per provinsi tahun 2025. Grafik di bawah dibuat dengan [`buat_grafik.py`](buat_grafik.py) langsung dari database.

![Harga beras vs inflasi per provinsi](docs/hasil_beras_vs_inflasi.png)
👉 [Lihat grafik interaktif](https://adityaapw.github.io/pipeline-harga-pangan-indonesia/) (arahkan kursor ke titik untuk melihat nama provinsi)

Papua Pegunungan memiliki harga beras premium tertinggi (~Rp27.820/kg), tetapi inflasinya tidak tertinggi.
Harga mencerminkan tingkat harga, sedangkan inflasi mencerminkan laju kenaikan.

## Catatan kualitas data
- 1.210 dari 36.348 baris harga (3,3%) tidak memiliki nilai (465 bertanda "-", 745 sel kosong), disimpan sebagai NULL.
- Nama provinsi di data Bapanas tidak konsisten (77 variasi untuk 38 provinsi), sehingga data digabung memakai kode provinsi.
- Sebagian nama bulan di data Bapanas mengandung spasi berlebih, dibersihkan sebelum diproses.
- Daftar domain provinsi di BPS WebAPI hanya memuat 34 provinsi (belum termasuk 4 provinsi hasil pemekaran Papua), sedangkan data inflasinya sudah mencakup 38 provinsi.

## Roadmap
- [x] Ingest data inflasi per provinsi (BPS WebAPI)
- [x] Ingest harga pangan per provinsi (Bapanas)
- [x] Simpan dan integrasikan di PostgreSQL (Docker)
- [ ] Orkestrasi otomatis dengan Airflow
- [ ] Data cuaca (BMKG)
- [ ] Data modeling dengan dbt

## Struktur folder
```
├── src/              # kode pipeline (extract, transform, load)
│   ├── config.py     # koneksi database & pengaturan
│   ├── bps_inflasi.py
│   └── bapanas.py
├── scripts/          # script eksplorasi data
├── sql/              # query analisis
├── docs/             # grafik & halaman interaktif
├── run_pipeline.py   # menjalankan seluruh pipeline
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
   ```
   API key BPS bisa didapat di webapi.bps.go.id/developer.
3. Unduh dataset "Rata-rata Harga Pangan Bulanan Tingkat Konsumen Provinsi" dari data.go.id, lalu simpan sebagai `data/raw/bapanas/harga_konsumen_provinsi_2021_2026.csv`.
4. Jalankan database: `docker compose up -d`
5. Jalankan pipeline:
   ```
   python run_pipeline.py
   ```

## Catatan teknis
- PostgreSQL berjalan di Docker pada port 5433, karena port 5432 sudah dipakai PostgreSQL lokal di Windows.