
import polars as pl
import plotly.graph_objects as go
import streamlit as st

from huggingface_hub import hf_hub_download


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

st.markdown(
    "Produk Data Interaktif — Tugas 2 Kuliah Analisis Big Data"
)

st.caption(
    "Analisis perjalanan Yellow Taxi New York City "
    "menggunakan dataset tahun 2024."
)

HF_REPO_ID = "Prakosoadrian/nyc-yellow-taxi-2024"
HF_FILENAME = "yellow_taxi_2024_dashboard.parquet"

BATAS_BOXPLOT = 1500
BATAS_DOWNLOAD = 100_000


# =========================================================
# 2. MEMUAT DATASET DARI HUGGING FACE
# =========================================================

@st.cache_data(show_spinner=False, max_entries=1)
def load_data():

    parquet_path = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=HF_FILENAME,
        repo_type="dataset"
    )

    df = pl.read_parquet(parquet_path)

    required_columns = [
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

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Kolom tidak ditemukan: "
            + ", ".join(missing_columns)
        )

    # Konversi tipe data sesuai struktur dataset.

    df = df.with_columns([

        pl.col("wilayah").cast(pl.String, strict=False),

        pl.col("tanggal").cast(pl.Date, strict=False),

        pl.col("bulan").cast(pl.String, strict=False),

        pl.col("jam").cast(pl.Int32, strict=False),

        pl.col("kategori_jarak").cast(
            pl.String, strict=False
        ),

        pl.col("nilai_metrik").cast(
            pl.Float64, strict=False
        ),

        pl.col("kategori").cast(pl.String, strict=False),

        pl.col("volume").cast(pl.Int64, strict=False),

        pl.col("total_pembayaran").cast(
            pl.Float64, strict=False
        )

    ])

    # Hapus baris dengan kolom penting yang kosong.

    df = df.drop_nulls([
        "wilayah",
        "tanggal",
        "bulan",
        "jam",
        "kategori_jarak",
        "kategori",
        "volume",
        "total_pembayaran"
    ])

    return df


# =========================================================
# 3. LOAD DATA DAN PENANGANAN ERROR
# =========================================================

try:

    with st.spinner(
        "Mengunduh dan membaca dataset dari Hugging Face..."
    ):

        df = load_data()

    if df.height == 0:
        st.error("Dataset tidak memiliki data valid.")
        st.stop()

    st.success(
        f"Dataset berhasil dimuat: {df.height:,} baris."
    )

except Exception as e:

    st.error("Terjadi kesalahan saat memuat dataset.")

    st.exception(e)

    st.stop()


# =========================================================
# 4. SIDEBAR FILTER
# =========================================================

st.sidebar.title("🔍 Filter Analisis")

st.sidebar.caption(
    "Gunakan filter berikut untuk mengatur data dashboard."
)

daftar_wilayah = sorted(
    df["wilayah"].unique().to_list()
)

daftar_kategori = sorted(
    df["kategori"].unique().to_list()
)

wilayah_terpilih = st.sidebar.multiselect(
    "Wilayah Pickup",
    options=daftar_wilayah,
    default=daftar_wilayah
)

kategori_terpilih = st.sidebar.multiselect(
    "Metode Pembayaran",
    options=daftar_kategori,
    default=daftar_kategori
)


# =========================================================
# 5. FILTER TANGGAL
# =========================================================

tanggal_min = df["tanggal"].min()
tanggal_maks = df["tanggal"].max()

if tanggal_min is None or tanggal_maks is None:
    st.error("Rentang tanggal tidak tersedia.")
    st.stop()

rentang_tanggal = st.sidebar.date_input(
    "Rentang Tanggal",
    value=(tanggal_min, tanggal_maks),
    min_value=tanggal_min,
    max_value=tanggal_maks,
    format="DD/MM/YYYY"
)

if isinstance(rentang_tanggal, (tuple, list)):

    if len(rentang_tanggal) == 2:
        tanggal_awal, tanggal_akhir = rentang_tanggal

    elif len(rentang_tanggal) == 1:
        tanggal_awal = rentang_tanggal[0]
        tanggal_akhir = rentang_tanggal[0]

    else:
        tanggal_awal = tanggal_min
        tanggal_akhir = tanggal_maks

else:
    tanggal_awal = rentang_tanggal
    tanggal_akhir = rentang_tanggal

if tanggal_awal > tanggal_akhir:
    st.sidebar.error("Tanggal awal melebihi tanggal akhir.")
    st.stop()


