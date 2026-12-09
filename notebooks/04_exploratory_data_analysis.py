
import duckdb
import polars as pl
import os

# ==========================================
# 1. KONFIGURASI
# ==========================================

DATA_PATH = "data/processed/yellow_taxi_2024_clean.parquet"

os.makedirs("output/eda", exist_ok=True)

con = duckdb.connect("output/taxi_analytics.duckdb")

print("=" * 55)
print("EXPLORATORY DATA ANALYSIS - NYC YELLOW TAXI 2024")
print("=" * 55)

# ==========================================
# 2. RINGKASAN DATASET
# ==========================================

summary = con.sql(f"""
SELECT
    COUNT(*) AS total_trips,
    ROUND(AVG(trip_distance), 2) AS avg_distance,
    ROUND(AVG(fare_amount), 2) AS avg_fare,
    ROUND(AVG(total_amount), 2) AS avg_total_amount,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(AVG(
        EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) / 60
    ), 2) AS avg_duration_minutes
FROM read_parquet('{DATA_PATH}')
""").pl()

summary.write_csv("output/eda/dataset_summary.csv")

print("\n1. RINGKASAN DATASET")
print(summary)

# ==========================================
# 3. PERJALANAN PER BULAN
# ==========================================

monthly = con.sql(f"""
SELECT
    STRFTIME(tpep_pickup_datetime, '%Y-%m') AS month,
    COUNT(*) AS total_trips,
    ROUND(AVG(trip_distance), 2) AS avg_distance,
    ROUND(AVG(total_amount), 2) AS avg_payment,
    ROUND(SUM(total_amount), 2) AS total_revenue
FROM read_parquet('{DATA_PATH}')
GROUP BY 1
ORDER BY 1
""").pl()

monthly.write_csv("output/eda/monthly_analysis.csv")

print("\n2. ANALISIS PER BULAN")
print(monthly)

# ==========================================
# 4. PERJALANAN PER JAM
# ==========================================

hourly = con.sql(f"""
SELECT
    EXTRACT(HOUR FROM tpep_pickup_datetime) AS pickup_hour,
    COUNT(*) AS total_trips,
    ROUND(AVG(total_amount), 2) AS avg_payment
FROM read_parquet('{DATA_PATH}')
GROUP BY 1
ORDER BY 1
""").pl()

hourly.write_csv("output/eda/hourly_analysis.csv")

print("\n3. ANALISIS PER JAM")
print(hourly)

# ==========================================
# 5. METODE PEMBAYARAN
# ==========================================

payment = con.sql(f"""
SELECT
    payment_type,
    COUNT(*) AS total_trips,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)
        AS percentage,
    ROUND(AVG(total_amount), 2) AS avg_payment
FROM read_parquet('{DATA_PATH}')
GROUP BY payment_type
ORDER BY total_trips DESC
""").pl()

payment.write_csv("output/eda/payment_analysis.csv")

print("\n4. ANALISIS METODE PEMBAYARAN")
print(payment)

# ==========================================
# 6. DISTRIBUSI JARAK PERJALANAN
# ==========================================

distance = con.sql(f"""
SELECT
    CASE
        WHEN trip_distance <= 1 THEN '0-1 mil'
        WHEN trip_distance <= 3 THEN '1-3 mil'
        WHEN trip_distance <= 5 THEN '3-5 mil'
        WHEN trip_distance <= 10 THEN '5-10 mil'
        ELSE 'Lebih dari 10 mil'
    END AS distance_category,
    COUNT(*) AS total_trips
FROM read_parquet('{DATA_PATH}')
GROUP BY 1
ORDER BY
    CASE distance_category
        WHEN '0-1 mil' THEN 1
        WHEN '1-3 mil' THEN 2
        WHEN '3-5 mil' THEN 3
        WHEN '5-10 mil' THEN 4
        ELSE 5
    END
""").pl()

distance.write_csv("output/eda/distance_analysis.csv")

print("\n5. ANALISIS JARAK PERJALANAN")
print(distance)

# ==========================================
# 7. LOKASI PICKUP TERBANYAK
# ==========================================

pickup = con.sql(f"""
SELECT
    PULocationID AS pickup_location,
    COUNT(*) AS total_trips
FROM read_parquet('{DATA_PATH}')
GROUP BY 1
ORDER BY total_trips DESC
LIMIT 15
""").pl()

pickup.write_csv("output/eda/top_pickup_locations.csv")

print("\n6. TOP 15 LOKASI PICKUP")
print(pickup)

# ==========================================
# 8. LOKASI DROPOFF TERBANYAK
# ==========================================

dropoff = con.sql(f"""
SELECT
    DOLocationID AS dropoff_location,
    COUNT(*) AS total_trips
FROM read_parquet('{DATA_PATH}')
GROUP BY 1
ORDER BY total_trips DESC
LIMIT 15
""").pl()

dropoff.write_csv("output/eda/top_dropoff_locations.csv")

print("\n7. TOP 15 LOKASI DROPOFF")
print(dropoff)

# ==========================================
# 9. ANALISIS VENDOR
# ==========================================

vendor = con.sql(f"""
SELECT
    VendorID,
    COUNT(*) AS total_trips,
    ROUND(AVG(total_amount), 2) AS avg_payment,
    ROUND(AVG(trip_distance), 2) AS avg_distance
FROM read_parquet('{DATA_PATH}')
GROUP BY VendorID
ORDER BY total_trips DESC
""").pl()

vendor.write_csv("output/eda/vendor_analysis.csv")

print("\n8. ANALISIS VENDOR")
print(vendor)

# ==========================================
# 10. SELESAI
# ==========================================

con.close()

print("\n" + "=" * 55)
print("EDA BERHASIL DISELESAIKAN")
print("=" * 55)
print("Seluruh hasil tersimpan di folder output/eda/")
