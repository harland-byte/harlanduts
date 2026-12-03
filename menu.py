
import streamlit as st
import pandas as pd
import psycopg2
from database import koneksi_db


# ==========================================
# MENU UTAMA
# ==========================================

def tampilkan_menu():

    st.sidebar.title("🎉 Manajemen Event")

    pilihan = st.sidebar.selectbox(
        "Pilih Menu",
        [
            "Dashboard",
            "Tambah Event",
            "Lihat Data",
            "Logout"
        ]
    )

    # ======================================
    # DASHBOARD
    # ======================================

    if pilihan == "Dashboard":

        st.title("Dashboard Manajemen Event")

        st.success(
            "Selamat datang, "
            + st.session_state["username"]
            + "!"
        )

        st.write(
            "Aplikasi ini digunakan untuk mengelola "
            "dan mencatat berbagai kegiatan atau event."
        )

        st.subheader("Menu Aplikasi")

        col1, col2 = st.columns(2)

        with col1:
            st.info("📝 Tambah Event")
            st.write(
                "Masukkan informasi kegiatan baru "
                "ke dalam database."
            )

        with col2:
            st.info("📋 Lihat Data")
            st.write(
                "Lihat seluruh data kegiatan "
                "yang sudah tersimpan."
            )

    # ======================================
    # TAMBAH EVENT
    # ======================================

    elif pilihan == "Tambah Event":

        st.title("📝 Tambah Data Event")

        with st.form("form_event"):

            nama_kegiatan = st.text_input(
                "Nama Kegiatan"
            )

            tanggal = st.date_input(
                "Tanggal Kegiatan"
            )

            lokasi = st.text_input(
                "Lokasi Kegiatan"
            )

            penanggung_jawab = st.text_input(
                "Penanggung Jawab"
            )

            status = st.selectbox(
                "Status Kegiatan",
                [
                    "Direncanakan",
                    "Berlangsung",
                    "Selesai",
                    "Dibatalkan"
                ]
            )

            simpan = st.form_submit_button(
                "Simpan Event"
            )

            if simpan:

                if (
                    not nama_kegiatan.strip()
                    or not lokasi.strip()
                    or not penanggung_jawab.strip()
                ):

                    st.error(
                        "Semua kolom wajib diisi!"
                    )

                else:

                    db = None

                    try:
                        db = koneksi_db()
                        cursor = db.cursor()

                        sql = """
                        INSERT INTO events
                        (
                            nama_kegiatan,
                            tanggal,
                            lokasi,
                            penanggung_jawab,
                            status,
                            user_id
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """

                        nilai = (
                            nama_kegiatan.strip(),
                            tanggal,
                            lokasi.strip(),
                            penanggung_jawab.strip(),
                            status,
                            st.session_state["user_id"]
                        )

                        cursor.execute(sql, nilai)

                        db.commit()

                        st.success(
                            "Data event berhasil disimpan!"
                        )

                        cursor.close()

                    except (psycopg2.Error, RuntimeError) as e:
                        st.error(
                            f"Gagal menyimpan data: {e}"
                        )

                    finally:
                        if db:
                            db.close()

    # ======================================
    # LIHAT DATA EVENT
    # ======================================

    elif pilihan == "Lihat Data":

        st.title("📋 Data Manajemen Event")

        db = None

        try:
            db = koneksi_db()
            cursor = db.cursor()

            sql = """
            SELECT
                id_event,
                nama_kegiatan,
                tanggal,
                lokasi,
                penanggung_jawab,
                status
            FROM events
            WHERE user_id = %s
            ORDER BY tanggal DESC
            """

            cursor.execute(
                sql,
                (st.session_state["user_id"],)
            )

            hasil = cursor.fetchall()

            kolom = [
                "ID",
                "Nama Kegiatan",
                "Tanggal",
                "Lokasi",
                "Penanggung Jawab",
                "Status"
            ]

            data = pd.DataFrame(
                hasil,
                columns=kolom
            )

            if data.empty:
                st.info(
                    "Belum ada data event yang tersimpan."
                )

            else:
                st.dataframe(
                    data,
                    use_container_width=True,
                    hide_index=True
                )

                st.write(
                    "Jumlah Event:",
                    len(data)
                )

            cursor.close()

        except (psycopg2.Error, RuntimeError) as e:
            st.error(f"Gagal mengambil data: {e}")

        finally:
            if db:
                db.close()

    # ======================================
    # LOGOUT
    # ======================================

    elif pilihan == "Logout":

        st.session_state["login"] = False
        st.session_state["username"] = ""
        st.session_state["user_id"] = None

        st.success("Berhasil Logout!")

        st.rerun()
