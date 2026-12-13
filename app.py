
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


# =========================================================
# 2. LOAD DATA AGREGASI DARI HUGGING FACE
# =========================================================

@st.cache_data(show_spinner="Mengunduh dan memuat dataset dari Hugging Face...")
def load_and_aggregate_data():

    parquet_path = hf_hub_download(
        repo_id=HF_REPO_ID,
        filename=HF_FILENAME,
        repo_type="dataset"
    )

    df_hasil = pl.read_parquet(parquet_path)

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
        column for column in required_columns
        if column not in df_hasil.columns
    ]

    if missing_columns:
        raise ValueError(
            "Kolom wajib tidak ditemukan pada dataset: "
            + ", ".join(missing_columns)
        )

    # Pastikan tipe kolom konsisten untuk filter dan visualisasi.
    df_hasil = df_hasil.with_columns([
        pl.col("wilayah").cast(pl.Utf8),
        pl.col("tanggal").cast(pl.Date),
        pl.col("bulan").cast(pl.Utf8),
        pl.col("jam").cast(pl.Int32),
        pl.col("kategori_jarak").cast(pl.Utf8),
        pl.col("nilai_metrik").cast(pl.Float64),
        pl.col("kategori").cast(pl.Utf8),
        pl.col("volume").cast(pl.Int64),
        pl.col("total_pembayaran").cast(pl.Float64)
    ])

    return df_hasil


# Memuat data dari Hugging Face.
try:
    df = load_and_aggregate_data()

    st.success(
        "Dataset agregasi berhasil dimuat dari Hugging Face."
    )

except Exception as e:
    st.error(
        f"Gagal memuat dataset dari Hugging Face: {e}"
    )
    st.info(
        "Pastikan repository Hugging Face bersifat Public "
        "dan file yellow_taxi_2024_dashboard.parquet tersedia."
    )
    st.stop()


# =========================================================
# 3. SIDEBAR FILTER ANALISIS
# =========================================================

st.sidebar.header("🔍 Filter Analisis")

# ---------------------------------------------------------
# Filter lokasi pickup
# ---------------------------------------------------------

daftar_wilayah = sorted(
    df["wilayah"].unique().to_list()
)

wilayah_terpilih = st.sidebar.multiselect(
    "Pilih Lokasi Pickup:",
    options=daftar_wilayah,
    default=daftar_wilayah
)


# ---------------------------------------------------------
# Filter metode pembayaran
# ---------------------------------------------------------

daftar_kategori = sorted(
    df["kategori"].unique().to_list()
)

kategori_terpilih = st.sidebar.multiselect(
    "Pilih Metode Pembayaran:",
    options=daftar_kategori,
    default=daftar_kategori
)


# ---------------------------------------------------------
# Filter rentang tanggal
# ---------------------------------------------------------

tanggal_min = df["tanggal"].min()
tanggal_maks = df["tanggal"].max()

