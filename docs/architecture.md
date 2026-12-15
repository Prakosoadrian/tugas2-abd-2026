# DOKUMEN ARSITEKTUR & PITCH PROPOSAL PRODUK DATA (PHASE 1)

**Mata Kuliah:** Analisis Big Data  
**Target Check-in:** Pertemuan 10  
**Nama Tim:** Vinito Adrian Prakoso (202310370311269) & Muhammad Rayya Anugrahing G. (202310370311298)

**Topik / Judul Produk Data:**

# NYC Yellow Taxi Analytics Dashboard
### Dashboard Analitik Perjalanan Taksi Kuning New York Tahun 2024

---

## 1. Problem Statement & Sasaran Pengguna (The Pitch)

### 1.1 Latar Belakang Masalah

Transportasi merupakan salah satu aspek penting dalam aktivitas perkotaan. Kota New York memiliki aktivitas perjalanan taksi yang tinggi setiap harinya sehingga menghasilkan data transaksi dalam jumlah besar. Salah satu sumber data tersebut adalah NYC Yellow Taxi Trip Records yang dikelola oleh New York City Taxi and Limousine Commission (TLC).

Dataset NYC Yellow Taxi tahun 2024 menyimpan berbagai informasi perjalanan, seperti waktu penjemputan dan pengantaran, lokasi penjemputan, jumlah penumpang, jarak perjalanan, metode pembayaran, serta rincian biaya perjalanan.

Data tersebut memiliki potensi untuk digunakan dalam menganalisis pola aktivitas transportasi perkotaan. Namun, jumlah data yang besar, mencapai lebih dari 41 juta baris, membuat proses pengolahan dan analisis secara manual menjadi kurang efisien. Pengguna membutuhkan pendekatan pengolahan Big Data yang mampu menangani data berukuran besar sekaligus menyajikan hasil analisis secara informatif.

Berdasarkan permasalahan tersebut, dikembangkan **NYC Yellow Taxi Analytics Dashboard**, yaitu produk data berbasis web yang digunakan untuk menganalisis dan memvisualisasikan pola perjalanan taksi kuning di New York selama tahun 2024.

Produk ini memanfaatkan DuckDB sebagai mesin analitik untuk membaca dan mengagregasi data Parquet, Polars untuk transformasi dan pengolahan data, serta Streamlit dan Plotly untuk membangun dashboard visualisasi interaktif.

Untuk mendukung efisiensi penggunaan data, hasil agregasi disimpan dalam format Parquet dan dipublikasikan melalui Hugging Face Hub. Selanjutnya, aplikasi dashboard mengambil dataset agregasi tersebut untuk ditampilkan kepada pengguna melalui Streamlit Community Cloud.

### 1.2 Target Pengguna (Target Audience)

Target pengguna utama dashboard ini meliputi:

1. **Analis Transportasi:** Mengamati pola perjalanan taksi berdasarkan waktu, lokasi penjemputan, dan metode pembayaran.
2. **Pemerintah dan Pemangku Kebijakan:** Memanfaatkan informasi aktivitas transportasi sebagai salah satu bahan pendukung analisis mobilitas perkotaan.
3. **Peneliti dan Mahasiswa:** Melakukan eksplorasi data, analisis statistik, serta pembelajaran penerapan teknologi Big Data.
4. **Pelaku Industri Transportasi:** Memahami pola permintaan perjalanan, aktivitas penjemputan, dan distribusi transaksi berdasarkan periode tertentu.

### 1.3 Nilai Tambah & Wawasan Utama

Dashboard memberikan nilai tambah melalui pengolahan dataset berukuran besar menjadi informasi yang lebih ringkas dan mudah dipahami melalui visualisasi interaktif.

Wawasan yang dapat diperoleh pengguna antara lain:

- Mengetahui total perjalanan taksi selama tahun 2024.
- Mengetahui rata-rata nilai pembayaran perjalanan.
- Mengidentifikasi rata-rata pembayaran tertinggi berdasarkan kelompok analisis.
- Mengetahui jumlah lokasi penjemputan yang tercatat.
- Menganalisis tren rata-rata pembayaran dan volume perjalanan berdasarkan tanggal.
- Membandingkan komposisi metode pembayaran penumpang.
- Mengamati distribusi nilai pembayaran dan kemungkinan pencilan.
- Mengidentifikasi jam penjemputan dengan aktivitas tertinggi.
- Menganalisis distribusi perjalanan berdasarkan kategori jarak.
- Membandingkan jumlah perjalanan dan total pembayaran setiap bulan.

