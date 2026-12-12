# Pipeline Harga Pangan Indonesia

Project data engineering untuk mengintegrasikan data publik Indonesia dari BPS, Bapanas, dan BMKG ke dalam satu pipeline terjadwal.

## Status
- [x] Tahap 1: Ingest daftar provinsi dari BPS WebAPI
- [x] Ingest data inflasi per provinsi (BPS)
- [x] Simpan ke PostgreSQL (Docker)
- [ ] Ingest harga pangan (Bapanas)
- [ ] Ingest data cuaca (BMKG)
- [ ] Orkestrasi dengan Airflow & modeling dengan dbt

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
3. Jalankan database: `docker compose up -d`
4. Jalankan pipeline:
   ```
   python ambil_inflasi.py
   python load_inflasi.py
   ```

## Catatan teknis
- PostgreSQL berjalan di Docker pada port 5433, karena port 5432 sudah dipakai PostgreSQL lokal di Windows.

## Catatan kualitas data
- Daftar domain provinsi di BPS WebAPI mengembalikan 34 provinsi, belum termasuk 4 provinsi hasil pemekaran Papua.

## Contoh analisis
Query `sql/beras_vs_inflasi.sql` menggabungkan harga beras (Bapanas) dan inflasi (BPS) per provinsi tahun 2025.
Temuan: Papua Pegunungan memiliki harga beras premium tertinggi (~Rp27.820/kg), tetapi inflasinya tidak tertinggi.
Harga mencerminkan tingkat harga, sedangkan inflasi mencerminkan laju kenaikan.