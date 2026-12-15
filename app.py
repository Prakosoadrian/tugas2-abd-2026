
import polars as pl
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from huggingface_hub import hf_hub_download
from datetime import date


# =========================================================
# 1. KONFIGURASI HALAMAN
# =========================================================

st.set_page_config(
    page_title="NYC Yellow Taxi Analytics",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🚕 NYC Yellow Taxi Analytics Dashboard")

st.markdown("""
Dashboard analisis perjalanan NYC Yellow Taxi tahun 2024.
Gunakan filter pada sidebar untuk melihat data berdasarkan wilayah,
kategori, dan rentang tanggal.
""")


# =========================================================
# 2. KONFIGURASI DATASET
# =========================================================

REPO_ID = "Prakosoadrian/nyc-yellow-taxi-2024"

FILE_NAME = "yellow_taxi_2024_dashboard.parquet"

REQUIRED_COLUMNS = [
    "wilayah",
    "tanggal",
    "bulan",
    "jam",
    "kategori_jarak",
    "nilai_metrik",
    "kategori",
    "volume",
    "total_pembayaran"
]


# =========================================================
# 3. LOAD DATASET DARI HUGGING FACE
# =========================================================

@st.cache_data(show_spinner=False, max_entries=1)
def load_data():

    file_path = hf_hub_download(
        repo_id=REPO_ID,
        filename=FILE_NAME,
        repo_type="dataset"
    )

    df = pl.read_parquet(file_path)

    # Validasi kolom
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom berikut tidak ditemukan: {missing_columns}"
        )

    # Konversi tipe data
    df = df.with_columns([
        pl.col("wilayah").cast(pl.String, strict=False),
        pl.col("tanggal").cast(pl.Date, strict=False),
        pl.col("bulan").cast(pl.String, strict=False),
        pl.col("jam").cast(pl.Int32, strict=False),
        pl.col("kategori_jarak").cast(pl.String, strict=False),
        pl.col("nilai_metrik").cast(pl.Float64, strict=False),
        pl.col("kategori").cast(pl.String, strict=False),
        pl.col("volume").cast(pl.Int64, strict=False),
        pl.col("total_pembayaran").cast(pl.Float64, strict=False)
    ])

    # Menghapus data yang tidak memiliki nilai penting
    df = df.drop_nulls([
        "tanggal",
        "wilayah",
        "kategori",
        "volume",
        "total_pembayaran"
    ])

    return df


# =========================================================
# 4. MEMUAT DATA
# =========================================================

try:

    with st.spinner("Sedang memuat dataset NYC Yellow Taxi..."):

        df = load_data()

    st.success("Dataset berhasil dimuat!")

except Exception as e:

    st.error("Terjadi kesalahan saat memuat dataset.")

    st.exception(e)

    st.stop()


# =========================================================
# 5. SIDEBAR FILTER
# =========================================================

st.sidebar.header("🔎 Filter Dashboard")

df_terfilter = df


# ---------------------------------------------------------
# FILTER WILAYAH
# ---------------------------------------------------------

daftar_wilayah = sorted(
    df["wilayah"].drop_nulls().unique().to_list()
)

pilihan_wilayah = st.sidebar.multiselect(
    "Pilih Wilayah",
    options=daftar_wilayah,
    default=daftar_wilayah
)

if pilihan_wilayah:

    df_terfilter = df_terfilter.filter(
        pl.col("wilayah").is_in(pilihan_wilayah)
    )


# ---------------------------------------------------------
# FILTER KATEGORI
# ---------------------------------------------------------

daftar_kategori = sorted(
    df["kategori"].drop_nulls().unique().to_list()
)

pilihan_kategori = st.sidebar.multiselect(
    "Pilih Kategori",
    options=daftar_kategori,
    default=daftar_kategori
)

if pilihan_kategori:

    df_terfilter = df_terfilter.filter(
        pl.col("kategori").is_in(pilihan_kategori)
    )


# ---------------------------------------------------------
# FILTER RENTANG TANGGAL - SUDAH DIPERBAIKI
# ---------------------------------------------------------

st.sidebar.subheader("📅 Rentang Tanggal")

tanggal_min = df["tanggal"].min()
tanggal_max = df["tanggal"].max()

# Pastikan dataset memiliki tanggal
if tanggal_min is None or tanggal_max is None:

    st.sidebar.warning("Data tanggal tidak tersedia.")