---

## 2. Sumber Dataset & Skala Data

Dataset yang digunakan dalam proyek ini berasal dari sumber resmi NYC Taxi and Limousine Commission (TLC).

**Sumber dataset:**  
https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

| Parameter | Keterangan |
|---|---|
| Nama Dataset | NYC Yellow Taxi Trip Records |
| Sumber Data | New York City Taxi and Limousine Commission (TLC) |
| Periode Data | Januari–Desember 2024 |
| Jumlah File Awal | 12 file Parquet bulanan |
| Format Data Awal | Parquet |
| Jumlah Data Awal | 41.169.720 baris |
| Jumlah Data Setelah Cleaning | 39.704.089 baris |
| Jumlah Data Tersaring | 1.465.631 baris |
| Persentase Data Bersih | 96,44% |
| Persentase Data Tersaring | 3,56% |
| Jumlah Kolom Dataset Bersih | 19 kolom |
| Ukuran Dataset Bersih | Sekitar 602 MB |
| Ukuran Dataset Agregasi Dashboard | Sekitar 42,2 MB |
| Penyimpanan Dataset | Hugging Face Hub |

### 2.1 Struktur Data

Dataset awal memiliki berbagai atribut yang berkaitan dengan transaksi perjalanan taksi, antara lain:

- `VendorID`: Identitas penyedia layanan taksi.
- `tpep_pickup_datetime`: Waktu penjemputan penumpang.
- `tpep_dropoff_datetime`: Waktu pengantaran penumpang.
- `passenger_count`: Jumlah penumpang.
- `trip_distance`: Jarak perjalanan.
- `PULocationID`: Identitas lokasi penjemputan.
- `DOLocationID`: Identitas lokasi pengantaran.
- `payment_type`: Kode metode pembayaran.
- `fare_amount`: Biaya dasar perjalanan.
- `tip_amount`: Jumlah tip.
- `total_amount`: Total biaya perjalanan.

Selain atribut tersebut, terdapat kolom lain yang berkaitan dengan biaya tambahan dan informasi transaksi.

### 2.2 Hasil Pengolahan Dataset

Proses pengolahan menghasilkan dua dataset utama:

1. **Dataset Bersih:** `yellow_taxi_2024_clean.parquet`

   Dataset ini merupakan hasil preprocessing dari data awal. Jumlah data berkurang dari 41.169.720 menjadi 39.704.089 baris setelah dilakukan proses pembersihan dan penyaringan data.

2. **Dataset Agregasi Dashboard:** `yellow_taxi_2024_dashboard.parquet`

   Dataset ini merupakan hasil pengelompokan dan perhitungan menggunakan DuckDB yang digunakan sebagai sumber data utama dashboard. Ukurannya sekitar 42,2 MB sehingga lebih ringan untuk digunakan dalam aplikasi web.

---

## 3. Diagram Arsitektur Data & Aliran Informasi

Arsitektur sistem dirancang melalui beberapa tahapan, mulai dari pengumpulan dataset mentah, preprocessing, agregasi, penyimpanan dataset, hingga penyajian dashboard kepada pengguna.

### 3.1 Alur Arsitektur

