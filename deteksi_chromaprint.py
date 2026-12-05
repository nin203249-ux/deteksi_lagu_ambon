"""deteksi_chromaprint.py - Deteksi lagu duplikat dengan Audio Fingerprinting (Chromaprint).

Pemakaian sebagai fungsi:
    from deteksi_chromaprint import deteksi_audio
    hasil = deteksi_audio("lagu_baru.mp3")

Hasil (dict): status ("ok"/"error"), keputusan ("duplikat"/"unik"), skor_kemiripan (0..1),
              id_lagu_cocok, judul_cocok (None bila unik), ambang, pesan (bila error), peringatan (bila database kosong).
Terminal : python deteksi_chromaprint.py lagu_baru.mp3
Syarat   : database_referensi.pkl satu folder dengan skrip; fpcalc (apt install libchromaprint-tools); numpy.
"""
import os, sys, json, pickle, subprocess
import numpy as np

_DIR = os.path.dirname(os.path.abspath(__file__))
_PC = np.array([bin(i).count("1") for i in range(65536)], dtype=np.uint8)
_DB = {}


def _fingerprint(path, sec):
    try:
        r = subprocess.run(["fpcalc", "-raw", "-length", str(sec), path], capture_output=True, text=True, timeout=180)
    except FileNotFoundError:
        raise RuntimeError("fpcalc belum terpasang (apt install libchromaprint-tools)")
    for line in r.stdout.splitlines():
        if line.startswith("FINGERPRINT=") and line[12:].strip():
            return (np.array(line[12:].split(","), dtype=np.int64) & 0xFFFFFFFF).astype(np.uint32)
    raise RuntimeError("sidik jari gagal dibuat (bukan audio, rusak, atau terlalu pendek)")


def _similarity(a, b, max_shift, min_overlap):
    need, best = max(int(min_overlap * min(len(a), len(b))), 1), 0.0
    for s in range(-max_shift, max_shift + 1):
        x, y = (a[s:], b) if s >= 0 else (a, b[-s:])
        L = min(len(x), len(y))
        if L >= need:
            z = x[:L] ^ y[:L]
            best = max(best, 1 - (_PC[z & 0xFFFF].astype(int).sum() + _PC[z >> 16].astype(int).sum()) / (32.0 * L))
    return float(best)


def deteksi_audio(audio_path, db_path=None, exclude_id=None):
    """Terima SATU berkas audio -> keputusan duplikat/unik, skor kemiripan, dan ID lagu yang cocok.
    exclude_id: ID lagu di database yang diabaikan (untuk menguji lagu yang sudah ada di database)."""
    try:
        if not os.path.isfile(str(audio_path)) or os.path.getsize(audio_path) == 0:
            return {"status": "error", "pesan": "berkas audio tidak ditemukan / kosong: " + str(audio_path)}
        path = db_path or os.path.join(_DIR, "database_referensi.pkl")
        if path not in _DB:
            with open(path, "rb") as f:
                _DB[path] = pickle.load(f)
        db = _DB[path]
        if not isinstance(db, dict) or not isinstance(db.get("lagu"), dict) or "threshold" not in db:
            return {"status": "error", "pesan": "format database referensi tidak valid"}
        fp = _fingerprint(audio_path, db["fp_sec"])
        if len(fp) < 50:
            return {"status": "error", "pesan": "audio terlalu pendek (kurang dari ~6 detik)"}
        kand = {i: v for i, v in db["lagu"].items() if i != exclude_id and v.get("fp") is not None and len(v["fp"]) > 0}
        if not kand:   # database kosong / semua kandidat dikeluarkan: tidak ada pembanding
            return {"status": "ok", "keputusan": "unik", "skor_kemiripan": 0.0, "id_lagu_cocok": None, "judul_cocok": None,
                    "ambang": db["threshold"], "peringatan": "tidak ada lagu pembanding di database; lagu dianggap unik"}
        skor = {i: _similarity(fp, v["fp"], db["max_shift"], db["min_overlap"]) for i, v in kand.items()}
        terbaik = max(skor, key=skor.get)
        dup = skor[terbaik] >= db["threshold"]
        return {"status": "ok", "keputusan": "duplikat" if dup else "unik", "skor_kemiripan": round(skor[terbaik], 4),
                "id_lagu_cocok": terbaik if dup else None, "judul_cocok": db["lagu"][terbaik]["judul"] if dup else None,
                "ambang": db["threshold"]}
    except Exception as e:
        return {"status": "error", "pesan": type(e).__name__ + ": " + str(e)[:150]}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Pemakaian: python deteksi_chromaprint.py <berkas_audio>")
    h = deteksi_audio(sys.argv[1])
    print(json.dumps(h, ensure_ascii=False, indent=2))
    sys.exit(0 if h["status"] == "ok" else 2)