# =========================================================
# 6. FILTER DATA
# =========================================================

df_terfilter = df.filter(

    pl.col("wilayah").is_in(wilayah_terpilih)

    & pl.col("kategori").is_in(kategori_terpilih)

    & (pl.col("tanggal") >= pl.lit(tanggal_awal))

    & (pl.col("tanggal") <= pl.lit(tanggal_akhir))

)


# =========================================================
# 7. KPI DASHBOARD
# =========================================================

st.subheader("📊 Ringkasan Perjalanan")

if df_terfilter.height == 0:

    st.warning(
        "Tidak ada data yang sesuai dengan filter. "
        "Silakan ubah pilihan filter."
    )

    st.stop()

total_perjalanan = (
    df_terfilter["volume"].sum() or 0
)

total_pembayaran = (
    df_terfilter["total_pembayaran"].sum() or 0
)

rata_pembayaran = (
    total_pembayaran / total_perjalanan
    if total_perjalanan > 0 else 0
)

nilai_tertinggi = df_terfilter[
    "nilai_metrik"
].max()

jumlah_wilayah = df_terfilter[
    "wilayah"
].n_unique()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Perjalanan",
    f"{total_perjalanan:,.0f}"
)

col2.metric(
    "Rata-rata Pembayaran",
    f"${rata_pembayaran:,.2f}"
)

col3.metric(
    "Nilai Metrik Tertinggi",
    f"{nilai_tertinggi:,.2f}"
    if nilai_tertinggi is not None else "0"
)

col4.metric(
    "Lokasi Pickup Aktif",
    f"{jumlah_wilayah:,}"
)

st.caption(
    f"Periode analisis: "
    f"{tanggal_awal.strftime('%d/%m/%Y')} "
    f"sampai {tanggal_akhir.strftime('%d/%m/%Y')}"
)

st.caption(
    f"Kelompok data setelah filter: "
    f"{df_terfilter.height:,} baris"
)


# =========================================================
# 8. MEMBUAT TAB DASHBOARD
# =========================================================

tab1, tab2, tab3, tab4 = st.tabs([

    "📈 Analisis Temporal",

    "📊 Distribusi & Komposisi",

    "📋 Tabel Data",

    "🚕 Jam Sibuk & Jarak"

])


# =========================================================
# TAB 1: ANALISIS TEMPORAL
# =========================================================

with tab1:

    st.subheader("📈 Tren Rata-rata Pembayaran Harian")

    df_tren = (

        df_terfilter

        .group_by("tanggal")

        .agg([

            pl.col("total_pembayaran").sum(),

            pl.col("volume").sum()

        ])

        .sort("tanggal")

        .with_columns(

            pl.when(pl.col("volume") > 0)

            .then(
                pl.col("total_pembayaran")
                / pl.col("volume")
            )

            .otherwise(0)

            .alias("rata_pembayaran")

        )

        .with_columns(

            pl.col("rata_pembayaran")

            .rolling_mean(window_size=7)

            .alias("moving_average")

        )

    )

    fig_tren = go.Figure()

    fig_tren.add_trace(

        go.Scatter(
            x=df_tren["tanggal"].to_list(),
            y=df_tren["rata_pembayaran"].to_list(),
            mode="lines",
            name="Rata-rata Pembayaran"
        )

    )

    fig_tren.add_trace(

        go.Scatter(
            x=df_tren["tanggal"].to_list(),
            y=df_tren["moving_average"].to_list(),
            mode="lines",
            name="Moving Average 7 Hari"
        )

    )

    fig_tren.update_layout(
        title="Tren Rata-rata Pembayaran Harian",
        xaxis_title="Tanggal",
        yaxis_title="Pembayaran (USD)",
        template="plotly_white",
        hovermode="x unified",
        height=430
    )

    st.plotly_chart(
        fig_tren,
        width="stretch"
    )

    # Volume perjalanan harian.

    st.subheader("🚕 Jumlah Perjalanan Harian")

    df_volume = (

        df_terfilter

        .group_by("tanggal")

        .agg(
            pl.col("volume").sum().alias("jumlah_perjalanan")
        )

        .sort("tanggal")

    )

    fig_volume = go.Figure()

    fig_volume.add_trace(

        go.Bar(
            x=df_volume["tanggal"].to_list(),
            y=df_volume["jumlah_perjalanan"].to_list(),
            name="Jumlah Perjalanan"
        )

    )

    fig_volume.update_layout(
        title="Volume Perjalanan per Hari",
        xaxis_title="Tanggal",
        yaxis_title="Jumlah Perjalanan",
        template="plotly_white",
        height=400
    )

    st.plotly_chart(
        fig_volume,
        width="stretch"
    )


