"""Black box testing aplikasi Android hasil revisi sistem 2 Desember 2026.

Fitur yang diuji: pencarian di halaman Riwayat dan Ubah kata sandi di halaman Akun.
Dijalankan pada HP asli lewat ADB (alat bantu dari 13_hp.py). Aplikasi uji di-build dengan
API_URL=http://127.0.0.1:8000/api dan terhubung ke Laravel di laptop lewat "adb reverse tcp:8000 tcp:8000",
karena server VPS belum memuat revisi ini. Kata sandi petani dikembalikan ke semula di akhir pengujian
(lewat halaman Ubah kata sandi juga).

Hasil: bukti/10_black_box/android_revisi/ (screenshot dan hasil_black_box_android_revisi.json).
"""

import email
import importlib
import json
import re
import time
from email import policy

import config

hp = importlib.import_module("13_hp")
FOLDER = config.FOLDER_BUKTI / "10_black_box" / "android_revisi"
LOG_LARAVEL = config.FOLDER_PYTHON.parent / "laravel" / "storage" / "logs" / "laravel.log"
PAKET = "id.web.synvorateknologiindonesia.benih_jagung"
PETANI, SANDI, SANDI_BARU = "petani@benih.test", "12345678", "petanirevisi1"

hasil = []


def foto(nama):
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / nama).write_bytes(hp.adb("exec-out", "screencap", "-p", biner=True))


def catat(no, fungsi, skenario, harapan, teramati, sesuai, nama_gambar):
    if nama_gambar:
        foto(nama_gambar)
    hasil.append({"no": no, "fungsi": fungsi, "skenario": skenario, "harapan": harapan,
                  "teramati": teramati, "hasil": "Sesuai" if sesuai else "Tidak sesuai", "screenshot": nama_gambar})
    print(f"{no:>2}. {'SESUAI' if sesuai else 'TIDAK SESUAI':<12} {fungsi}: {teramati}")


def keyboard_tampil():
    return "mInputShown=true" in hp.adb("shell", "dumpsys", "input_method")


