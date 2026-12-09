
import duckdb
import polars as pl
import os
import glob

# =====================================
# 1. PERSIAPAN FOLDER
# =====================================

os.makedirs("output", exist_ok=True)

DATA_PATH = "data/raw/yellow_tripdata_2024-*.parquet"

# =====================================
# 2. KONEKSI DUCKDB
# =====================================

con = duckdb.connect("output/taxi_analytics.duckdb")

print("Koneksi DuckDB berhasil!")

# =====================================
# 3. PERIKSA FILE DATASET
# =====================================

files = glob.glob(DATA_PATH)

print("\nJumlah file Parquet:", len(files))

if not files:
    raise FileNotFoundError("Dataset tidak ditemukan!")

# =====================================
# 4. TOTAL BARIS
# =====================================

total_result = con.sql(f"""
SELECT COUNT(*) AS total_rows
FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").fetchall()

total_rows = total_result[0][0]

print("\nTotal baris:", f"{total_rows:,}")

# =====================================
# 5. STRUKTUR KOLOM
# =====================================

columns = con.sql(f"""
DESCRIBE
SELECT *
FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").pl()

print("\nSTRUKTUR KOLOM:")
print(columns)

# =====================================
# 6. PROFILING DATA
# =====================================

summary = con.sql(f"""
SUMMARIZE
SELECT *
FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").pl()

print("\nRINGKASAN DATA:")
print(summary)

# =====================================
# 7. MISSING VALUE
# =====================================

null_summary = con.sql(f"""
SELECT
    COUNT(*) AS total_rows,

    COUNT(*) FILTER (
        WHERE tpep_pickup_datetime IS NULL
    ) AS missing_pickup,

    COUNT(*) FILTER (
        WHERE tpep_dropoff_datetime IS NULL
    ) AS missing_dropoff,

    COUNT(*) FILTER (
        WHERE trip_distance IS NULL
    ) AS missing_distance,

    COUNT(*) FILTER (
        WHERE fare_amount IS NULL
    ) AS missing_fare

FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").pl()

print("\nMISSING VALUE:")
print(null_summary)

# =====================================
# 8. SIMPAN HASIL
# =====================================

summary.write_csv("output/profiling_summary.csv")

columns.write_csv("output/column_information.csv")

null_summary.write_csv("output/missing_value_summary.csv")

# =====================================
# 9. SELESAI
# =====================================

print("\n================================")
print("PROFILING DATA BERHASIL!")
print("================================")

print("Total baris:", f"{total_rows:,}")
print("Jumlah file:", len(files))

print("\nFile berhasil disimpan:")
print("- output/profiling_summary.csv")
print("- output/column_information.csv")
print("- output/missing_value_summary.csv")

con.close()
