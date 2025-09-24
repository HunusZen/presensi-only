# main.py
import streamlit as st
from streamlit_option_menu import option_menu
from ui import auth
from ui.presensi import show_presensi_page

def main():
    st.set_page_config(page_title="MRIPAT Dashboard", page_icon="🎥", layout="wide")

    # cek login
    if not auth.is_logged_in():
        auth.login_page()
        return

    # navbar
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "CCTV Management", "Detection History", "Settings", "Presensi Juru Parkir", "User Management", "Logout"],
        icons=["house", "camera-video", "bar-chart", "gear", "clipboard-check", "people", "box-arrow-right"],
        default_index=0,
        orientation="horizontal",
        styles={
            "container": {"padding": "0!important", "background-color": "#0E1117", "border-radius": "8px", "box-shadow": "0 4px 10px rgba(0,0,0,0.4)"},
            "icon": {"color": "#FACC15", "font-size": "18px"},
            "nav-link": {"font-size": "15px", "color": "#E5E7EB", "padding": "12px 18px", "border-right": "1px solid #374151", "--hover-color": "#1F2937"},
            "nav-link-selected": {"background": "linear-gradient(90deg, #3B82F6, #06B6D4)", "color": "white", "font-weight": "600", "font-size": "15px", "border-radius": "6px"},
        },
    )

    if selected == "Dashboard":
        st.info("📊 Dashboard placeholder")
    elif selected == "CCTV Management":
        st.info("🎥 CCTV Management placeholder")
    elif selected == "Detection History":
        st.info("📑 Detection History placeholder")
    elif selected == "Settings":
        st.info("⚙️ Settings placeholder")
    elif selected == "Presensi Juru Parkir":
        show_presensi_page()
    elif selected == "User Management":
        st.info("👥 User Management placeholder")
    elif selected == "Logout":
        auth.logout()

if __name__ == "__main__":
    main()