```text
┌──────────────────────────────────────────┐
│              DATA SOURCE                 │
│                                          │
│       NYC Yellow Taxi Trip Records       │
│               Tahun 2024                │
│                                          │
│         12 File Parquet Bulanan          │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│           DATA PROFILING                 │
│                                          │
│  - Pemeriksaan struktur kolom            │
│  - Pemeriksaan tipe data                  │
│  - Pemeriksaan nilai kosong              │
│  - Analisis kualitas data                │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│           DATA CLEANING                  │
│                                          │
│  - Validasi waktu perjalanan             │
│  - Penyaringan nilai tidak valid         │
│  - Pemeriksaan jarak perjalanan          │
│  - Validasi nilai pembayaran            │
│                                          │
│  Hasil: 39.704.089 baris                 │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          PROCESSED DATA                  │
│                                          │
│     yellow_taxi_2024_clean.parquet       │
│                                          │
│            Ukuran ±602 MB                │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          DUCKDB ANALYTICS ENGINE         │
│                                          │
│  - Membaca file Parquet                  │
│  - Agregasi data perjalanan              │
│  - Pengelompokan lokasi pickup           │
│  - Agregasi berdasarkan tanggal          │
│  - Agregasi berdasarkan bulan dan jam    │
│  - Pengelompokan kategori jarak          │
│  - Perhitungan volume dan pembayaran     │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│        DASHBOARD AGGREGATED DATA         │
│                                          │
│    yellow_taxi_2024_dashboard.parquet    │
│                                          │
│             Ukuran ±42,2 MB              │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          HUGGING FACE HUB                │
│                                          │
│  Repository Dataset Publik               │
│  Prakosoadrian/nyc-yellow-taxi-2024      │
│                                          │
│  - Dataset bersih                        │
│  - Dataset agregasi dashboard            │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│           STREAMLIT APPLICATION          │
│                                          │
│  - Mengunduh dataset agregasi            │
│  - Membaca Parquet menggunakan Polars   │
│  - Filtering data                        │
│  - Transformasi hasil analisis           │
│  - Caching menggunakan Streamlit        │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│       INTERACTIVE DASHBOARD              │
│                                          │
│  - KPI Cards                             │
│  - Analisis Temporal                     │
│  - Distribusi Pembayaran                 │
│  - Analisis Jam Sibuk                    │
│  - Kategori Jarak                        │
│  - Tabel Data                            │
│                                          │
│         Streamlit + Plotly               │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│              DEPLOYMENT                  │
│                                          │
│       Streamlit Community Cloud          │
│                                          │
│      Dashboard dapat diakses online      │
└──────────────────────────────────────────┘
```

### 3.2 Penjelasan Aliran Data

1. **Data Source:** Mengambil dataset NYC Yellow Taxi tahun 2024 yang terdiri dari 12 file Parquet bulanan.
2. **Data Profiling:** Memeriksa struktur, tipe data, dan kualitas dataset sebelum proses pembersihan.
3. **Data Cleaning:** Melakukan validasi dan penyaringan data untuk menghasilkan dataset yang lebih konsisten.
4. **Processed Data:** Menyimpan hasil pembersihan ke dalam file Parquet.
5. **DuckDB Analytics Engine:** Membaca dataset bersih dan menjalankan kueri SQL untuk menghasilkan agregasi analitik.
6. **Dashboard Aggregated Data:** Menyimpan hasil agregasi dalam file Parquet yang berukuran lebih kecil.
7. **Hugging Face Hub:** Menjadi tempat penyimpanan dataset agar dapat diakses oleh aplikasi dashboard.
8. **Streamlit Application:** Mengunduh dataset agregasi dan mengolahnya menggunakan Polars.
9. **Interactive Dashboard:** Menampilkan hasil analisis melalui visualisasi Plotly dan komponen interaktif Streamlit.
10. **Deployment:** Menyediakan akses dashboard melalui Streamlit Community Cloud.

---

## 4. Rencana Pemrosesan Data & Strategi Caching

### 4.1 Peran DuckDB (SQL Analytics Engine)

DuckDB digunakan sebagai mesin analitik untuk membaca, memproses, dan mengagregasi dataset NYC Yellow Taxi tahun 2024.

DuckDB dipilih karena mendukung pembacaan file Parquet secara langsung serta memungkinkan proses analisis menggunakan SQL tanpa harus memuat seluruh dataset ke dalam database server terpisah.

**Lokasi dataset yang digunakan dalam proses agregasi:**

`data/processed/yellow_taxi_2024_clean.parquet`

**Operasi analitik yang dilakukan menggunakan DuckDB:**

1. Membaca dataset hasil preprocessing menggunakan fungsi `read_parquet()`.
2. Mengelompokkan data berdasarkan lokasi penjemputan (`PULocationID`).
3. Mengelompokkan perjalanan berdasarkan tanggal.
4. Mengelompokkan data berdasarkan bulan dan jam penjemputan.
5. Mengelompokkan perjalanan berdasarkan kategori jarak.
6. Mengelompokkan transaksi berdasarkan metode pembayaran.
7. Menghitung jumlah perjalanan menggunakan `COUNT(*)`.
8. Menghitung rata-rata pembayaran menggunakan `AVG(total_amount)`.
9. Menghitung total pembayaran menggunakan `SUM(total_amount)`.

Hasil agregasi kemudian disimpan ke dalam file `yellow_taxi_2024_dashboard.parquet` untuk digunakan sebagai sumber data dashboard.