else:

    rentang_tanggal = st.sidebar.date_input(
        "Pilih Rentang Tanggal",
        value=(tanggal_min, tanggal_max),
        min_value=tanggal_min,
        max_value=tanggal_max,
        format="DD/MM/YYYY"
    )

    # date_input dapat mengembalikan:
    # - tuple 0 tanggal
    # - tuple 1 tanggal
    # - tuple 2 tanggal
    # - satu objek date
    if isinstance(rentang_tanggal, (tuple, list)):

        if len(rentang_tanggal) == 2:

            tanggal_awal = rentang_tanggal[0]
            tanggal_akhir = rentang_tanggal[1]

        elif len(rentang_tanggal) == 1:

            tanggal_awal = rentang_tanggal[0]
            tanggal_akhir = tanggal_awal

        else:

            tanggal_awal = tanggal_min
            tanggal_akhir = tanggal_max

    else:

        tanggal_awal = rentang_tanggal
        tanggal_akhir = rentang_tanggal

    # Pastikan tanggal awal tidak lebih besar dari tanggal akhir
    if tanggal_awal > tanggal_akhir:

        st.sidebar.warning(
            "Tanggal awal tidak boleh melebihi tanggal akhir."
        )

    else:

        # Filter menggunakan tipe Date Polars
        df_terfilter = df_terfilter.filter(
            pl.col("tanggal").is_between(
                pl.lit(tanggal_awal).cast(pl.Date),
                pl.lit(tanggal_akhir).cast(pl.Date),
                closed="both"
            )
        )


# =========================================================
# 6. INFORMASI FILTER
# =========================================================

st.sidebar.divider()

st.sidebar.metric(
    "Jumlah Data Setelah Filter",
    f"{df_terfilter.height:,}"
)

if df_terfilter.is_empty():

    st.warning(
        "Tidak ada data yang ditemukan berdasarkan filter yang dipilih."
    )

    st.stop()


# =========================================================
# 7. PERHITUNGAN KPI
# =========================================================

total_volume = df_terfilter["volume"].sum() or 0

total_pembayaran = (
    df_terfilter["total_pembayaran"].sum() or 0
)

rata_pembayaran = (
    total_pembayaran / total_volume
    if total_volume > 0
    else 0
)

nilai_maksimum = (
    df_terfilter["nilai_metrik"].max() or 0
)

jumlah_wilayah = (
    df_terfilter["wilayah"].n_unique()
)


# =========================================================
# 8. KPI DASHBOARD
# =========================================================

st.subheader("📊 Ringkasan Data")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Volume Perjalanan",
    f"{total_volume:,}"
)

col2.metric(
    "Rata-rata Pembayaran",
    f"{rata_pembayaran:,.2f}"
)

col3.metric(
    "Nilai Metrik Tertinggi",
    f"{nilai_maksimum:,.2f}"
)

col4.metric(
    "Jumlah Wilayah",
    f"{jumlah_wilayah:,}"
)

st.divider()


# =========================================================
# 9. TAB DASHBOARD
# =========================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tren Perjalanan",
    "💳 Analisis Kategori",
    "📋 Data",
    "⏰ Analisis Waktu"
])


# =========================================================
# TAB 1: TREN PERJALANAN
# =========================================================

with tab1:

    st.subheader("Tren Perjalanan dan Pembayaran")

    # Agregasi harian
    data_harian = (
        df_terfilter
        .group_by("tanggal")
        .agg([
            pl.col("volume").sum().alias("total_perjalanan"),
            pl.col("total_pembayaran").sum().alias("total_pembayaran")
        ])
        .sort("tanggal")
    )

    data_harian = data_harian.with_columns(
        (
            pl.col("total_pembayaran")
            / pl.col("total_perjalanan").replace(0, None)
        ).alias("rata_pembayaran")
    )

    data_harian = data_harian.with_columns(
        pl.col("rata_pembayaran")
        .rolling_mean(window_size=7)
        .alias("moving_average")
    )

    chart1 = go.Figure()

    chart1.add_trace(
        go.Scatter(
            x=data_harian["tanggal"].to_list(),
            y=data_harian["rata_pembayaran"].to_list(),
            mode="lines",
            name="Rata-rata Pembayaran"
        )
    )

    chart1.add_trace(
        go.Scatter(
            x=data_harian["tanggal"].to_list(),
            y=data_harian["moving_average"].to_list(),
            mode="lines",
            name="Moving Average 7 Hari"
        )
    )

    chart1.update_layout(
        title="Tren Rata-rata Pembayaran Harian",
        xaxis_title="Tanggal",
        yaxis_title="Rata-rata Pembayaran",
        hovermode="x unified"
    )

    st.plotly_chart(
        chart1,
        use_container_width=True
    )

    # Grafik volume perjalanan
    chart2 = px.line(
        data_harian.to_pandas(),
        x="tanggal",
        y="total_perjalanan",
        title="Volume Perjalanan Harian",
        markers=True
    )

    chart2.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Total Perjalanan"
    )

    st.plotly_chart(
        chart2,
        use_container_width=True
    )


# =========================================================
# TAB 2: ANALISIS KATEGORI
# =========================================================

