# Dokumen Arsitektur & Pitch Proposal Produk Data (Phase 1)


**Mata Kuliah:** Analisis Big Data
**Target Check-in:** Pertemuan 10
**Nama Tim:** Vinito Adrian Prakoso (202310370311269) & Muhammad Rayya Anugrahing G. (202310370311298)
**Topik / Judul Produk Data:**
NYC Yellow Taxi Analytics Dashboard —
Dashboard Analitik Perjalanan Taksi Kuning New York Tahun 2024 

---

## 1. Problem Statement & Sasaran Pengguna (The Pitch)

### 1.1 Latar Belakang Masalah

Transportasi merupakan salah satu aspek penting dalam aktivitas perkotaan. New York City memiliki aktivitas perjalanan taksi yang sangat tinggi sehingga menghasilkan data transaksi dalam jumlah besar setiap harinya.

Data perjalanan NYC Yellow Taxi tahun 2024 menyimpan berbagai informasi, seperti waktu penjemputan, lokasi penjemputan, metode pembayaran, jumlah penumpang, dan total biaya perjalanan.

Namun, data mentah dalam jumlah besar sulit dianalisis secara manual. Pengguna membutuhkan sistem visualisasi interaktif untuk memahami pola perjalanan, perubahan aktivitas berdasarkan waktu, distribusi pembayaran, serta perbedaan aktivitas antarwilayah.

Oleh karena itu, dikembangkan NYC Yellow Taxi Analytics Dashboard, yaitu produk data berbasis web yang memanfaatkan DuckDB, Polars, Streamlit, dan Plotly untuk mengolah serta menyajikan informasi perjalanan taksi secara interaktif dan efisien.

### 1.2 Target Pengguna (Target Audience)

Target pengguna utama dashboard ini meliputi:

1. **Analis Transportasi:** Mengamati pola perjalanan taksi berdasarkan waktu dan lokasi.
2. **Pemerintah dan Pemangku Kebijakan:** Mendukung analisis aktivitas transportasi perkotaan.
3. **Peneliti dan Mahasiswa:** Melakukan eksplorasi data, analisis statistik, serta pembelajaran Big Data.
4. **Pelaku Industri Transportasi:** Memahami pola permintaan perjalanan dan distribusi aktivitas penjemputan.

### 1.3 Nilai Tambah & Wawasan Utama

Dashboard ini memberikan nilai tambah melalui penyajian data perjalanan dalam bentuk visualisasi yang mudah dipahami dan dapat dieksplorasi menggunakan filter interaktif.

Wawasan yang dapat diperoleh pengguna antara lain:

- Mengetahui jumlah total perjalanan selama periode pengamatan.
- Mengidentifikasi rata-rata pembayaran perjalanan.
- Mengetahui wilayah penjemputan dengan aktivitas tertinggi.
- Menganalisis tren perjalanan berdasarkan tanggal.
- Membandingkan metode pembayaran yang digunakan penumpang.
- Mengamati distribusi dan pencilan nilai pembayaran.
- Mengidentifikasi perubahan pola aktivitas transportasi dari waktu ke waktu.

---

## 2. Sumber Dataset & Skala Data

| Parameter | Keterangan |
|-----------|------------|
| **Nama Dataset** | NYC Yellow Taxi Trip Records |
| **Sumber Resmi** | https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page?utm_source=chatgpt.com |
| **Format Awal** | 	Parquet |
| **Ukuran Data** | 600 mb |
| **Dimensi Waktu / Temporal** | 2024 |
| **Fitur / Kolom Kunci** | Akan disesuaikan dengan hasil pemeriksaan skema Parquet menggunakan DuckDB |

---

## 3. Diagram Arsitektur Data & Aliran Informasi

