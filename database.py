import streamlit as st
import psycopg2


def koneksi_db():
    if "database" not in st.secrets:
        raise RuntimeError(
            "Konfigurasi database belum tersedia. "
            "Isi bagian [database] di .streamlit/secrets.toml."
        )

    return psycopg2.connect(**st.secrets["database"])
