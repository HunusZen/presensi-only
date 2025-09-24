# ui/presensi.py
import streamlit as st
from datetime import datetime
import pandas as pd
from ui import auth

@auth.role_required(["admin", "tukang_parkir"])
def show_presensi_page():
    st.title("📝 Presensi Juru Parkir (Dummy)")

    if "presensi_history" not in st.session_state:
        st.session_state.presensi_history = []
    if "presensi_camera_on" not in st.session_state:
        st.session_state.presensi_camera_on = True
    if "presensi_geoloc" not in st.session_state:
        st.session_state.presensi_geoloc = {"lat": -6.200000, "lon": 106.816666}
    if "presensi_images" not in st.session_state:
        st.session_state.presensi_images = []

    col_form, col_cam = st.columns([3, 1])

    with col_form:
        st.subheader("📸 Face Recognition Dummy (Webcam)")
        cam_file = st.camera_input("Ambil foto wajah untuk presensi")

        st.subheader("📍 Simulasi Geolocation")
        lat = st.number_input("Latitude", value=float(st.session_state.presensi_geoloc["lat"]), format="%.6f", key="pres_lat")
        lon = st.number_input("Longitude", value=float(st.session_state.presensi_geoloc["lon"]), format="%.6f", key="pres_lon")

        st.write("")
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("🟢 Presensi Masuk", key="btn_masuk"):
                if cam_file is None:
                    st.error("Ambil foto dulu sebelum presensi.")
                else:
                    img_bytes = cam_file.getvalue()
                    st.session_state.presensi_images.insert(0, {"ts": datetime.now().isoformat(), "image": img_bytes})
                    entry = {
                        "timestamp": datetime.now().isoformat(sep=" ", timespec="seconds"),
                        "name": "Detected Face (Dummy)",
                        "type": "Masuk",
                        "camera_on": bool(st.session_state.presensi_camera_on),
                        "camera_captured": True,
                        "lat": float(lat),
                        "lon": float(lon),
                    }
                    st.session_state.presensi_history.insert(0, entry)
                    st.success("✅ Presensi Masuk berhasil")
        with btn_col2:
            if st.button("🔴 Presensi Keluar", key="btn_keluar"):
                if cam_file is None:
                    st.error("Ambil foto dulu sebelum presensi.")
                else:
                    img_bytes = cam_file.getvalue()
                    st.session_state.presensi_images.insert(0, {"ts": datetime.now().isoformat(), "image": img_bytes})
                    entry = {
                        "timestamp": datetime.now().isoformat(sep=" ", timespec="seconds"),
                        "name": "Detected Face (Dummy)",
                        "type": "Keluar",
                        "camera_on": bool(st.session_state.presensi_camera_on),
                        "camera_captured": True,
                        "lat": float(lat),
                        "lon": float(lon),
                    }
                    st.session_state.presensi_history.insert(0, entry)
                    st.success("✅ Presensi Keluar berhasil")

    with col_cam:
        st.subheader("🎥 Kontrol Kamera (Dummy)")
        cam_on = st.checkbox("Kamera On", value=st.session_state.presensi_camera_on, key="pres_cam_toggle")
        st.session_state.presensi_camera_on = bool(cam_on)
        st.markdown(f"**Status Kamera:** {'🟢 On' if st.session_state.presensi_camera_on else '🔴 Off'}")

        st.markdown("---")
        st.subheader("📍 Geolocation (Dummy)")
        st.write(f"Latitude: {lat:.6f}")
        st.write(f"Longitude: {lon:.6f}")

    st.markdown("---")
    st.subheader("🗄️ Histori Presensi (Latest 5)")
    hist = st.session_state.presensi_history[:5]
    if hist:
        df = pd.DataFrame(hist)
        cols_order = ["timestamp", "name", "type", "camera_on", "camera_captured", "lat", "lon"]
        df = df[[c for c in cols_order if c in df.columns]]
        st.table(df)
    else:
        st.info("Belum ada histori presensi.")

    if auth.require_role("admin"):
        if st.button("🧹 Bersihkan Histori Presensi (Admin)", key="clear_pres"):
            st.session_state.presensi_history = []
            st.session_state.presensi_images = []
            st.success("Histori presensi dibersihkan.")

    st.markdown("---")
    st.subheader("📊 Analisis & Evaluasi")
    st.markdown(
        "- Input nama manual dihapus → hanya kamera (dummy face recognition).\n"
        "- Presensi hanya bisa dilakukan jika foto berhasil diambil.\n"
        "- Geolocation tetap dummy (lat/lon bisa diubah manual).\n"
        "- Histori presensi menyimpan waktu, lokasi, status kamera, dan flag foto.\n"
        "- Untuk produksi, integrasi dengan model face recognition + GPS device."
    )