rentang_tanggal = st.sidebar.date_input(
    "Pilih Rentang Tanggal:",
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


# =========================================================
# 4. FILTER DATA MENGGUNAKAN POLARS
# =========================================================

df_terfilter = df.filter(

    (pl.col("wilayah").is_in(wilayah_terpilih))

    &

    (pl.col("kategori").is_in(kategori_terpilih))

    &

    (pl.col("tanggal") >= pl.lit(tanggal_awal))

    &

    (pl.col("tanggal") <= pl.lit(tanggal_akhir))

)


# =========================================================
# 5. KPI METRIC CARDS
# =========================================================

st.subheader("📊 Ringkasan Perjalanan")

col1, col2, col3, col4 = st.columns(4)

if df_terfilter.height > 0:

    total_baris = df_terfilter["volume"].sum()

    total_pembayaran = df_terfilter[
        "total_pembayaran"
    ].sum()

    rata_metrik = (
        total_pembayaran / total_baris
        if total_baris > 0 else 0
    )

    maks_metrik = df_terfilter[
        "nilai_metrik"
    ].max()

    jumlah_wilayah = df_terfilter[
        "wilayah"
    ].n_unique()

else:

    total_baris = 0
    total_pembayaran = 0
    rata_metrik = 0
    maks_metrik = None
    jumlah_wilayah = 0


col1.metric(
    "Total Perjalanan",
    f"{total_baris:,}"
)

col2.metric(
    "Rata-rata Pembayaran",
    f"${rata_metrik:,.2f}"
)

col3.metric(
    "Rata-rata Tertinggi per Kelompok",
    f"${maks_metrik:,.2f}"
    if maks_metrik is not None else "$0.00"
)

col4.metric(
    "Lokasi Pickup Aktif",
    f"{jumlah_wilayah}"
)

st.caption(
    f"Periode analisis: "
    f"{tanggal_awal.strftime('%d/%m/%Y')} "
    f"sampai {tanggal_akhir.strftime('%d/%m/%Y')}"
)


# =========================================================
# 6. TAB DASHBOARD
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

    st.subheader(
        "📈 Tren Rata-rata Pembayaran Harian"
    )

    if df_terfilter.height > 0:

        # Agregasi harian

        df_tren = (

            df_terfilter

            .group_by("tanggal")

            .agg([

                pl.col("total_pembayaran").sum(),

                pl.col("volume").sum()

            ])

            .sort("tanggal")

            .with_columns(

                (

                    pl.col("total_pembayaran")
                    / pl.col("volume")

                ).round(2).alias("rata_nilai")

            )

            .with_columns(

                pl.col("rata_nilai")

                .rolling_mean(window_size=7)

                .round(2)

                .alias("ma_7d")

            )

        )

        # Grafik tren pembayaran

        fig_tren = go.Figure()

        fig_tren.add_trace(

            go.Scatter(

                x=df_tren["tanggal"].to_list(),

                y=df_tren["rata_nilai"].to_list(),

                mode="lines",

                name="Pembayaran Harian"

            )

        )

        fig_tren.add_trace(

            go.Scatter(

                x=df_tren["tanggal"].to_list(),

                y=df_tren["ma_7d"].to_list(),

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

            xaxis=dict(

                rangeslider=dict(
                    visible=True
                )

            )

        )

        st.plotly_chart(
            fig_tren,
            use_container_width=True
        )


        # Grafik volume perjalanan

        st.subheader(
            "Jumlah Perjalanan Harian"
        )

        df_volume = (

            df_terfilter

            .group_by("tanggal")

            .agg(

                pl.col("volume").sum()

            )

            .sort("tanggal")

        )

        fig_volume = go.Figure()

        fig_volume.add_trace(

            go.Bar(

                x=df_volume["tanggal"].to_list(),

                y=df_volume["volume"].to_list(),

                name="Jumlah Perjalanan"

            )

        )

        fig_volume.update_layout(

            title="Volume Perjalanan per Hari",

            xaxis_title="Tanggal",

            yaxis_title="Jumlah Perjalanan",

            template="plotly_white"

        )

        st.plotly_chart(
            fig_volume,
            use_container_width=True
        )

    else:

        st.warning(
            "Tidak ada data yang cocok dengan filter."
        )


# =========================================================
# TAB 2: DISTRIBUSI DAN KOMPOSISI
# =========================================================

with tab2:

    st.subheader(
        "📊 Distribusi Pembayaran Berdasarkan Kategori"
    )

    if df_terfilter.height > 0:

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


        # Pie chart metode pembayaran

        with col1:

            fig_kategori = go.Figure(

                data=[

                    go.Pie(

                        labels=df_kategori[
                            "kategori"
                        ].to_list(),

                        values=df_kategori[
                            "volume"
                        ].to_list(),

                        hole=0.4

                    )

                ]

            )

            fig_kategori.update_layout(

                title="Komposisi Metode Pembayaran",

                template="plotly_white"

            )

            st.plotly_chart(
                fig_kategori,
                use_container_width=True
            )


        # Bar chart pembayaran

        with col2:

            fig_bayar = go.Figure()

            fig_bayar.add_trace(

                go.Bar(

                    x=df_kategori[
                        "kategori"
                    ].to_list(),

                    y=df_kategori[
                        "total_pembayaran"
                    ].to_list(),

                    name="Total Pembayaran"

                )

            )

            fig_bayar.update_layout(

                title="Total Pembayaran per Kategori",

                xaxis_title="Metode Pembayaran",

                yaxis_title="Total Pembayaran (USD)",

                template="plotly_white"

            )

            st.plotly_chart(
                fig_bayar,
                use_container_width=True
            )


        # Box plot

        st.subheader(
            "Distribusi Rata-rata Pembayaran per Kategori"
        )

        fig_box = go.Figure()

        for kategori in kategori_terpilih:

            data_kategori = df_terfilter.filter(

                pl.col("kategori") == kategori

            )

            if data_kategori.height > 0:

                fig_box.add_trace(

                    go.Box(

                        y=data_kategori[
                            "nilai_metrik"
                        ].to_list(),

                        name=kategori,

                        boxmean=True

                    )

                )

        fig_box.update_layout(

            title="Sebaran Rata-rata Pembayaran",

            yaxis_title="Rata-rata Pembayaran (USD)",

            template="plotly_white"

        )

        st.plotly_chart(
            fig_box,
            use_container_width=True
        )

    else:

        st.warning(
            "Tidak ada data yang cocok dengan filter."
        )


# =========================================================
# TAB 3: TABEL DATA
# =========================================================

with tab3:

    st.subheader(
        "📋 Cuplikan Data Hasil Agregasi"
    )

    st.write(

        f"Jumlah kelompok data setelah filter: "
        f"{df_terfilter.height:,}"

    )

    st.dataframe(

        df_terfilter.head(100),

        use_container_width=True

    )

    # Download CSV

    csv_data = df_terfilter.write_csv()

    st.download_button(

        label="📥 Download Hasil Analisis CSV",

        data=csv_data,

        file_name="hasil_analisis_nyc_taxi.csv",

        mime="text/csv"

    )


# =========================================================
# TAB 4: ANALISIS JAM SIBUK, JARAK, DAN BULANAN
# =========================================================

with tab4:

    if df_terfilter.height > 0:

        # -------------------------------------------------
        # A. ANALISIS JAM SIBUK
        # -------------------------------------------------

        st.subheader(
            "🕒 Analisis Jam Sibuk Perjalanan"
        )

        df_jam = (

            df_terfilter

            .group_by("jam")

            .agg(

                pl.col("volume").sum().alias(
                    "jumlah_perjalanan"
                )

            )

            .sort("jam")

        )

        jam_tertinggi = (

            df_jam

            .sort(
                "jumlah_perjalanan",
                descending=True
            )

            .row(0, named=True)

        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(

                "Jam dengan Perjalanan Terbanyak",

                f"{jam_tertinggi['jam']:02d}:00"

            )

        with col2:

            st.metric(

                "Jumlah Perjalanan pada Jam Tersebut",

                f"{jam_tertinggi['jumlah_perjalanan']:,}"

            )


        fig_jam = go.Figure()

        fig_jam.add_trace(

            go.Bar(

                x=df_jam["jam"].to_list(),

                y=df_jam[
                    "jumlah_perjalanan"
                ].to_list(),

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

            template="plotly_white"

        )

        st.plotly_chart(
            fig_jam,
            use_container_width=True
        )

        st.caption(
            "Jam menunjukkan waktu pickup berdasarkan "
            "timestamp yang tercatat dalam dataset."
        )

        st.divider()


        # -------------------------------------------------
        # B. DISTRIBUSI JARAK PERJALANAN
        # -------------------------------------------------

        st.subheader(
            "📏 Distribusi Jarak Perjalanan"
        )

        df_jarak = (

            df_terfilter

            .group_by("kategori_jarak")

            .agg(

                pl.col("volume").sum().alias(
                    "jumlah_perjalanan"
                )

            )

            .sort("kategori_jarak")

        )

        kategori_terbanyak = (

            df_jarak

            .sort(
                "jumlah_perjalanan",
                descending=True
            )

            .row(0, named=True)

        )

        st.metric(

            "Kategori Jarak dengan Perjalanan Terbanyak",

            kategori_terbanyak["kategori_jarak"]

        )

        fig_jarak = go.Figure()

        fig_jarak.add_trace(

            go.Bar(

                x=df_jarak[
                    "kategori_jarak"
                ].to_list(),

                y=df_jarak[
                    "jumlah_perjalanan"
                ].to_list(),

                name="Jumlah Perjalanan"

            )

        )

        fig_jarak.update_layout(

            title="Jumlah Perjalanan Berdasarkan Jarak",

            xaxis_title="Kategori Jarak",

            yaxis_title="Jumlah Perjalanan",

            template="plotly_white"

        )

        st.plotly_chart(
            fig_jarak,
            use_container_width=True
        )

        st.divider()


        # -------------------------------------------------
        # C. ANALISIS BULANAN
        # -------------------------------------------------

        st.subheader(
            "📅 Analisis Perjalanan dan Pembayaran Bulanan"
        )

        df_bulan = (

            df_terfilter

            .group_by("bulan")

            .agg([

                pl.col("volume").sum().alias(
                    "jumlah_perjalanan"
                ),

                pl.col("total_pembayaran").sum().alias(
                    "total_pembayaran"
                )

            ])

            .sort("bulan")

        )

        col1, col2 = st.columns(2)


        # Grafik perjalanan bulanan

        with col1:

            fig_bulan_trip = go.Figure()

            fig_bulan_trip.add_trace(

                go.Bar(

                    x=df_bulan["bulan"].to_list(),

                    y=df_bulan[
                        "jumlah_perjalanan"
                    ].to_list(),

                    name="Jumlah Perjalanan"

                )

            )

            fig_bulan_trip.update_layout(

                title="Jumlah Perjalanan per Bulan",

                xaxis_title="Bulan",

                yaxis_title="Jumlah Perjalanan",

                template="plotly_white"

            )

            st.plotly_chart(
                fig_bulan_trip,
                use_container_width=True
            )


        # Grafik pembayaran bulanan

        with col2:

            fig_bulan_bayar = go.Figure()

            fig_bulan_bayar.add_trace(

                go.Scatter(

                    x=df_bulan["bulan"].to_list(),

                    y=df_bulan[
                        "total_pembayaran"
                    ].to_list(),

                    mode="lines+markers",

                    name="Total Pembayaran"

                )

            )

            fig_bulan_bayar.update_layout(

                title="Total Pembayaran per Bulan",

                xaxis_title="Bulan",

                yaxis_title="Total Pembayaran (USD)",

                template="plotly_white"

            )

            st.plotly_chart(
                fig_bulan_bayar,
                use_container_width=True
            )


        # Tabel ringkasan bulanan

        st.subheader(
            "Ringkasan Data Bulanan"
        )

        st.dataframe(
            df_bulan,
            use_container_width=True
        )

    else:

        st.warning(
            "Tidak ada data yang cocok dengan filter."
        )


# =========================================================
# 7. FOOTER
# =========================================================

st.divider()

st.caption(
    "NYC Yellow Taxi Analytics | Dataset 2024 | "
    "DuckDB • Polars • Streamlit • Plotly"
)
