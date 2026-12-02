"""Menyusun akhir/lampiran.tex naskah LaTeX dari berkas di folder bukti (lihat 15_gambar_naskah_besar.py).

Argumen: folder latex naskah (berisi gambar/lampiran).
"""

import csv
import re
import sys
from pathlib import Path

import config

LATEX = Path(sys.argv[1])
FOLDER = LATEX / "gambar" / "lampiran"
BUKTI = config.FOLDER_BUKTI
COLAB = Path(r"D:\SKRIPSI\hasil_pelatihan_colab_s1-s4")          # hasil pelatihan Google Colab, 27 November 2026
DOK = Path(r"D:\SKRIPSI\DOKUMENTASI_BLACKBOX")

NAMA_SKENARIO = {"s1": "S1 (3 blok, \\asing{batch} 16)", "s2": "S2 (3 blok, \\asing{batch} 32)",
                 "s3": "S3 (4 blok, \\asing{batch} 16)", "s4": "S4 (4 blok, \\asing{batch} 32)"}
ASING = {"login", "logout", "website", "black", "box", "dashboard", "email", "png", "jpeg", "webp", "reset"}


def keterangan(nama):
    """'android_07b_galeri_jpeg_hasil.png' -> 'Skenario 7: galeri jpeg hasil'"""
    m = re.match(r"(?:android|web)_(\d+)([a-z]?)_(.+)\.png", nama)
    no, bagian, isi = int(m.group(1)), m.group(2), m.group(3).replace("_", " ")
    kata = []
    for k in isi.split():
        if k == "email":
            k = "e-mail"
        kata.append(f"\\asing{{{k}}}" if k in ASING or k == "e-mail" else k)
    return f"Skenario {no}{bagian}: " + " ".join(kata)


def kisi(berkas, kolom, lebar, isi=0.95):
    baris = []
    for i in range(0, len(berkas), kolom):
        sel = []
        for p in berkas[i:i + kolom]:
            sel.append(f"\\begin{{minipage}}[t]{{{lebar}\\textwidth}}\\centering\n"
                       f"\\fbox{{\\includegraphics[width={isi}\\linewidth]{{gambar/lampiran/{p.name}}}}}\\\\[2pt]\n"
                       f"{{\\footnotesize {keterangan(p.name)}}}\n\\end{{minipage}}")
        # jarak tetap antarbaris (lingkungan center menambah jarak besar di atas dan bawah)
        baris.append("\\par\\noindent{\\centering\n" + "\\hfill\n".join(sel) + "\n\\par}\\vspace{6pt}")
    return "\n".join(baris)


