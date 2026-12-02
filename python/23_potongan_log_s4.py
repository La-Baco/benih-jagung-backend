"""Gambar potongan log pelatihan model sistem (epoch terbaik sampai early stopping) untuk BAB IV.

Format baris sama dengan Lampiran Log Pelatihan (16_lampiran_naskah.py), angka diambil apa adanya dari
riwayat_<S>.csv hasil Google Colab. Latar hitam, huruf putih.
Argumen: berkas PNG tujuan.
"""

import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import config

COLAB = Path(r"D:\SKRIPSI\hasil_pelatihan_colab_s1-s4")
SKENARIO = config.SKENARIO_SISTEM.upper()

with open(COLAB / f"riwayat_{SKENARIO}.csv", encoding="utf-8") as f:
    r = list(csv.DictReader(f))
terbaik = min(range(len(r)), key=lambda i: float(r[i]["val_loss"]))

baris = ["Epoch   acc     loss    val_acc val_loss"]
for i in range(terbaik, len(r)):
    b = r[i]
    baris.append(f"{int(b['epoch']) + 1:>3}/100 {float(b['accuracy']):.4f}  {float(b['loss']):.4f}  "
                 f"{float(b['val_accuracy']):.4f}  {float(b['val_loss']):.4f}{'  *' if i == terbaik else ''}")

huruf = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 40)
tinggi_baris, tepi = 54, 36
lebar = int(max(huruf.getlength(s) for s in baris)) + 2 * tepi
citra = Image.new("RGB", (lebar, len(baris) * tinggi_baris + 2 * tepi - 10), "black")
gambar = ImageDraw.Draw(citra)
for k, s in enumerate(baris):
    gambar.text((tepi, tepi + k * tinggi_baris), s, font=huruf, fill="white")
citra.save(sys.argv[1])
print(sys.argv[1], citra.size, "epoch terbaik", terbaik + 1, "berhenti", len(r))