# =========================================================
# TAB 2: DISTRIBUSI DAN KOMPOSISI
# =========================================================

with tab2:

    st.subheader("📊 Distribusi Pembayaran Berdasarkan Kategori")

    df_kategori = (

        df_terfilter

        .group_by("kategori")

        .agg([

            pl.col("volume").sum(),

            pl.col("total_pembayaran").sum()

        ])

        .sort("volume", descending=True)

    )

    col1, col2 = st.columns(2)

    # Pie chart.

    with col1:

        fig_pie = go.Figure(

            data=[

                go.Pie(
                    labels=df_kategori["kategori"].to_list(),
                    values=df_kategori["volume"].to_list(),
                    hole=0.4
                )

            ]

        )

        fig_pie.update_layout(
            title="Komposisi Metode Pembayaran",
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_pie,
            width="stretch"
        )

    # Bar chart.

    with col2:

        fig_bayar = go.Figure()

        fig_bayar.add_trace(

            go.Bar(
                x=df_kategori["kategori"].to_list(),
                y=df_kategori["total_pembayaran"].to_list(),
                name="Total Pembayaran"
            )

        )

        fig_bayar.update_layout(
            title="Total Pembayaran per Kategori",
            xaxis_title="Kategori Pembayaran",
            yaxis_title="Total Pembayaran (USD)",
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_bayar,
            width="stretch"
        )

    # Box plot.

    st.subheader("📦 Distribusi Nilai Metrik per Kategori")

    fig_box = go.Figure()

    for kategori in kategori_terpilih:

        data_kategori = (

            df_terfilter

            .filter(pl.col("kategori") == kategori)

            .select("nilai_metrik")

            .drop_nulls()

        )

        if data_kategori.height > 0:

            # Ambil sampel agar grafik tidak terlalu berat.

            if data_kategori.height > BATAS_BOXPLOT:

                data_sampel = data_kategori.sample(
                    n=BATAS_BOXPLOT,
                    seed=42
                )

            else:

                data_sampel = data_kategori

            fig_box.add_trace(

                go.Box(
                    y=data_sampel["nilai_metrik"].to_list(),
                    name=kategori,
                    boxmean=True
                )

            )

    fig_box.update_layout(
        title="Sebaran Nilai Metrik",
        yaxis_title="Nilai Metrik",
        template="plotly_white",
        height=450
    )

    st.plotly_chart(
        fig_box,
        width="stretch"
    )

    st.caption(
        f"Box Plot menggunakan maksimal "
        f"{BATAS_BOXPLOT:,} sampel per kategori."
    )


# =========================================================
# TAB 3: TABEL DATA DAN DOWNLOAD
# =========================================================

with tab3:

    st.subheader("📋 Cuplikan Data Hasil Agregasi")

    st.write(
        f"Jumlah kelompok data: {df_terfilter.height:,}"
    )

    st.dataframe(
        df_terfilter.head(100),
        width="stretch",
        hide_index=True
    )

    st.divider()

    st.subheader("📥 Download Hasil Analisis")

    st.caption(
        f"Unduhan dibatasi maksimal {BATAS_DOWNLOAD:,} "
        "baris untuk menjaga penggunaan memori."
    )

    data_download = df_terfilter.head(
        BATAS_DOWNLOAD
    ).write_csv()

    st.download_button(
        label="Download Hasil Analisis CSV",
        data=data_download,
        file_name="hasil_analisis_nyc_taxi.csv",
        mime="text/csv"
    )


# =========================================================
# TAB 4: JAM SIBUK, JARAK DAN BULANAN
# =========================================================

