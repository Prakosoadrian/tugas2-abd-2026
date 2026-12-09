
import duckdb
import polars as pl
import plotly.graph_objects as go
import streamlit as st
import os

# ==========================================
# 1. KONFIGURASI HALAMAN
# ==========================================

st.set_page_config(
    page_title="NYC Yellow Taxi Analytics",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🚕 NYC Yellow Taxi Analytics Dashboard")
st.markdown(
    "Produk Data Interaktif — Tugas 2 Analisis Big Data"
)
st.caption(
    "Analisis perjalanan Yellow Taxi New York City "
    "menggunakan dataset tahun 2024."
)

DATA_PATH = "data/processed/yellow_taxi_2024_clean.parquet"

# ==========================================
# 2. LOAD DAN AGREGASI DATA DENGAN DUCKDB
# ==========================================

@st.cache_data(show_spinner="Memproses dataset NYC Taxi...")
def load_and_aggregate_data():

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {DATA_PATH}"
        )

    con = duckdb.connect()

    sql_query = f"""
        SELECT
            CAST(PULocationID AS VARCHAR) AS wilayah,

            CAST(tpep_pickup_datetime AS DATE) AS tanggal,

            ROUND(AVG(total_amount), 2) AS nilai_metrik,

            CASE
                WHEN payment_type = 1 THEN 'Kartu Kredit'
                WHEN payment_type = 2 THEN 'Tunai'
                WHEN payment_type = 3 THEN 'Tanpa Biaya'
                WHEN payment_type = 4 THEN 'Sengketa'
                WHEN payment_type = 0 THEN 'Tidak Diketahui'
                ELSE 'Kategori Lain'
            END AS kategori,

            COUNT(*) AS volume,

            ROUND(SUM(total_amount), 2) AS total_pembayaran

        FROM read_parquet('{DATA_PATH}')

        WHERE
            PULocationID IS NOT NULL
            AND payment_type IS NOT NULL

        GROUP BY
            wilayah,
            tanggal,
            kategori

        ORDER BY tanggal
    """

    df_hasil = con.sql(sql_query).pl()

    con.close()

    return df_hasil


try:
    df = load_and_aggregate_data()

except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()


# ==========================================
# 3. SIDEBAR FILTER
# ==========================================

st.sidebar.header("🔍 Filter Analisis")

daftar_wilayah = sorted(
    df["wilayah"].unique().to_list()
)

wilayah_terpilih = st.sidebar.multiselect(
    "Pilih Lokasi Pickup:",
    options=daftar_wilayah,
    default=daftar_wilayah[:3]
)

daftar_kategori = sorted(
    df["kategori"].unique().to_list()
)

kategori_terpilih = st.sidebar.multiselect(
    "Pilih Metode Pembayaran:",
    options=daftar_kategori,
    default=daftar_kategori
)

# Filter menggunakan Polars

df_terfilter = df.filter(
    (pl.col("wilayah").is_in(wilayah_terpilih)) &
    (pl.col("kategori").is_in(kategori_terpilih))
)


# ==========================================
# 4. KPI METRIC CARDS
# ==========================================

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
    rata_metrik = 0
    maks_metrik = 0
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
)

col4.metric(
    "Lokasi Pickup Aktif",
    f"{jumlah_wilayah}"
)


# ==========================================
# 5. TAB LAYOUT
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "📈 Analisis Temporal",
    "📊 Distribusi & Komposisi",
    "📋 Tabel Data"
])


# ==========================================
# TAB 1: ANALISIS TEMPORAL
# ==========================================

with tab1:

    st.subheader(
        "Tren Rata-rata Pembayaran Harian"
    )

    if df_terfilter.height > 0:

        # Agregasi per tanggal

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
                    pl.col("total_pembayaran") /
                    pl.col("volume")
                ).round(2).alias("rata_nilai")
            )
            .with_columns(
                pl.col("rata_nilai")
                .rolling_mean(window_size=7)
                .round(2)
                .alias("ma_7d")
            )
        )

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
                name="Tren 7 Hari (MA)"
            )
        )

        fig_tren.update_layout(
            title="Tren Rata-rata Pembayaran Harian",
            xaxis_title="Tanggal",
            yaxis_title="Pembayaran (USD)",
            template="plotly_white",
            hovermode="x unified",
            xaxis=dict(
                rangeslider=dict(visible=True)
            )
        )

        st.plotly_chart(
            fig_tren,
            use_container_width=True
        )

        # Grafik volume perjalanan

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
            title="Jumlah Perjalanan Harian",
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


# ==========================================
# TAB 2: DISTRIBUSI DAN KOMPOSISI
# ==========================================

with tab2:

    st.subheader(
        "Distribusi Pembayaran Berdasarkan Kategori"
    )

    if df_terfilter.height > 0:

        # Total perjalanan per kategori pembayaran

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

        # Distribusi rata-rata pembayaran per kelompok

        st.subheader(
            "Distribusi Rata-rata Pembayaran per Lokasi"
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
            title=(
                "Sebaran Rata-rata Pembayaran "
                "per Kelompok Hari dan Lokasi"
            ),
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


# ==========================================
# TAB 3: TABEL DATA
# ==========================================

with tab3:

    st.subheader(
        "Cuplikan Data Hasil Agregasi"
    )

    st.write(
        f"Jumlah kelompok data setelah filter: "
        f"{df_terfilter.height:,}"
    )

    st.dataframe(
        df_terfilter.head(100),
        use_container_width=True
    )


# ==========================================
# 6. FOOTER
# ==========================================

st.divider()

st.caption(
    "NYC Yellow Taxi Analytics | Dataset 2024 | "
    "DuckDB • Polars • Streamlit • Plotly"
)
