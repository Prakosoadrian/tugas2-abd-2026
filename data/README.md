# Panduan Dataset — Tugas 2 (Data Product)

Folder ini digunakan untuk menyimpan dan mengelola dataset NYC Yellow Taxi Trip Records tahun 2024 yang digunakan dalam pembangunan produk data berupa dashboard analitik interaktif.

> **PENTING:** Jangan pernah melakukan `git commit` atau `git push` file dataset berukuran besar (>100 MB) secara langsung ke repository GitHub. File dataset mentah dan hasil pemrosesan berukuran besar harus diabaikan melalui `.gitignore`. Dataset disimpan di Hugging Face Hub dan diakses oleh aplikasi Streamlit.

---

## Informasi Dataset Kelompok

- **Nama Dataset:** NYC Yellow Taxi Trip Records 2024
- **Sumber Data:** NYC Taxi and Limousine Commission (TLC)
- **URL Sumber Resmi:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- **Format File:** Parquet
- **Periode Data:** Januari–Desember 2024
- **Jumlah File Mentah:** 12 file Parquet (satu file untuk setiap bulan).
- **Ukuran File Mentah:** Sekitar 600–770 MB secara keseluruhan (bergantung pada ukuran masing-masing file).
- **Jumlah Baris Data Mentah:** 41.169.720 baris.
- **Jumlah Baris Setelah Cleaning:** 39.704.089 baris.
- **Jumlah Baris Data Dashboard:** 5.427.243 baris.
- **Ukuran Dataset Bersih:** Sekitar 602 MB.
- **Ukuran Dataset Dashboard:** Sekitar 42,2 MB.

### Deskripsi Dataset

NYC Yellow Taxi Trip Records merupakan dataset perjalanan taksi kuning di New York City yang diterbitkan oleh Taxi and Limousine Commission (TLC).

Dataset ini berisi informasi perjalanan taksi, seperti waktu penjemputan dan pengantaran penumpang, jarak perjalanan, jumlah penumpang, tarif perjalanan, biaya tambahan, metode pembayaran, serta lokasi penjemputan dan pengantaran.

Dataset digunakan untuk melakukan analisis pola perjalanan, volume perjalanan, distribusi aktivitas berdasarkan waktu, kategori jarak, wilayah, dan informasi pembayaran selama tahun 2024.

---

## Instruksi Pengunduhan & Penyiapan Data

Dataset mentah diunduh dari sumber resmi NYC TLC dalam format Parquet.

### 1. Pengunduhan Dataset Mentah

Gunakan Python untuk mengunduh 12 file dataset bulanan secara otomatis.

Simpan kode berikut sebagai `src/download_data.py`.

```python
import os
import requests

# Folder penyimpanan dataset mentah
os.makedirs("data/raw", exist_ok=True)

# URL sumber dataset NYC TLC
BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"

# Mengunduh dataset Januari sampai Desember 2024
for bulan in range(1, 13):

    nama_file = f"yellow_tripdata_2024-{bulan:02d}.parquet"

    url = f"{BASE_URL}/{nama_file}"

    lokasi_simpan = os.path.join(
        "data/raw",
        nama_file
    )

    print(f"Mengunduh: {nama_file}")

    response = requests.get(
        url,
        stream=True,
        timeout=120
    )

    response.raise_for_status()

    with open(lokasi_simpan, "wb") as file:

        for chunk in response.iter_content(
            chunk_size=1024 * 1024
        ):

            if chunk:
                file.write(chunk)

    print(f"Berhasil disimpan: {lokasi_simpan}")

print("Semua dataset tahun 2024 berhasil diunduh!")
```

Jalankan perintah:

```bash
python src/download_data.py
```

### 2. Proses Data Profiling

Data profiling dilakukan untuk mengetahui struktur dataset, tipe data, jumlah baris, informasi kolom, dan nilai yang hilang.

```bash
python notebooks/01_data_profiling.py
```

### 3. Proses Data Quality

Data quality dilakukan untuk mengidentifikasi data yang tidak valid, seperti jarak perjalanan negatif, tarif tidak valid, nilai kosong, serta durasi perjalanan yang tidak wajar.

```bash
python notebooks/02_data_quality.py
```

### 4. Proses Data Cleaning

Data cleaning dilakukan untuk menyaring data yang tidak memenuhi kriteria kualitas yang telah ditentukan.

```bash
python notebooks/03_data_cleaning.py
```

Hasil dataset bersih disimpan dalam:

```text
data/processed/yellow_taxi_2024_clean.parquet
```

### 5. Proses Exploratory Data Analysis (EDA)

EDA dilakukan untuk menganalisis pola perjalanan berdasarkan waktu, pembayaran, jarak, lokasi penjemputan, lokasi pengantaran, dan vendor.

```bash
python notebooks/04_exploratory_data_analysis.py
```

### 6. Proses Agregasi Data Dashboard

Dataset bersih kemudian diolah menggunakan DuckDB dan Polars untuk menghasilkan data agregasi yang lebih ringan dan sesuai dengan kebutuhan visualisasi dashboard.

Hasilnya disimpan dalam:

```text
data/processed/yellow_taxi_2024_dashboard.parquet
```

