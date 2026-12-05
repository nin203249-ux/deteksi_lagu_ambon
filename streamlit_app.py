import os, html, tempfile
import streamlit as st
from deteksi_chromaprint import deteksi_audio

st.set_page_config(page_title="Deteksi Lagu Ambon", page_icon="🎵")
st.title("🎵 Deteksi Rekaman Duplikat Lagu Ambon")
st.caption("EXPO Kelompok 13 · Audio Fingerprinting (Chromaprint)")

f = st.file_uploader("Unggah lagu (MP3 / WAV / M4A)", type=["mp3", "wav", "m4a", "ogg", "flac"])
if f is not None:
    st.audio(f)
    ext = os.path.splitext(f.name)[1] or ".mp3"
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as t:
        t.write(f.getvalue())
        path = t.name
    try:
        with st.spinner("Menganalisis lagu..."):
            r = deteksi_audio(path)
    finally:
        os.remove(path)
    if r["status"] != "ok":
        st.warning("Tidak dapat diproses: " + r.get("pesan", ""))
    else:
        dup = r["keputusan"] == "duplikat"
        warna = "#E4572E" if dup else "#2E8B57"
        info = ("Mirip dengan: <b>" + html.escape(str(r["judul_cocok"])) + "</b>") if dup else "Tidak ada lagu di database yang cukup mirip."
        st.markdown(
            "<div style='padding:22px;border-radius:16px;background:" + warna + ";color:white;text-align:center'>"
            "<div style='font-size:34px;font-weight:800'>" + ("DUPLIKAT" if dup else "UNIK") + "</div>"
            "<div style='font-size:18px;margin:6px 0'>skor kemiripan " + format(r["skor_kemiripan"], ".3f") + " (ambang " + str(r["ambang"]) + ")</div>"
            "<div>" + info + "</div></div>", unsafe_allow_html=True)