### 4.2 Peran Polars (Data Transformation)

Polars digunakan untuk membaca dan mengolah dataset agregasi yang telah dihasilkan oleh DuckDB.

Polars dipilih karena menyediakan operasi DataFrame yang efisien untuk proses filtering, grouping, transformasi, serta pengolahan data sebelum ditampilkan pada visualisasi.

Operasi yang diterapkan meliputi:

1. **Data Loading:** Membaca dataset agregasi Parquet menggunakan `pl.read_parquet()`.
2. **Filtering Data:** Menyaring data berdasarkan lokasi penjemputan, kategori pembayaran, dan rentang tanggal yang dipilih pengguna.
3. **Grouping dan Aggregation:** Mengelompokkan hasil analisis berdasarkan tanggal, bulan, jam, serta kategori tertentu.
4. **Moving Average:** Menghitung rata-rata bergerak selama tujuh hari untuk membantu mengamati perubahan tren rata-rata pembayaran.
5. **Statistical Analysis:** Mengolah nilai rata-rata, jumlah perjalanan, total pembayaran, dan ringkasan statistik lainnya.
6. **Data Preparation:** Menyiapkan hasil transformasi agar dapat digunakan oleh Plotly untuk membangun grafik.

### 4.3 Strategi Optimasi Memori & Caching Streamlit

Optimasi memori menjadi salah satu perhatian utama karena dataset awal terdiri dari lebih dari 41 juta baris dan memiliki ukuran ratusan megabyte.

Strategi optimasi yang diterapkan dalam proyek ini meliputi:

1. **Parquet Storage:** Menggunakan format Parquet untuk menyimpan data mentah hasil pengolahan dan dataset agregasi.
2. **Pre-Aggregation:** Melakukan agregasi menggunakan DuckDB sebelum data digunakan oleh dashboard sehingga aplikasi tidak perlu memproses seluruh 39,7 juta baris setiap kali dibuka.
3. **Dataset Distribution:** Menyimpan dataset agregasi pada Hugging Face Hub agar aplikasi dapat mengambil data tanpa memasukkan file Parquet berukuran besar ke dalam repository GitHub.
4. **Streamlit Caching:** Menggunakan dekorator `@st.cache_data` pada fungsi `load_and_aggregate_data()` untuk menyimpan hasil pemuatan dataset agar tidak selalu mengunduh dan membaca ulang data selama cache masih berlaku.
5. **Polars DataFrame:** Menggunakan Polars untuk pengolahan data agregasi sebelum ditampilkan pada dashboard.
6. **Efficient Data Loading:** Hanya menggunakan dataset agregasi yang diperlukan untuk kebutuhan visualisasi sehingga beban pemrosesan aplikasi lebih ringan.

**Target optimasi deployment:**

Aplikasi dirancang agar dapat berjalan pada lingkungan Streamlit Community Cloud dengan penggunaan sumber daya yang lebih efisien. Strategi pre-aggregation, penyimpanan Parquet, dan caching diharapkan dapat mengurangi beban pemrosesan serta mempercepat waktu pemuatan dashboard.

---

## 5. Rencana Tampilan Dashboard (Wireframe & Fitur UI)

Dashboard dikembangkan menggunakan Streamlit sebagai framework aplikasi web dan Plotly sebagai library visualisasi data.

### 5.1 Header & Key Metrics KPI

Dashboard memiliki empat kartu metrik utama yang digunakan untuk memberikan gambaran umum aktivitas perjalanan:

1. **Total Perjalanan:** Jumlah keseluruhan perjalanan berdasarkan filter yang diterapkan.
2. **Rata-rata Pembayaran:** Nilai rata-rata pembayaran perjalanan.
3. **Rata-rata Tertinggi per Kelompok:** Nilai rata-rata tertinggi dari kelompok analisis yang digunakan.
4. **Lokasi Pickup Aktif:** Jumlah lokasi penjemputan yang tercatat dalam hasil analisis.

### 5.2 Filter Interaktif (Sidebar)

Pengguna dapat melakukan penyaringan data melalui sidebar yang terdiri dari:

- Filter lokasi pickup.
- Filter kategori metode pembayaran.
- Filter rentang tanggal menggunakan date picker.

Filter tersebut digunakan untuk menyesuaikan data yang ditampilkan pada KPI, tabel, dan visualisasi dashboard.

