
from pathlib import Path
import duckdb

# =========================================================
# 1. KONFIGURASI PATH
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "yellow_taxi_2024_clean.parquet"
)

OUTPUT_PATH = (
    BASE_DIR
    / "data"
    / "processed"
    / "yellow_taxi_2024_dashboard.parquet"
)

# =========================================================
# 2. VALIDASI DATASET
# =========================================================

print("=" * 60)
print("PEMBUATAN DATA AGREGASI DASHBOARD NYC YELLOW TAXI 2024")
print("=" * 60)

if not SOURCE_PATH.exists():
    raise FileNotFoundError(
        f"Dataset sumber tidak ditemukan: {SOURCE_PATH}"
    )

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

print(f"\nDataset sumber : {SOURCE_PATH}")
print(f"Output         : {OUTPUT_PATH}")

# =========================================================
# 3. PROSES AGREGASI DENGAN DUCKDB
# =========================================================

con = duckdb.connect()

try:
    source = SOURCE_PATH.as_posix()
    output = OUTPUT_PATH.as_posix()

    sql_query = f"""
        COPY (
            SELECT
                CAST(PULocationID AS VARCHAR) AS wilayah,

                CAST(tpep_pickup_datetime AS DATE) AS tanggal,

                STRFTIME(
                    tpep_pickup_datetime,
                    '%Y-%m'
                ) AS bulan,

                EXTRACT(
                    HOUR FROM tpep_pickup_datetime
                )::INTEGER AS jam,

                CASE
                    WHEN trip_distance <= 1
                        THEN '1. 0-1 mil'
                    WHEN trip_distance <= 3
                        THEN '2. 1-3 mil'
                    WHEN trip_distance <= 5
                        THEN '3. 3-5 mil'
                    WHEN trip_distance <= 10
                        THEN '4. 5-10 mil'
                    ELSE '5. Lebih dari 10 mil'
                END AS kategori_jarak,

                ROUND(
                    AVG(total_amount),
                    2
                ) AS nilai_metrik,

                CASE
                    WHEN payment_type = 1
                        THEN 'Kartu Kredit'
                    WHEN payment_type = 2
                        THEN 'Tunai'
                    WHEN payment_type = 3
                        THEN 'Tanpa Biaya'
                    WHEN payment_type = 4
                        THEN 'Sengketa'
                    WHEN payment_type = 0
                        THEN 'Kode 0'
                    ELSE 'Kategori Lain'
                END AS kategori,

                COUNT(*) AS volume,

                SUM(total_amount) AS total_pembayaran

            FROM read_parquet('{source}')

            WHERE
                PULocationID IS NOT NULL
                AND payment_type IS NOT NULL
                AND trip_distance > 0

            GROUP BY ALL

        ) TO '{output}'
        (FORMAT PARQUET, COMPRESSION ZSTD);
    """

    print("\nMemulai proses agregasi...")
    print("Mohon tunggu, proses membaca dataset 602 MB.")

    con.execute(sql_query)

    print("\nAgregasi berhasil!")

    # =====================================================
    # 4. VALIDASI HASIL
    # =====================================================

    result = con.execute(
        f"""
        SELECT
            COUNT(*) AS jumlah_baris,
            SUM(volume) AS total_perjalanan,
            SUM(total_pembayaran) AS total_pembayaran
        FROM read_parquet('{output}')
        """
    ).fetchone()

    jumlah_baris = result[0]
    total_perjalanan = result[1]
    total_pembayaran = result[2]

    ukuran_mb = OUTPUT_PATH.stat().st_size / (1024 * 1024)

    print("\n" + "=" * 60)
    print("HASIL AGREGASI DASHBOARD")
    print("=" * 60)

    print(f"Jumlah kelompok data : {jumlah_baris:,}")
    print(f"Total perjalanan     : {total_perjalanan:,}")
    print(f"Total pembayaran    : ${total_pembayaran:,.2f}")
    print(f"Ukuran file          : {ukuran_mb:.2f} MB")
    print(f"Lokasi file          : {OUTPUT_PATH}")

    print("\nProses selesai!")

finally:
    con.close()