with tab2:

    st.subheader("Analisis Berdasarkan Kategori")

    col1, col2 = st.columns(2)

    # Agregasi kategori
    data_kategori = (
        df_terfilter
        .group_by("kategori")
        .agg(
            pl.col("volume").sum().alias("total_volume")
        )
        .sort("total_volume", descending=True)
    )

    with col1:

        fig_pie = px.pie(
            data_kategori.to_pandas(),
            names="kategori",
            values="total_volume",
            title="Distribusi Volume Berdasarkan Kategori",
            hole=0.4
        )

        st.plotly_chart(
            fig_pie,
            use_container_width=True
        )

    with col2:

        fig_bar = px.bar(
            data_kategori.to_pandas(),
            x="kategori",
            y="total_volume",
            title="Perbandingan Volume Setiap Kategori",
            text_auto=True
        )

        fig_bar.update_layout(
            xaxis_title="Kategori",
            yaxis_title="Total Volume"
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )

    st.divider()

    st.subheader("Distribusi Nilai Metrik")

    # Sampling agar grafik tidak terlalu berat
    data_boxplot = (
        df_terfilter
        .group_by("kategori")
        .map_groups(
            lambda group: group.sample(
                n=min(group.height, 1500),
                seed=42
            )
        )
    )

    fig_box = px.box(
        data_boxplot.to_pandas(),
        x="kategori",
        y="nilai_metrik",
        title="Distribusi Nilai Metrik Berdasarkan Kategori"
    )

    st.plotly_chart(
        fig_box,
        use_container_width=True
    )


# =========================================================
# TAB 3: DATASET
# =========================================================

with tab3:

    st.subheader("📋 Tabel Dataset")

    st.write(
        "Menampilkan maksimal 100 baris pertama dari data hasil filter."
    )

    st.dataframe(
        df_terfilter.head(100).to_pandas(),
        use_container_width=True,
        height=400
    )

    st.divider()

    st.subheader("Download Data")

    st.caption(
        "Untuk menjaga penggunaan memori, file CSV dibatasi "
        "maksimal 100.000 baris pertama."
    )

    data_download = df_terfilter.head(100_000)

    csv = data_download.write_csv()

    st.download_button(
        label="⬇️ Download Data CSV",
        data=csv,
        file_name="nyc_yellow_taxi_filtered.csv",
        mime="text/csv"
    )


# =========================================================
# TAB 4: ANALISIS WAKTU
# =========================================================

with tab4:

    st.subheader("Analisis Berdasarkan Waktu")

    col1, col2 = st.columns(2)

    # -----------------------------------------------------
    # ANALISIS JAM
    # -----------------------------------------------------

    data_jam = (
        df_terfilter
        .group_by("jam")
        .agg(
            pl.col("volume").sum().alias("total_volume")
        )
        .sort("jam")
    )

    with col1:

        fig_jam = px.bar(
            data_jam.to_pandas(),
            x="jam",
            y="total_volume",
            title="Volume Perjalanan Berdasarkan Jam",
            text_auto=True
        )

        fig_jam.update_layout(
            xaxis_title="Jam",
            yaxis_title="Total Perjalanan"
        )

        st.plotly_chart(
            fig_jam,
            use_container_width=True
        )

    # -----------------------------------------------------
    # ANALISIS JARAK
    # -----------------------------------------------------

    data_jarak = (
        df_terfilter
        .group_by("kategori_jarak")
        .agg(
            pl.col("volume").sum().alias("total_volume")
        )
        .sort("total_volume", descending=True)
    )

    with col2:

        fig_jarak = px.bar(
            data_jarak.to_pandas(),
            x="kategori_jarak",
            y="total_volume",
            title="Volume Berdasarkan Kategori Jarak",
            text_auto=True
        )

        fig_jarak.update_layout(
            xaxis_title="Kategori Jarak",
            yaxis_title="Total Perjalanan"
        )

        st.plotly_chart(
            fig_jarak,
            use_container_width=True
        )

    st.divider()

    # -----------------------------------------------------
    # ANALISIS BULAN
    # -----------------------------------------------------

    st.subheader("Analisis Perjalanan Bulanan")

    data_bulan = (
        df_terfilter
        .with_columns(
            pl.col("tanggal").dt.month().alias("nomor_bulan")
        )
        .group_by("nomor_bulan")
        .agg([
            pl.col("volume").sum().alias("total_volume"),
            pl.col("total_pembayaran").sum().alias("total_pembayaran")
        ])
        .sort("nomor_bulan")
    )

    nama_bulan = {
        1: "Januari",
        2: "Februari",
        3: "Maret",
        4: "April",
        5: "Mei",
        6: "Juni",
        7: "Juli",
        8: "Agustus",
        9: "September",
        10: "Oktober",
        11: "November",
        12: "Desember"
    }

    data_bulan = data_bulan.with_columns(
        pl.col("nomor_bulan")
        .replace_strict(nama_bulan)
        .alias("nama_bulan")
    )

    fig_bulan = px.bar(
        data_bulan.to_pandas(),
        x="nama_bulan",
        y="total_volume",
        title="Total Volume Perjalanan Per Bulan",
        text_auto=True,
        category_orders={
            "nama_bulan": list(nama_bulan.values())
        }
    )

    fig_bulan.update_layout(
        xaxis_title="Bulan",
        yaxis_title="Total Perjalanan"
    )

    st.plotly_chart(
        fig_bulan,
        use_container_width=True
    )


# =========================================================
# 10. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="text-align:center">

**NYC Yellow Taxi Analytics Dashboard**

Produk Data Interaktif — Tugas 2 Analisis Big Data

Dataset: NYC Yellow Taxi Trip Records 2024

</div>
""", unsafe_allow_html=True)