def tutup_keyboard():
    # Tombol Kembali hanya ditekan bila keyboard tampil; kalau tidak, tombol itu menutup halaman.
    if keyboard_tampil():
        hp.adb("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(0.8)


def simpul():
    return hp.simpul()


def cari(teks, kelas=None, mirip=False):
    for n in simpul():
        cocok = (teks in n["teks"]) if mirip else (n["teks"] == teks or n["teks"].split("\n")[0] == teks)
        if cocok and (kelas is None or n["kelas"].endswith(kelas)):
            return n
    return None


def ketuk(teks, kelas=None, mirip=False):
    n = cari(teks, kelas, mirip)
    if not n:
        raise RuntimeError(f"tidak ditemukan: {teks}")
    hp.ketuk_titik(*n["tengah"])


def tunggu(teks, detik=20, mirip=True, kelas=None):
    batas = time.time() + detik
    while time.time() < batas:
        if cari(teks, kelas, mirip):
            return True
        time.sleep(0.8)
    return False


def isi(urutan, teks):
    kolom = [n for n in simpul() if n["isian"]][urutan]
    hp.ketuk_titik(*kolom["tengah"])
    hp.adb("shell", "input", "keyevent", "KEYCODE_MOVE_END")
    for _ in range(max(20, len(kolom["teks"]) + 5)):
        hp.adb("shell", "input", "keyevent", "KEYCODE_DEL")
    if teks:
        hp.adb("shell", "input", "text", teks.replace(" ", "%s"))


def hasil_riwayat():
    """Kelas hasil (Layak / Tidak Layak) pada baris riwayat yang tampil di layar."""
    kelas = []
    for n in simpul():
        baris = n["teks"].split("\n")
        if baris[0] in ("Layak", "Tidak Layak") and any(b.startswith("Skor kepercayaan") for b in baris):
            kelas.append(baris[0])
    return kelas


def email_terakhir(subjek, setelah):
    isi_log = LOG_LARAVEL.read_bytes()[setelah:].decode("utf-8", errors="replace")
    for b in reversed(re.split(r"\n(?=\[\d{4}-\d{2}-\d{2} )", isi_log)):
        if f"Subject: {subjek}" in b:
            return email.message_from_string(b.split("local.DEBUG: ", 1)[1], policy=policy.default)
    return None


def ubah_sandi(lama, baru, konfirmasi):
    isi(0, lama)
    isi(1, baru)
    isi(2, konfirmasi)
    tutup_keyboard()
    ketuk("Simpan kata sandi", "Button")


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    sandi_petani = SANDI
    try:
        # 1. Login petani (aplikasi uji terhubung ke Laravel di laptop)
        hp.adb("shell", "am", "force-stop", PAKET)
        hp.adb("shell", "monkey", "-p", PAKET, "-c", "android.intent.category.LAUNCHER", "1")
        time.sleep(3)
        if cari("Masuk", "Button"):
            isi(0, PETANI)
            isi(1, SANDI)
            tutup_keyboard()
            ketuk("Masuk", "Button")
        masuk = tunggu("Beranda", 25)
        catat(1, "Login", "Petani masuk dengan email dan kata sandi benar", "Beranda tampil",
              "Beranda tampil" if masuk else "Beranda tidak tampil", masuk, "01_beranda.png")

        # 2-5. Pencarian riwayat
        ketuk("Riwayat", "Button")
        tunggu("Skor kepercayaan", 20)
        awal = hasil_riwayat()
        catat(2, "Riwayat", "Membuka halaman Riwayat", "Kolom pencarian tampil di atas daftar riwayat",
              f"kolom pencarian: {'ada' if [n for n in simpul() if n['isian']] else 'tidak ada'}; baris tampil: {', '.join(awal)}",
              bool([n for n in simpul() if n["isian"]]) and bool(awal), "02_riwayat_pencarian.png")

        isi(0, "tidak layak")
        time.sleep(2.5)
        tutup_keyboard()
        kelas = hasil_riwayat()
        catat(3, "Riwayat", "Mengetik \"tidak layak\" di kolom pencarian", "Hanya riwayat Tidak Layak yang tampil",
              f"baris tampil: {', '.join(kelas)}", bool(kelas) and set(kelas) == {"Tidak Layak"},
              "03_cari_tidak_layak.png")

        isi(0, "layak")
        time.sleep(2.5)
        tutup_keyboard()
        kelas = hasil_riwayat()
        catat(4, "Riwayat", "Mengetik \"layak\" di kolom pencarian", "Hanya riwayat Layak yang tampil",
              f"baris tampil: {', '.join(kelas)}", bool(kelas) and set(kelas) == {"Layak"}, "04_cari_layak.png")

        isi(0, "01/01/2020")
        time.sleep(2.5)
        tutup_keyboard()
        pesan = cari("Tidak ada riwayat yang cocok", mirip=True)
        catat(5, "Riwayat", "Mencari tanggal yang tidak memiliki riwayat (01/01/2020)",
              "Muncul keterangan tidak ada riwayat yang cocok", f"pesan: {pesan['teks'] if pesan else '-'}",
              bool(pesan) and not hasil_riwayat(), "05_cari_tidak_ada.png")

        ketuk("Hapus pencarian", mirip=False)
        time.sleep(2.5)
        tutup_keyboard()
        kelas = hasil_riwayat()
        catat(6, "Riwayat", "Menekan tombol hapus pencarian (X)", "Semua riwayat tampil kembali",
              f"baris tampil: {', '.join(kelas)}", set(kelas) == {"Layak", "Tidak Layak"}, "06_hapus_pencarian.png")

        # 7-10. Ubah kata sandi
        ketuk("Akun", "Button")
        tunggu("Ubah kata sandi", 15)
        catat(7, "Akun", "Membuka halaman Akun", "Tombol Ubah kata sandi tampil",
              f"tombol: {'ada' if cari('Ubah kata sandi', 'Button') else 'tidak ada'}",
              bool(cari("Ubah kata sandi", "Button")), "07_akun.png")

        ketuk("Ubah kata sandi", "Button")
        tunggu("Simpan kata sandi", 10)
        foto("08a_halaman_ubah_sandi.png")
        isi(1, "pendek")
        isi(2, "lain")
        tutup_keyboard()
        ketuk("Simpan kata sandi", "Button")
        time.sleep(1)
        pesan = [t for t in ("Kata sandi lama wajib diisi.", "Kata sandi baru minimal 8 karakter.",
                             "Konfirmasi kata sandi baru tidak sama.") if cari(t)]
        catat(8, "Ubah kata sandi", "Kata sandi lama kosong, kata sandi baru terlalu pendek, konfirmasi berbeda",
              "Muncul pesan pada setiap kolom", "pesan: " + "; ".join(pesan), len(pesan) == 3,
              "08b_validasi_isian.png")

        ubah_sandi("salahsekali1", SANDI_BARU, SANDI_BARU)
        tunggu("Kata sandi lama salah.", 15)
        ada = cari("Kata sandi lama salah.")
        catat(9, "Ubah kata sandi", "Kata sandi lama salah (diperiksa server)", "Muncul pesan kata sandi lama salah",
              f"pesan: {ada['teks'] if ada else '-'}", bool(ada), "09_sandi_lama_salah.png")

        posisi_log = LOG_LARAVEL.stat().st_size
        ubah_sandi(SANDI, SANDI_BARU, SANDI_BARU)
        berhasil = tunggu("Kata sandi berhasil diubah.", 15)
        foto("10a_sandi_berhasil_diubah.png")
        sandi_petani = SANDI_BARU
        surat = email_terakhir("Kata sandi akun Anda telah diubah", posisi_log)

        # Keluar lalu masuk dengan kata sandi baru.
        ketuk("Logout", "Button")
        ketuk("Keluar", "Button")
        tunggu("Masuk", 10, kelas="Button")
        isi(0, PETANI)
        isi(1, SANDI_BARU)
        tutup_keyboard()
        ketuk("Masuk", "Button")
        masuk_lagi = tunggu("Beranda", 25)
        catat(10, "Ubah kata sandi", "Kata sandi lama benar, kata sandi baru dan konfirmasi sama, lalu login ulang",
              "Kata sandi tersimpan, email pemberitahuan dikirim, dan login dengan kata sandi baru berhasil",
              f"pesan berhasil: {'tampil' if berhasil else 'tidak tampil'}; email pemberitahuan: "
              f"{'ada (kepada ' + surat['To'] + ')' if surat else 'tidak ada'}; login dengan kata sandi baru: "
              f"{'berhasil' if masuk_lagi else 'gagal'}",
              berhasil and bool(surat) and masuk_lagi, "10b_login_sandi_baru.png")
    finally:
        if sandi_petani != SANDI:
            # Kembalikan kata sandi petani lewat halaman yang sama.
            ketuk("Akun", "Button")
            tunggu("Ubah kata sandi", 15)
            ketuk("Ubah kata sandi", "Button")
            tunggu("Simpan kata sandi", 10)
            ubah_sandi(sandi_petani, SANDI, SANDI)
            if tunggu("Kata sandi berhasil diubah.", 15):
                print("Kata sandi petani dikembalikan ke semula.")
            else:
                print("PERINGATAN: kata sandi petani masih", sandi_petani)

    (FOLDER / "hasil_black_box_android_revisi.json").write_text(json.dumps(hasil, ensure_ascii=False, indent=2),
                                                                encoding="utf-8")
    sesuai = sum(h["hasil"] == "Sesuai" for h in hasil)
    print(f"\n{sesuai} dari {len(hasil)} skenario sesuai. Hasil: {FOLDER}")


if __name__ == "__main__":
    main()