def tabel_evaluasi():
    with open(BUKTI / "05_evaluasi" / "semua_skenario" / "evaluasi_semua_skenario.csv", encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    label = [("jumlah_parameter", "Jumlah parameter"), ("epoch_terbaik", "\\asing{Epoch} terbaik"),
             ("akurasi_latih", "Akurasi latih"), ("loss_latih", "\\asing{Loss} latih"),
             ("akurasi_validasi", "Akurasi validasi"), ("loss_validasi", "\\asing{Loss} validasi"),
             ("uji_tp", "TP uji"), ("uji_fn", "FN uji"), ("uji_fp", "FP uji"), ("uji_tn", "TN uji"),
             ("akurasi_uji", "Akurasi uji"), ("presisi_uji", "Presisi uji"), ("recall_uji", "\\asing{Recall} uji"),
             ("f1_uji", "F1-\\asing{score} uji"), ("loss_uji", "\\asing{Loss} uji"),
             ("ece_uji", "\\asing{Expected calibration error} uji"), ("skor_rata_uji", "Rata-rata skor kepercayaan uji"),
             ("uji_skor_tampil_99_99", "Citra uji dengan skor tampil 99,99\\%"),
             ("uji_salah_dengan_skor_95", "Salah prediksi dengan skor $\\geq$ 95\\%"),
             ("selisih_akurasi_latih_uji", "Selisih akurasi latih dan uji"),
             ("rasio_loss_uji_latih", "Rasio \\asing{loss} uji terhadap latih")]
    baris = []
    for kunci, nama in label:
        nilai = []
        for d in data:
            v = d[kunci]
            if kunci == "jumlah_parameter":
                v = f"{int(v):,}".replace(",", ".")
            else:
                v = v.replace(".", ",")
            nilai.append(v)
        baris.append(f"{nama} & " + " & ".join(nilai) + " \\\\ \\hline")
    kepala = "\\rowcolor{abuheader}\\textbf{Ukuran} & \\textbf{S1} & \\textbf{S2} & \\textbf{S3} & \\textbf{S4} \\\\ \\hline"
    return ("{\\setlength{\\tabcolsep}{4bp}\\isitabel\n\\begin{longtable}{|L{134bp}|>{\\centering\\arraybackslash}p{56bp}|"
            ">{\\centering\\arraybackslash}p{56bp}|>{\\centering\\arraybackslash}p{56bp}|>{\\centering\\arraybackslash}p{56bp}|}\n"
            "\\hline\n" + kepala + "\n\\endfirsthead\n\\hline\n" + kepala + "\n\\endhead\n" + "\n".join(baris) +
            "\n\\end{longtable}}\n\\ketlampiran{Sumber: bukti/05\\_evaluasi/semua\\_skenario/evaluasi\\_semua\\_skenario.csv. "
            "Nilai akurasi, presisi, \\asing{recall}, dan F1 ditulis sebagai proporsi (1 = 100\\%).}")


def log_pelatihan():
    """Riwayat per epoch hasil pelatihan Google Colab (riwayat_S*.csv dari CSVLogger), angka tidak diubah."""
    isi = ["Log berikut diambil dari berkas riwayat pelatihan Google Colab (\\texttt{riwayat\\_S1.csv} sampai "
           "\\texttt{riwayat\\_S4.csv}). Setiap baris memuat nomor \\asing{epoch}, akurasi dan \\asing{loss} data latih, "
           "serta akurasi dan \\asing{loss} data validasi. Tanda * menandai \\asing{epoch} dengan \\asing{loss} validasi "
           "terendah, yaitu bobot yang dipakai setelah \\asing{early stopping}.\n"]
    for s in config.SKENARIO:
        with open(COLAB / f"riwayat_{s.upper()}.csv", encoding="utf-8") as f:
            r = list(csv.DictReader(f))
        terbaik = min(range(len(r)), key=lambda i: float(r[i]["val_loss"]))
        keluar = ["Epoch   acc     loss    val_acc val_loss"]
        for i, b in enumerate(r):
            keluar.append(f"{int(b['epoch']) + 1:>3}/100 {float(b['accuracy']):.4f}  {float(b['loss']):.4f}  "
                          f"{float(b['val_accuracy']):.4f}  {float(b['val_loss']):.4f}{'  *' if i == terbaik else ''}")
        isi.append(f"\\par\\Needspace{{6\\baselineskip}}\\noindent\\textbf{{Skenario {NAMA_SKENARIO[s]}}}\\par\\nopagebreak\n"
                   "{\\fontsize{8bp}{9.6bp}\\selectfont\\begin{verbatim}\n" + "\n".join(keluar) + "\n\\end{verbatim}}")
    return "\n".join(isi)


def potong_kartu(citra, tepi=24):
    """Halaman login/lupa sandi website: buang latar kosong di sekitar kotak isian supaya terbaca saat dicetak."""
    import numpy as np
    latar = np.array([239, 244, 243])                      # warna latar halaman (BGR)
    beda = np.abs(citra.astype(int) - latar).sum(axis=2) > 24
    ys, xs = np.where(beda)
    y0, y1 = max(ys.min() - tepi, 0), min(ys.max() + tepi, citra.shape[0])
    x0, x1 = max(xs.min() - tepi, 0), min(xs.max() + tepi, citra.shape[1])
    return citra[y0:y1, x0:x1]


def salin_gambar():
    """Kurva Colab ke gambar/lampiran; screenshot black box ke gambar/blackbox (dipakai Subbab Hasil Black Box Testing BAB IV)."""
    import shutil
    import cv2
    FOLDER.mkdir(parents=True, exist_ok=True)
    for lama in list(FOLDER.glob("android_*.png")) + list(FOLDER.glob("web_*.png")):
        lama.unlink()
    for s in config.SKENARIO:
        shutil.copy(COLAB / f"kurva_{s.upper()}.png", FOLDER / f"kurva_{s}.png")

    BB = LATEX / "gambar" / "blackbox"
    BB.mkdir(parents=True, exist_ok=True)
    for lama in BB.glob("*.png"):
        lama.unlink()
    # Android: uji ke server 27 Nov (1-6, 10, 11) dan 22 Nov (7-9); bilah status dan navigasi HP dipotong.
    for p in sorted((DOK / "PENGUJIAN_ULANG_ANDROID_SERVER").glob("[0-9]*.png")):
        cv2.imwrite(str(BB / f"android_{p.name}"), cv2.imread(str(p))[110:2250])
    # Website: uji ulang 2 Desember 2026 pada website hasil revisi (12_black_box_web.py).
    for p in sorted((BUKTI / "10_black_box" / "web").glob("[0-9]*.png")):
        citra = cv2.imread(str(p))
        halaman_tamu = (citra[:, :230] == citra[0, 0]).all()   # tanpa menu samping = halaman login/lupa sandi
        cv2.imwrite(str(BB / f"web_{p.name}"), potong_kartu(citra) if halaman_tamu else citra)


def main():
    salin_gambar()
    bagian = ["% Dibuat otomatis oleh source_code/python/16_lampiran_naskah.py dari folder bukti. Jangan disunting manual.\n"]

    isi = ["\\lampiran{Kurva Pelatihan dan \\asing{Confusion Matrix} Data Uji Setiap Skenario}{lamp:kurva}"]
    for s in config.SKENARIO:
        # kurva dan confusion matrix berdampingan, satu baris per skenario
        isi.append(f"\\par\\Needspace{{6.5\\baselineskip}}\\noindent\\textbf{{Skenario {NAMA_SKENARIO[s]}}}\\par\\nopagebreak\n"
                   f"\\noindent\\begin{{minipage}}[c]{{0.70\\textwidth}}\\includegraphics[width=\\linewidth]{{gambar/lampiran/kurva_{s}.png}}\\end{{minipage}}\\hfill\n"
                   f"\\begin{{minipage}}[c]{{0.27\\textwidth}}\\includegraphics[width=\\linewidth]{{gambar/lampiran/cm_uji_{s}.png}}\\end{{minipage}}\\par\\vspace{{8pt}}")
    bagian.append("\n".join(isi))

    bagian.append("\\lampiran{Log Pelatihan Setiap Skenario}{lamp:logpelatihan}\n" + log_pelatihan())

    bagian.append("\\lampiran{Hasil Evaluasi Keempat Skenario}{lamp:evaluasi}\n" + tabel_evaluasi())

    # Screenshot black box tidak lagi dilampirkan: semuanya ditampilkan di Subbab Hasil Black Box Testing BAB IV.

    (LATEX / "akhir" / "lampiran.tex").write_text("\n\n".join(bagian) + "\n", encoding="utf-8")
    print("lampiran.tex selesai; gambar black box:", len(list((LATEX / "gambar" / "blackbox").glob("*.png"))))

if __name__ == "__main__":
    main()
