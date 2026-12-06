import os, html, tempfile
import streamlit as st
from deteksi_chromaprint import deteksi_audio

st.set_page_config(page_title="Deteksi Lagu Ambon", page_icon="🥁", layout="centered")

CSS = "".join([
    "<style>",
    ".stApp{background:#FFFFFF}",
    ".block-container{max-width:760px;padding-top:1rem;padding-bottom:3rem}",
    "#MainMenu,footer{visibility:hidden}",
    ".hero{position:relative;overflow:hidden;border-radius:22px;padding:34px 24px 64px;text-align:center;color:#fff;",
    "background:linear-gradient(135deg,#5A1420,#7B1E2B 60%,#9A2B3B);box-shadow:0 10px 28px rgba(123,30,43,.28)}",
    ".hero:before{content:'';position:absolute;inset:0;opacity:.55;",
    "background-image:linear-gradient(45deg,rgba(255,255,255,.08) 25%,transparent 25%),linear-gradient(-45deg,rgba(255,255,255,.08) 25%,transparent 25%);",
    "background-size:30px 30px}",
    ".hero>*{position:relative}",
    ".tag{display:inline-block;background:#fff;color:#7B1E2B;font-weight:800;letter-spacing:1.5px;font-size:12px;padding:5px 16px;border-radius:20px}",
    ".ikon{font-size:34px;margin:12px 0 2px;letter-spacing:8px}",
    ".judul{font-family:Georgia,'Times New Roman',serif;font-size:clamp(26px,6vw,40px);line-height:1.15;margin:4px 0 8px;font-weight:700}",
    ".sub{font-size:15px;opacity:.92;margin:0}",
    ".gelombang{position:absolute;left:0;bottom:-1px;width:100%;height:42px}",
    ".sapa{text-align:center;color:#7B1E2B;font-family:Georgia,serif;font-style:italic;margin:16px 0 4px;font-size:17px}",
    ".garis{text-align:center;color:#7B1E2B;letter-spacing:10px;margin:2px 0 10px;font-size:13px}",
    "[data-testid=stFileUploader] section{border:2px dashed #7B1E2B;border-radius:16px;background:#FBF1F2}",
    "[data-testid=stFileUploader] button{background:#7B1E2B;color:#fff;border:none;border-radius:10px}",
    "[data-testid=stFileUploader] button:hover{background:#5A1420;color:#fff}",
    ".hasil{border-radius:20px;padding:24px 18px;text-align:center;margin-top:14px}",
    ".dup{background:linear-gradient(135deg,#5A1420,#7B1E2B);color:#fff;box-shadow:0 8px 22px rgba(123,30,43,.3)}",
    ".unik{background:#fff;color:#7B1E2B;border:3px solid #7B1E2B}",
    ".lab{font-family:Georgia,serif;font-size:38px;font-weight:700;letter-spacing:1px}",
    ".skor{font-size:16px;margin:6px 0 10px}",
    ".bar{position:relative;height:12px;border-radius:8px;background:rgba(123,30,43,.15);margin:8px auto;max-width:420px;overflow:visible}",
    ".dup .bar{background:rgba(255,255,255,.25)}",
    ".fill{height:12px;border-radius:8px;background:#7B1E2B}",
    ".dup .fill{background:#fff}",
    ".tick{position:absolute;top:-5px;width:3px;height:22px;background:#F4A300;border-radius:2px}",
    ".ket{font-size:12px;opacity:.85}",
    ".info{margin-top:10px;font-size:16px}",
    ".langkah{display:flex;flex-wrap:wrap;gap:10px;margin-top:6px}",
    ".l{flex:1;min-width:190px;background:#FBF1F2;border-radius:14px;padding:12px 14px;display:flex;gap:10px;align-items:center;color:#3b1a20;font-size:14px}",
    ".l b{background:#7B1E2B;color:#fff;border-radius:50%;width:28px;height:28px;display:grid;place-items:center;flex:none}",
    ".foot{text-align:center;color:#7B1E2B;font-family:Georgia,serif;margin-top:26px;font-size:14px;border-top:2px solid #FBF1F2;padding-top:14px}",
    "</style>",
])
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    "<div class='hero'><span class='tag'>EXPO KELOMPOK 13</span>"
    "<div class='ikon'>🥁 🌴 🎶</div>"
    "<div class='judul'>Deteksi Rekaman Duplikat<br>Lagu Ambon</div>"
    "<p class='sub'>Ambon Manise · Audio Fingerprinting (Chromaprint)</p>"
    "<svg class='gelombang' viewBox='0 0 1440 80' preserveAspectRatio='none'>"
    "<path d='M0,40 C240,80 480,0 720,30 C960,60 1200,10 1440,40 L1440,80 L0,80 Z' fill='#FFFFFF'/></svg></div>"
    "<div class='sapa'>Unggah satu lagu, kami cek apakah sudah ada di dataset.</div>"
    "<div class='garis'>◆ ◆ ◆</div>",
    unsafe_allow_html=True)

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
        skor = max(0.0, min(1.0, float(r["skor_kemiripan"])))
        amb = max(0.0, min(1.0, float(r["ambang"])))
        bar = ("<div class='bar'><div class='fill' style='width:" + format(skor * 100, ".1f") + "%'></div>"
               "<div class='tick' style='left:" + format(amb * 100, ".1f") + "%'></div></div>"
               "<div class='ket'>garis emas = ambang duplikat (" + format(amb, ".3f") + ")</div>")
        if dup:
            info = "Mirip dengan: <b>" + html.escape(str(r["judul_cocok"])) + "</b>"
            st.markdown("<div class='hasil dup'><div class='lab'>🔴 DUPLIKAT</div>"
                        "<div class='skor'>skor kemiripan <b>" + format(skor, ".3f") + "</b></div>" + bar +
                        "<div class='info'>" + info + "</div></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='hasil unik'><div class='lab'>✓ UNIK</div>"
                        "<div class='skor'>skor kemiripan tertinggi <b>" + format(skor, ".3f") + "</b></div>" + bar +
                        "<div class='info'>Belum ada lagu yang cukup mirip di dataset.</div></div>", unsafe_allow_html=True)

st.markdown(
    "<div style='height:18px'></div>"
    "<div class='langkah'>"
    "<div class='l'><b>1</b>Unggah rekaman lagu</div>"
    "<div class='l'><b>2</b>Dibuat sidik jari audio</div>"
    "<div class='l'><b>3</b>Dibandingkan dengan dataset lagu Ambon</div></div>"
    "<div class='foot'>Ambon Manise · EXPO Kelompok 13</div>",
    unsafe_allow_html=True)