### 5.3 Panel Visualisasi Utama

Dashboard memiliki empat tab utama.

**Tab 1 — Analisis Temporal**

Menyediakan analisis perubahan aktivitas perjalanan berdasarkan waktu, meliputi:

- Line chart rata-rata pembayaran harian.
- Moving average selama tujuh hari.
- Bar chart volume perjalanan harian.
- Pengamatan tren berdasarkan tanggal.

**Tab 2 — Distribusi & Komposisi**

Menyediakan analisis distribusi dan komposisi pembayaran, meliputi:

- Pie chart komposisi metode pembayaran.
- Bar chart total pembayaran berdasarkan kategori metode pembayaran.
- Box plot untuk melihat distribusi nilai pembayaran dan pencilan.

**Tab 3 — Tabel Data**

Menyediakan tampilan data hasil agregasi dan penyaringan, meliputi:

- Tabel cuplikan maksimal 100 baris.
- Data yang mengikuti filter pengguna.
- Fitur download hasil analisis dalam format CSV.

**Tab 4 — Jam Sibuk & Jarak**

Menyediakan analisis pola perjalanan berdasarkan jam dan kategori jarak, meliputi:

- Analisis jam penjemputan tersibuk.
- Distribusi kategori jarak perjalanan.
- Grafik jumlah perjalanan per bulan.
- Grafik total pembayaran per bulan.
- Tabel ringkasan bulanan.

### 5.4 Teknologi Visualisasi

Visualisasi data dikembangkan menggunakan Plotly karena mendukung grafik interaktif yang memungkinkan pengguna melihat informasi lebih detail melalui interaksi pada grafik.

Komponen visualisasi yang digunakan meliputi:

- KPI Cards.
- Line Chart.
- Bar Chart.
- Pie Chart.
- Box Plot.
- Tabel Data Interaktif.

---

## 6. Pembagian Tugas & Tanggung Jawab Anggota Tim

Proyek Big Data Analysis ini dikerjakan oleh dua anggota kelompok dengan pembagian tanggung jawab sebagai berikut.

| No. | Nama Anggota | NIM | Tanggung Jawab |
|---|---|---|---|
| 1 | Vinito Adrian Prakoso | 202310370311269 | **Data Engineer & Data Analyst:** Mengunduh dan mengelola dataset NYC Yellow Taxi, melakukan data profiling dan preprocessing, menyiapkan dataset Parquet, melakukan eksplorasi data, menyusun query analisis menggunakan DuckDB, melakukan transformasi menggunakan Polars, serta mengelola penyimpanan dataset di Hugging Face Hub. |
| 2 | Muhammad Rayya Anugrahing G. | 202310370311298 | **Dashboard Developer & Documentation:** Mengembangkan dashboard interaktif menggunakan Streamlit dan Plotly, mengintegrasikan dataset agregasi, mengelola repository GitHub, menyusun dokumentasi proyek, serta menyiapkan Docker dan deployment aplikasi ke Streamlit Community Cloud. |

Kedua anggota bekerja sama dalam proses perencanaan, pengujian aplikasi, evaluasi hasil analisis, pengembangan fitur, serta penyelesaian dokumentasi proyek.

---

## 7. Teknologi dan Tools yang Digunakan

Teknologi yang digunakan dalam pengembangan proyek NYC Yellow Taxi Analytics Dashboard meliputi:

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman utama |
| DuckDB | Pemrosesan SQL dan agregasi dataset |
| Polars | Transformasi dan pengolahan DataFrame |
| Streamlit | Pengembangan aplikasi dashboard web |
| Plotly | Visualisasi data interaktif |
| Parquet | Format penyimpanan dataset |
| Hugging Face Hub | Penyimpanan dan distribusi dataset |
| Git & GitHub | Version control dan pengelolaan source code |
| Streamlit Community Cloud | Deployment dashboard secara online |
| Docker | Containerization dan pengujian lingkungan aplikasi |
| Visual Studio Code | Lingkungan pengembangan aplikasi |

---

## 8. Target Luaran Proyek

Luaran yang ditargetkan dari pengembangan proyek ini meliputi:

1. Dataset NYC Yellow Taxi tahun 2024 yang telah melalui proses profiling dan cleaning.
2. Dataset hasil agregasi dalam format Parquet yang lebih ringan untuk kebutuhan dashboard.
3. Dashboard anal