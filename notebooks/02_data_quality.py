
import duckdb
import polars as pl
import os

# =====================================
# 1. PERSIAPAN
# =====================================

os.makedirs("output", exist_ok=True)

DATA_PATH = "data/raw/yellow_tripdata_2024-*.parquet"

con = duckdb.connect("output/taxi_analytics.duckdb")

print("====================================")
print("ANALISIS KUALITAS DATA NYC TAXI")
print("====================================")

# =====================================
# 2. PEMERIKSAAN KUALITAS DATA
# =====================================

quality = con.sql(f"""
SELECT

    COUNT(*) AS total_data,

    COUNT(*) FILTER (
        WHERE trip_distance <= 0
    ) AS invalid_distance,

    COUNT(*) FILTER (
        WHERE trip_distance < 0
    ) AS negative_distance,

    COUNT(*) FILTER (
        WHERE fare_amount <= 0
    ) AS invalid_fare,

    COUNT(*) FILTER (
        WHERE fare_amount < 0
    ) AS negative_fare,

    COUNT(*) FILTER (
        WHERE total_amount < 0
    ) AS negative_total_amount,

    COUNT(*) FILTER (
        WHERE passenger_count <= 0
           OR passenger_count > 6
    ) AS unusual_passenger,

    COUNT(*) FILTER (
        WHERE tpep_dropoff_datetime
              <= tpep_pickup_datetime
    ) AS invalid_datetime,

    COUNT(*) FILTER (
        WHERE EXTRACT(YEAR FROM tpep_pickup_datetime) <> 2024
    ) AS outside_2024,

    COUNT(*) FILTER (
        WHERE tpep_dropoff_datetime
              - tpep_pickup_datetime > INTERVAL '24 hours'
    ) AS duration_over_24h,

    COUNT(*) FILTER (
        WHERE tpep_pickup_datetime IS NULL
           OR tpep_dropoff_datetime IS NULL
           OR trip_distance IS NULL
           OR fare_amount IS NULL
    ) AS missing_critical

FROM read_parquet('{DATA_PATH}', union_by_name=true)
""").pl()

print("\nHASIL PEMERIKSAAN KUALITAS:")
print(quality)

quality.write_csv("output/data_quality_report.csv")

# =====================================
# 3. DISTRIBUSI DATA PER BULAN
# =====================================


monthly = con.sql(f"""
SELECT
    DATE_TRUNC('month', tpep_pickup_datetime) AS month,
    COUNT(*) AS total_trips,
    ROUND(AVG(trip_distance), 2) AS avg_distance,
    ROUND(AVG(fare_amount), 2) AS avg_fare,
    ROUND(SUM(total_amount), 2) AS total_revenue
FROM read_parquet('{DATA_PATH}', union_by_name=true)
WHERE EXTRACT(YEAR FROM tpep_pickup_datetime) = 2024
GROUP BY 1
ORDER BY 1
""").pl()

monthly.write_csv("output/monthly_summary.csv")


# =====================================
# 4. DISTRIBUSI BERDASARKAN JAM
# =====================================

hourly = con.sql(f"""
SELECT
    EXTRACT(HOUR FROM tpep_pickup_datetime) AS pickup_hour,
    COUNT(*) AS total_trips

FROM read_parquet('{DATA_PATH}', union_by_name=true)

WHERE EXTRACT(YEAR FROM tpep_pickup_datetime) = 2024

GROUP BY 1
ORDER BY 1
""").pl()

print("\nDISTRIBUSI PER JAM:")
print(hourly)

hourly.write_csv("output/hourly_summary.csv")

# =====================================
# 5. SIMPAN DAN SELESAI
# =====================================

con.close()

print("\n====================================")
print("ANALISIS KUALITAS DATA SELESAI")
print("====================================")

print("File yang dihasilkan:")
print("1. output/data_quality_report.csv")
print("2. output/monthly_summary.csv")
print("3. output/hourly_summary.csv")
