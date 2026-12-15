
import streamlit as st
import polars as pl
from huggingface_hub import hf_hub_download

st.set_page_config(
    page_title="Tes Dataset NYC Taxi",
    page_icon="🚕"
)

st.title("🚕 Tes Dataset NYC Yellow Taxi")

HF_REPO_ID = "Prakosoadrian/nyc-yellow-taxi-2024"
HF_FILENAME = "yellow_taxi_2024_dashboard.parquet"

try:
    with st.spinner("Mengunduh dataset dari Hugging Face..."):
        parquet_path = hf_hub_download(
            repo_id=HF_REPO_ID,
            filename=HF_FILENAME,
            repo_type="dataset"
        )

    st.success("Dataset berhasil diunduh!")

    with st.spinner("Membaca file Parquet..."):
        df = pl.read_parquet(parquet_path)

    st.success("Dataset berhasil dibaca menggunakan Polars!")

    st.write("Jumlah baris:", f"{df.height:,}")
    st.write("Jumlah kolom:", df.width)

    st.subheader("Struktur Kolom")
    st.write(df.schema)

    st.subheader("Contoh Data")
    st.dataframe(df.head(10), width="stretch")

except Exception as e:
    st.error("Terjadi kesalahan saat memuat dataset.")
    st.exception(e)