### 7. Penyimpanan Dataset ke Hugging Face Hub

Dataset dashboard disimpan pada repository Hugging Face agar dapat diakses oleh aplikasi Streamlit tanpa harus mengunggah file besar ke GitHub.

Repository Dataset:

https://huggingface.co/datasets/Prakosoadrian/nyc-yellow-taxi-2024

File yang disimpan:

- `yellow_taxi_2024_clean.parquet`
- `yellow_taxi_2024_dashboard.parquet`

Aplikasi Streamlit mengambil dataset dashboard secara otomatis menggunakan `hf_hub_download()` dari library Hugging Face Hub.

---

## Skema Struktur Kolom Data

Dataset dashboard hasil agregasi memiliki 9 kolom utama sebagai berikut:

| Nama Kolom | Tipe Data | Deskripsi Makna Bisnis |
|---|---|---|
| `wilayah` | String | Identitas wilayah atau zona yang digunakan dalam pengelompokan data perjalanan. |
| `tanggal` | Date | Tanggal perjalanan untuk analisis tren harian. |
| `bulan` | String | Informasi bulan perjalanan selama tahun 2024. |
| `jam` | Int32 | Jam perjalanan untuk menganalisis aktivitas berdasarkan waktu. |
| `kategori_jarak` | String | Pengelompokan perjalanan berdasarkan kategori jarak. |
| `nilai_metrik` | Float64 | Nilai numerik hasil agregasi yang digunakan dalam analisis dan visualisasi. |
| `kategori` | String | Kategori data berdasarkan dimensi pengelompokan yang digunakan dalam proses agregasi. |
| `volume` | Int64 | Jumlah perjalanan atau volume observasi pada kelompok data terkait. |
| `total_pembayaran` | Float64 | Akumulasi nilai pembayaran pada kelompok data terkait. |

**Catatan:** Skema di atas merupakan struktur dataset dashboard hasil agregasi, bukan seluruh kolom dataset mentah NYC TLC. Makna spesifik `kategori` dan `nilai_metrik` mengikuti aturan pengelompokan yang diterapkan dalam script agregasi.

---

## Struktur Folder Dataset

```text
tugas2-abd-2026/
│
├── data/
│   ├── raw/
│   │   ├── yellow_tripdata_2024-01.parquet
│   │   ├── yellow_tripdata_2024-02.parquet
│   │   ├── yellow_tripdata_2024-03.parquet
│   │   ├── ...
│   │   └── yellow_tripdata_2024-12.parquet
│   │
│   └── processed/
│       ├── yellow_taxi_2024_clean.parquet
│       └── yellow_taxi_2024_dashboard.parquet
│
├── notebooks/
│   ├── 01_data_profiling.py
│   ├── 02_data_quality.py
│   ├── 03_data_cleaning.py
│   └── 04_exploratory_data_analysis.py
│
├── src/
│   └── download_data.py
│
├── output/
│   ├── profiling_summary.csv
│   ├── column_information.csv
│   ├── missing_value_summary.csv
│   ├── data_quality_report.csv
│   ├── monthly_summary.csv
│   ├── hourly_summary.csv
│   └── eda/
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Pengelolaan Dataset dengan Git

Untuk menghindari repository GitHub menjadi terlalu besar, tambahkan aturan berikut ke dalam `.gitignore`.

```gitignore
# Dataset mentah
data/raw/

# Dataset hasil pemrosesan
data/processed/*.parquet

# Database DuckDB
output/*.duckdb

# Cache Python
__pycache__/
*.pyc

# Virtual environment
.venv/
venv/
```

Dengan demikian, file dataset berukuran besar tidak ikut diunggah ke GitHub.

---

## Teknologi yang Digunakan

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman utama untuk pengolahan data. |
| DuckDB | Query dan analisis dataset Parquet menggunakan SQL. |
| Polars | Pemrosesan dan manipulasi data berukuran besar. |
| Parquet | Format penyimpanan dataset yang efisien. |
| Plotly | Pembuatan visualisasi data interaktif. |
| Streamlit | Pengembangan dashboard analitik interaktif. |
| Hugging Face Hub | Penyimpanan dan distribusi dataset dashboard. |
| GitHub | Pengelolaan kode sumber dan dokumentasi proyek. |
| Streamlit Community Cloud | Deployment dashboard agar dapat diakses secara online. |

---

## Hasil Akhir

Dataset NYC Yellow Taxi 2024 berhasil melalui tahapan pengunduhan, profiling, data quality, data cleaning, dan exploratory data analysis.

Dari total **41.169.720 baris data mentah**, sebanyak **39.704.089 baris** berhasil dipertahankan setelah proses cleaning, sedangkan **1.465.631 baris** disaring berdasarkan kriteria pembersihan data.

Data selanjutnya diolah menjadi dataset agregasi berisi **5.427.243 baris** yang digunakan sebagai sumber data dashboard analitik interaktif.

Dashboard dikembangkan menggunakan Streamlit dan Plotly, sedangkan dataset dashboard disimpan di Hugging Face Hub agar dapat diakses secara online tanpa membebani repository GitHub dengan file berukuran besar.
