
import duckdb
import polars as pl
import os

# ==========================================
# 1. KONFIGURASI
# ==========================================

DATA_PATH = "data/raw/yellow_tripdata_2024-*.parquet"
OUTPUT_PATH = "data/processed/yellow_taxi_2024_clean.parquet"
DB_PATH = "output/taxi_analytics.duckdb"

os.makedirs("data/processed", exist_ok=True)
os.makedirs("output", exist_ok=True)

con = duckdb.connect(DB_PATH)

print("=" * 50)
print("PROSES DATA CLEANING NYC YELLOW TAXI 2024")
print("=" * 50)

# ==========================================
# 2. MENGHITUNG DATA AWAL
# ==========================================

total_awal = con.sql(f"""
    SELECT COUNT(*)
    FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").fetchall()[0][0]

print(f"\nJumlah data awal: {total_awal:,}")

# ==========================================
# 3. PROSES PEMBERSIHAN DATA
# ==========================================

cleaning_query = f"""
COPY (
    SELECT *
    FROM read_parquet('{DATA_PATH}', union_by_name=true)

    WHERE
        -- Hanya mengambil perjalanan tahun 2024
        EXTRACT(YEAR FROM tpep_pickup_datetime) = 2024

        -- Tanggal perjalanan harus tersedia
        AND tpep_pickup_datetime IS NOT NULL
        AND tpep_dropoff_datetime IS NOT NULL

        -- Dropoff harus setelah pickup
        AND tpep_dropoff_datetime > tpep_pickup_datetime

        -- Jarak perjalanan harus positif
        AND trip_distance > 0

        -- Tarif dasar harus positif
        AND fare_amount > 0

        -- Total pembayaran tidak boleh negatif
        AND total_amount >= 0

        -- Durasi maksimal 24 jam
        AND tpep_dropoff_datetime - tpep_pickup_datetime
            <= INTERVAL '24 hours'
)
TO '{OUTPUT_PATH}'
(FORMAT PARQUET, COMPRESSION ZSTD)
"""

print("\nSedang membersihkan data...")
con.execute(cleaning_query)

print("Data cleaning berhasil!")

# ==========================================
# 4. MENGHITUNG DATA SETELAH CLEANING
# ==========================================

total_bersih = con.sql(f"""
    SELECT COUNT(*)
    FROM read_parquet('{OUTPUT_PATH}')
""").fetchall()[0][0]

total_dihapus = total_awal - total_bersih

persentase_bersih = (total_bersih / total_awal) * 100
persentase_dihapus = (total_dihapus / total_awal) * 100

print("\nHASIL DATA CLEANING")
print("-" * 50)
print(f"Data awal       : {total_awal:,}")
print(f"Data bersih     : {total_bersih:,}")
print(f"Data tersaring  : {total_dihapus:,}")
print(f"Persentase bersih : {persentase_bersih:.2f}%")
print(f"Persentase tersaring: {persentase_dihapus:.2f}%")

# ==========================================
# 5. MEMERIKSA HASIL DENGAN POLARS
# ==========================================

print("\nMEMERIKSA DATA HASIL CLEANING")

df = pl.read_parquet(OUTPUT_PATH)

print("\nUkuran dataset:")
print(f"Baris  : {df.height:,}")
print(f"Kolom  : {df.width}")

print("\nContoh 5 baris pertama:")
print(df.head())

# ==========================================
# 6. MENYIMPAN LAPORAN CLEANING
# ==========================================


report = pl.DataFrame({
    "keterangan": [
        "Total data awal",
        "Total data bersih",
        "Total data tersaring",
        "Persentase data bersih",
        "Persentase data tersaring"
    ],
    "nilai": [
        float(total_awal),
        float(total_bersih),
        float(total_dihapus),
        round(persentase_bersih, 2),
        round(persentase_dihapus, 2)
    ]
})


report.write_csv("output/cleaning_report.csv")

con.close()

print("\n" + "=" * 50)
print("PROSES DATA CLEANING SELESAI")
print("=" * 50)
print(f"File Parquet : {OUTPUT_PATH}")
print("File laporan: output/cleaning_report.csv")