┌──────────────────────────────────────────┐
│           DATASET MENTAH                 │
│      NYC Yellow Taxi Trip Records        │
│             Tahun 2024                   │
│          Format: Parquet                 │
│             data/raw/                    │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          DATA PREPROCESSING               │
│                                          │
│  - Pemeriksaan kualitas data             │
│  - Pembersihan data                      │
│  - Penanganan nilai kosong               │
│  - Transformasi data menggunakan Python │
│    dan Polars                            │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          PROCESSED DATA                  │
│                                          │
│  Dataset hasil preprocessing             │
│  Format: Parquet                         │
│  Lokasi: data/processed/                 │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          DUCKDB ANALYTICS ENGINE         │
│                                          │
│  - Membaca dataset Parquet               │
│  - Filter data berdasarkan parameter     │
│  - Agregasi jumlah perjalanan            │
│  - Menghitung rata-rata pembayaran       │
│  - Analisis berdasarkan waktu dan lokasi │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          POLARS TRANSFORMATION           │
│                                          │
│  - Transformasi hasil kueri              │
│  - Perhitungan moving average            │
│  - Pengolahan data untuk visualisasi     │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          STREAMLIT CACHING LAYER         │
│                                          │
│  Menggunakan @st.cache_data             │
│  Untuk menyimpan hasil pemrosesan        │
│  agar tidak mengulang kueri berat        │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          INTERACTIVE DASHBOARD           │
│                                          │
│  - Filter tanggal                       │
│  - Filter lokasi                        │
│  - Filter metode pembayaran             │
│  - Kontrol interaktif pengguna           │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│          DATA VISUALIZATION              │
│                                          │
│  - KPI Cards                            │
│  - Line Chart                           │
│  - Moving Average                       │
│  - Box Plot                             │
│  - Peta Persebaran                      │
│  - Tabel Data                           │
│                                          │
│  Menggunakan Plotly                     │
└────────────────────┬─────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────┐
│             DEPLOYMENT                   │
│                                          │
│  Docker Container                       │
│           │                              │
│           ▼                              │
│  HuggingFace Spaces                     │
│                                          │
│  Dashboard dapat diakses melalui browser│
└──────────────────────────────────────────┘



---

## 4. Rencana Pemrosesan Data & Strategi Caching

### 4.1 Peran DuckDB (SQL Engine)

DuckDB digunakan sebagai mesin analitik utama untuk melakukan pemrosesan dan agregasi dataset NYC Yellow Taxi tahun 2024. DuckDB dipilih karena mampu membaca file Parquet secara langsung tanpa harus memuat seluruh dataset ke dalam database server terpisah.

**Metode pembacaan data:**

Dataset hasil preprocessing dibaca secara langsung menggunakan fungsi `read_parquet()` pada DuckDB dengan lokasi file:

`data/processed/yellow_taxi_2024_clean.parquet`

**Operasi analitik yang dilakukan DuckDB:**

1. Melakukan filter terhadap data yang memiliki nilai `PULocationID` dan `payment_type` yang tidak kosong.
2. Mengelompokkan data berdasarkan wilayah penjemputan, tanggal perjalanan, dan kategori pembayaran.
3. Menghitung jumlah perjalanan menggunakan `COUNT(*)`.
4. Menghitung rata-rata pembayaran menggunakan `AVG(total_amount)`.
5. Menghitung total pembayaran menggunakan `SUM(total_amount)`.
6. Mengurutkan hasil agregasi berdasarkan tanggal perjalanan.

Hasil kueri DuckDB kemudian dikonversi menjadi Polars DataFrame untuk diproses lebih lanjut.

### 4.2 Peran Polars (Transformasi Data)

Polars digunakan untuk melakukan transformasi dan analisis lanjutan terhadap hasil kueri DuckDB.

Penggunaan Polars membantu mengolah hasil agregasi secara efisien melalui operasi DataFrame dan expression.

**Operasi transformasi yang diterapkan meliputi:**

1. **Filtering Data:** Memfilter data berdasarkan wilayah penjemputan dan metode pembayaran yang dipilih pengguna.
2. **Grouping dan Aggregation:** Mengelompokkan data berdasarkan tanggal atau kategori pembayaran untuk menghasilkan ringkasan analitik.
3. **Moving Average:** Menghitung rata-rata bergerak selama 7 hari menggunakan fungsi `rolling_mean()` untuk mengamati perubahan tren pembayaran.
4. **Statistical Analysis:** Menghitung rata-rata, nilai maksimum, total transaksi, dan distribusi pembayaran.
5. **Outlier Detection:** Menggunakan metode Interquartile Range (IQR) untuk mengidentifikasi nilai pencilan melalui fungsi `deteksi_anomali_iqr_polars()` yang tersedia pada modul `src/queries.py`.
6. **Lazy Evaluation:** Modul `src/utils.py` menyediakan fungsi `load_parquet_aman()` yang memanfaatkan `pl.scan_parquet()` agar pembacaan data dapat dilakukan menggunakan mekanisme lazy evaluation sebelum dieksekusi melalui `collect()`.

### 4.3 Strategi Optimasi Memori & Caching Streamlit

Optimasi memori diperlukan karena dataset NYC Yellow Taxi memiliki ukuran besar dan terdiri dari data perjalanan selama satu tahun.

