"""Waktu klasifikasi satu citra lewat REST API layanan Flask (/predict) dengan model sistem S4.

20 foto asli acak (seed 27) dari data uji dikirim satu per satu; waktu diukur dari permintaan
dikirim sampai respons diterima. Hasil: bukti/05_evaluasi/semua_skenario/log_waktu_klasifikasi_s4.txt
"""

import csv
import random
import time
from datetime import date

import requests

import config

# Port 5001: salinan layanan yang baru dijalankan sehingga memuat model_akhir.keras (S4) terbaru.
ALAMAT = "http://127.0.0.1:5001/predict"
ASLI = {"1": "layak_tanam", "0": "tidak_layak_tanam"}


def main():
    with open(config.FOLDER_BUKTI / "05_evaluasi" / "semua_skenario" / "prediksi_uji_s4.csv", encoding="utf-8") as f:
        uji = list(csv.DictReader(f))
    pilih = random.Random(27).sample(uji, 20)
    waktu, sama = [], 0
    for b in pilih:
        path = config.FOLDER_DATASET / ASLI[b["label"]] / b["berkas"].replace(".png", ".jpg")
        with open(path, "rb") as berkas:
            mulai = time.perf_counter()
            r = requests.post(ALAMAT, files={"file": (path.name, berkas, "image/jpeg")}, timeout=60)
            waktu.append(time.perf_counter() - mulai)
        kelas = "Layak" if b["prediksi"] == "1" else "Tidak Layak"
        sama += r.json().get("prediksi") == kelas
    teks = [f"Waktu klasifikasi lewat REST API Flask /predict (model S4), laptop pengembangan, {date.today():%d %B %Y}",
            "20 citra asli acak (seed 27) dari data uji",
            "Waktu per citra (detik): " + ", ".join(f"{w:.3f}" for w in waktu),
            f"Rata-rata {sum(waktu) / len(waktu):.3f} s, minimum {min(waktu):.3f} s, maksimum {max(waktu):.3f} s; "
            f"kelas sama dengan evaluasi {sama}/20"]
    print("\n".join(teks))
    (config.FOLDER_BUKTI / "05_evaluasi" / "semua_skenario" / "log_waktu_klasifikasi_s4.txt").write_text(
        "\n".join(teks) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
