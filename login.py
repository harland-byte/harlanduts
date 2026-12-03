
import streamlit as st
import menu
import hashlib
import secrets
import psycopg2
from database import koneksi_db


# ==========================================
# HASH PASSWORD
# ==========================================

def hash_password(password):
    salt = secrets.token_hex(16)

    hasil = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + "$" + hasil


def cek_password(password, password_db):
    try:
        salt, hash_asli = password_db.split("$")

        hasil = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()

        return hasil == hash_asli

    except ValueError:
        return False


# ==========================================
# SESSION LOGIN
# ==========================================

if "login" not in st.session_state:
    st.session_state["login"] = False

if "username" not in st.session_state:
    st.session_state["username"] = ""

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None


# ==========================================
# HALAMAN LOGIN DAN REGISTER
# ==========================================

if not st.session_state["login"]:

    st.title("🎉 Aplikasi Manajemen Event")
    st.write("Selamat datang di aplikasi pengelolaan kegiatan.")

    pilihan = st.radio(
        "Pilih Aktivitas",
        ["Login", "Register"],
        horizontal=True
    )

    # ======================================
    # LOGIN
    # ======================================

    if pilihan == "Login":

        st.subheader("Login Pengguna")

        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Masuk"):

            if not username.strip() or not password:
                st.error("Username dan password wajib diisi!")

            else:
                db = None

                try:
                    db = koneksi_db()
                    cursor = db.cursor()

                    sql = """
                    SELECT id, nama, username, password
                    FROM users
                    WHERE username = %s
                    """

                    cursor.execute(sql, (username.strip(),))
                    hasil = cursor.fetchone()

                    if hasil and cek_password(password, hasil[3]):

                        st.session_state["login"] = True
                        st.session_state["user_id"] = hasil[0]
                        st.session_state["username"] = hasil[2]

                        st.success("Login berhasil!")
                        st.rerun()

                    else:
                        st.error("Username atau password salah!")

                    cursor.close()

                except (psycopg2.Error, RuntimeError) as e:
                    st.error(f"Database error: {e}")

                finally:
                    if db:
                        db.close()

    # ======================================
    # REGISTER
    # ======================================

    elif pilihan == "Register":

        st.subheader("Pendaftaran Pengguna Baru")

        nama = st.text_input("Nama Lengkap")
        username = st.text_input("Username Baru")
        password = st.text_input(
            "Password Baru",
            type="password"
        )
        konfirmasi = st.text_input(
            "Konfirmasi Password",
            type="password"
        )

        if st.button("Daftar"):

            nama_clean = nama.strip()
            username_clean = username.strip()

            if not nama_clean or not username_clean or not password:
                st.error("Semua data wajib diisi!")

            elif password != konfirmasi:
                st.error("Konfirmasi password tidak sama!")

            else:
                db = None

                try:
                    db = koneksi_db()
                    cursor = db.cursor()

                    # Periksa username
                    cek_sql = """
                    SELECT id FROM users
                    WHERE username = %s
                    """

                    cursor.execute(
                        cek_sql,
                        (username_clean,)
                    )

                    user_ada = cursor.fetchone()

                    if user_ada:
                        st.error("Username sudah digunakan!")

                    else:
                        password_hash = hash_password(password)

                        sql = """
                        INSERT INTO users
                        (nama, username, password)
                        VALUES (%s, %s, %s)
                        """

                        cursor.execute(
                            sql,
                            (
                                nama_clean,
                                username_clean,
                                password_hash
                            )
                        )

                        db.commit()

                        st.success("Register berhasil! Silakan Login.")

                    cursor.close()

                except (psycopg2.Error, RuntimeError) as e:
                    st.error(f"Database error: {e}")

                finally:
                    if db:
                        db.close()


# ==========================================
# HALAMAN SETELAH LOGIN
# ==========================================

else:
    menu.tampilkan_menu()