Strategi optimasi yang diterapkan dalam proyek ini meliputi:

1. **DuckDB In-Process Analytics:** Menggunakan DuckDB sebagai mesin analitik lokal untuk membaca dan mengagregasi file Parquet secara langsung.
2. **Parquet Storage:** Menggunakan format Parquet yang mendukung pembacaan kolom tertentu sehingga lebih efisien dibandingkan membaca seluruh data CSV.
3. **Streamlit Caching:** Menggunakan dekorator `@st.cache_data` pada fungsi `load_and_aggregate_data()` agar hasil pemrosesan dapat digunakan kembali tanpa menjalankan ulang kueri berat selama fungsi dan parameternya tidak berubah.
4. **Polars DataFrame:** Menggunakan Polars untuk proses filtering dan transformasi hasil agregasi sebelum ditampilkan pada dashboard.
5. **Data Loading Efficiency:** Menghindari penyimpanan dataset mentah berukuran besar pada `st.session_state`. Dashboard hanya menggunakan hasil agregasi yang diperlukan untuk visualisasi.
6. **Resource Management:** Menggunakan koneksi DuckDB sementara dan menutup koneksi setelah proses kueri selesai.

**Target optimasi deployment:**

Aplikasi dirancang agar dapat berjalan pada lingkungan HuggingFace Spaces dengan batas memori yang tersedia. Penggunaan caching, pembacaan Parquet, dan agregasi sebelum visualisasi diharapkan dapat mengurangi penggunaan memori serta mempercepat waktu pemuatan dashboard.

---

## 5. Rencana Tampilan Dashboard (Wireframe & Fitur UI)

1. **Header & Key Metrics KPI:**
   - 4 kartu metrik ringkasan:
     - Total Perjalanan.
     - Rata-rata Pembayaran.
     - Rata-rata Tertinggi per Kelompok.
     - Lokasi Pickup Aktif.

2. **Filter Interaktif (Sidebar):**
   - Pemilihan lokasi pickup.
   - Filter metode pembayaran.
   - Pemilihan rentang tanggal menggunakan date picker.

3. **Panel Visualisasi Utama:**
   - **Tab 1 — Analisis Temporal:** Line chart rata-rata pembayaran harian dengan moving average 7 hari dan range slider, serta bar chart volume perjalanan harian.
   - **Tab 2 — Distribusi & Komposisi:** Pie chart komposisi metode pembayaran, bar chart total pembayaran berdasarkan kategori, dan box plot distribusi nilai metrik.
   - **Tab 3 — Tabel Data:** Tampilan cuplikan maksimal 100 baris data hasil filter dengan opsi download hasil analisis dalam format CSV.
   - **Tab 4 — Jam Sibuk & Jarak:** Analisis jam pickup tersibuk, distribusi kategori jarak perjalanan, tren jumlah perjalanan dan total pembayaran per bulan, serta tabel ringkasan bulanan.

4. **Pengembangan Visualisasi Lanjutan:**
   - Peta wilayah pickup atau visualisasi spasial dapat dikembangkan pada tahap berikutnya dengan memanfaatkan data koordinat atau pemetaan lokasi berdasarkan `PULocationID`.
   - Deteksi pencilan dapat dikembangkan sebagai fitur tambahan menggunakan metode IQR.

---

## 6. Pembagian Tugas & Tanggung Jawab Anggota Tim

Proyek Big Data Analysis ini dikerjakan oleh dua anggota kelompok dengan pembagian tanggung jawab sebagai berikut.

| No. | Nama Anggota | NIM | Tanggung Jawab |
|---|---|---|---|
| 1 | Vinito Adrian Prakoso | 202310370311269 | **Data Engineer & Data Analyst:** Mengunduh dan mengelola dataset NYC Yellow Taxi, melakukan preprocessing, menyiapkan data Parquet, melakukan eksplorasi data, serta menyusun query analisis menggunakan DuckDB dan transformasi menggunakan Polars. |
| 2 | Muhammad Rayya Anugrahing G. | 202310370311298 | **Dashboard Developer & Documentation:** Mengembangkan dashboard interaktif menggunakan Streamlit dan Plotly, mengintegrasikan hasil analisis, menyusun dokumentasi proyek, mengelola repository GitHub, serta menyiapkan Docker dan deployment ke HuggingFace Spaces. |

Kedua anggota bekerja sama dalam perencanaan, pengujian, evaluasi hasil analisis, dan penyelesaian proyek.