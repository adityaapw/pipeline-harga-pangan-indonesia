# Pipeline Harga Pangan Indonesia

Project data engineering untuk mengintegrasikan data publik Indonesia dari BPS, Bapanas, dan BMKG ke dalam satu pipeline terjadwal.

## Status
- [x] Tahap 1: Ingest daftar provinsi dari BPS WebAPI
- [ ] Ingest data inflasi per provinsi (BPS)
- [ ] Simpan ke PostgreSQL (Docker)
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
2. Buat file `.env` berisi `API_KEY=key_bps_kamu` (daftar di webapi.bps.go.id/developer)
3. Jalankan `python project.py`

## Catatan kualitas data
- Daftar domain provinsi di BPS WebAPI mengembalikan 34 provinsi, belum termasuk 4 provinsi hasil pemekaran Papua.