with tab4:

    # -----------------------------------------------------
    # A. ANALISIS JAM SIBUK
    # -----------------------------------------------------

    st.subheader("🕒 Analisis Jam Sibuk Perjalanan")

    df_jam = (

        df_terfilter

        .group_by("jam")

        .agg(
            pl.col("volume").sum().alias("jumlah_perjalanan")
        )

        .sort("jam")

    )

    if df_jam.height > 0:

        jam_tertinggi = (

            df_jam

            .sort("jumlah_perjalanan", descending=True)

            .row(0, named=True)

        )

        col1, col2 = st.columns(2)

        col1.metric(
            "Jam dengan Perjalanan Terbanyak",
            f"{jam_tertinggi['jam']:02d}:00"
        )

        col2.metric(
            "Jumlah Perjalanan",
            f"{jam_tertinggi['jumlah_perjalanan']:,}"
        )

        fig_jam = go.Figure()

        fig_jam.add_trace(

            go.Bar(
                x=df_jam["jam"].to_list(),
                y=df_jam["jumlah_perjalanan"].to_list(),
                name="Jumlah Perjalanan"
            )

        )

        fig_jam.update_layout(
            title="Jumlah Perjalanan Berdasarkan Jam Pickup",
            xaxis_title="Jam Pickup",
            yaxis_title="Jumlah Perjalanan",
            xaxis=dict(
                tickmode="linear",
                tick0=0,
                dtick=1
            ),
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_jam,
            width="stretch"
        )

    st.divider()

    # -----------------------------------------------------
    # B. DISTRIBUSI JARAK PERJALANAN
    # -----------------------------------------------------

    st.subheader("📏 Distribusi Jarak Perjalanan")

    df_jarak = (

        df_terfilter

        .group_by("kategori_jarak")

        .agg(
            pl.col("volume").sum().alias("jumlah_perjalanan")
        )

        .sort("kategori_jarak")

    )

    if df_jarak.height > 0:

        kategori_terbanyak = (

            df_jarak

            .sort("jumlah_perjalanan", descending=True)

            .row(0, named=True)

        )

        st.metric(
            "Kategori Jarak Terbanyak",
            kategori_terbanyak["kategori_jarak"]
        )

        fig_jarak = go.Figure()

        fig_jarak.add_trace(

            go.Bar(
                x=df_jarak["kategori_jarak"].to_list(),
                y=df_jarak["jumlah_perjalanan"].to_list(),
                name="Jumlah Perjalanan"
            )

        )

        fig_jarak.update_layout(
            title="Jumlah Perjalanan Berdasarkan Jarak",
            xaxis_title="Kategori Jarak",
            yaxis_title="Jumlah Perjalanan",
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_jarak,
            width="stretch"
        )

    st.divider()

    # -----------------------------------------------------
    # C. ANALISIS BULANAN
    # -----------------------------------------------------

    st.subheader("📅 Analisis Perjalanan dan Pembayaran Bulanan")

    df_bulan = (

        df_terfilter

        .with_columns(
            pl.col("tanggal").dt.month().alias("nomor_bulan")
        )

        .group_by("nomor_bulan")

        .agg([

            pl.col("bulan").first().alias("bulan"),

            pl.col("volume").sum().alias("jumlah_perjalanan"),

            pl.col("total_pembayaran").sum().alias(
                "total_pembayaran"
            )

        ])

        .sort("nomor_bulan")

    )

    col1, col2 = st.columns(2)

    with col1:

        fig_bulan_trip = go.Figure()

        fig_bulan_trip.add_trace(

            go.Bar(
                x=df_bulan["bulan"].to_list(),
                y=df_bulan["jumlah_perjalanan"].to_list(),
                name="Jumlah Perjalanan"
            )

        )

        fig_bulan_trip.update_layout(
            title="Jumlah Perjalanan per Bulan",
            xaxis_title="Bulan",
            yaxis_title="Jumlah Perjalanan",
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_bulan_trip,
            width="stretch"
        )

    with col2:

        fig_bulan_bayar = go.Figure()

        fig_bulan_bayar.add_trace(

            go.Scatter(
                x=df_bulan["bulan"].to_list(),
                y=df_bulan["total_pembayaran"].to_list(),
                mode="lines+markers",
                name="Total Pembayaran"
            )

        )

        fig_bulan_bayar.update_layout(
            title="Total Pembayaran per Bulan",
            xaxis_title="Bulan",
            yaxis_title="Total Pembayaran (USD)",
            template="plotly_white",
            height=400
        )

        st.plotly_chart(
            fig_bulan_bayar,
            width="stretch"
        )

    st.subheader("Ringkasan Data Bulanan")

    st.dataframe(
        df_bulan.drop("nomor_bulan"),
        width="stretch",
        hide_index=True
    )


# =========================================================
# 10. FOOTER
# =========================================================

st.divider()

st.caption(
    "NYC Yellow Taxi Analytics | Dataset 2024 | "
    "DuckDB • Polars • Streamlit • Plotly • Hugging Face"
)
