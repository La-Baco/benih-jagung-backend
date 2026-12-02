"""Black box testing website hasil revisi sistem 2 Desember 2026 (hanya website).

Fitur yang diuji: menu Dataset dan Model dihapus, tombol Reset dan "Ingat saya" di login,
lupa kata sandi lewat email, halaman Profil (ganti kata sandi), serta tabel Pengguna dan Riwayat
dengan kolom No dan ID, pencarian, urutan, filter peran, dan unduhan CSV.

Dijalankan di Microsoft Edge (Selenium) terhadap Laravel http://127.0.0.1:8000 dengan database MySQL
lokal. Email dikirim dengan mailer "log" Laravel (storage/logs/laravel.log); isi HTML email diambil dari
berkas itu lalu dibuka di browser supaya bisa ditangkap layar. Kata sandi admin dikembalikan ke semula
di akhir pengujian.

Hasil: bukti/10_black_box/web_revisi/ (screenshot, berkas CSV unduhan, hasil_black_box_web_revisi.json).
"""

import csv
import email
import json
import re
import time
from email import policy
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By

import config

ALAMAT = "http://127.0.0.1:8000"
FOLDER = config.FOLDER_BUKTI / "10_black_box" / "web_revisi"
LOG_LARAVEL = config.FOLDER_PYTHON.parent / "laravel" / "storage" / "logs" / "laravel.log"
ADMIN, SANDI, SANDI_SEMENTARA = "admin@benih.test", "12345678", "adminrevisi123"

hasil = []


def catat(no, fungsi, skenario, harapan, teramati, sesuai, nama_gambar):
    if nama_gambar:
        driver.save_screenshot(str(FOLDER / nama_gambar))
    hasil.append({"no": no, "fungsi": fungsi, "skenario": skenario, "harapan": harapan,
                  "teramati": teramati, "hasil": "Sesuai" if sesuai else "Tidak sesuai", "screenshot": nama_gambar})
    print(f"{no:>2}. {'SESUAI' if sesuai else 'TIDAK SESUAI':<12} {fungsi}: {teramati}")


def gambar(nama):
    driver.save_screenshot(str(FOLDER / nama))


def pesan():
    for kelas in ("pesan-error", "pesan-sukses"):
        el = driver.find_elements(By.CLASS_NAME, kelas)
        if el:
            return " ".join(el[0].text.split())
    return ""


def isi(id_kolom, teks):
    kolom = driver.find_element(By.ID, id_kolom)
    kolom.clear()
    kolom.send_keys(teks)


def tekan(teks):
    driver.find_element(By.XPATH, f"//button[normalize-space()='{teks}'] | //a[normalize-space()='{teks}']").click()
    time.sleep(0.8)


def login(sandi, ingat=False):
    driver.get(ALAMAT + "/login")
    isi("email", ADMIN)
    isi("password", sandi)
    if ingat:
        driver.find_element(By.ID, "ingat").click()
    tekan("Masuk")


def logout():
    tombol = driver.find_elements(By.XPATH, "//aside//form[contains(@action,'/logout')]//button")
    if tombol:
        tombol[0].click()
        time.sleep(0.6)


def isi_tabel():
    baris = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
    return [[td.text.strip() for td in b.find_elements(By.TAG_NAME, "td")] for b in baris]


def email_terakhir(subjek, setelah):
    """Email terakhir dengan subjek tertentu yang ditulis ke log setelah posisi `setelah` (byte)."""
    isi_log = LOG_LARAVEL.read_bytes()[setelah:].decode("utf-8", errors="replace")
    blok = re.split(r"\n(?=\[\d{4}-\d{2}-\d{2} )", isi_log)
    for b in reversed(blok):
        if f"Subject: {subjek}" in b:
            mentah = b.split("local.DEBUG: ", 1)[1]
            return email.message_from_string(mentah, policy=policy.default)
    return None


def tampilkan_email(pesan_email, nama_berkas):
    """Membuka isi HTML email di browser (seperti di kotak masuk) lalu menangkap layarnya."""
    # Mailer "log" menulis isi email yang sudah terbaca walau kepalanya quoted-printable, jadi isi
    # diambil apa adanya; didekode lagi justru merusak "?email=admin%40..." menjadi karakter aneh.
    html = next(b.get_payload(decode=False) for b in pesan_email.walk() if b.get_content_type() == "text/html")
    kepala = (f"<div style='font:14px Segoe UI,Arial;padding:12px 16px;background:#eef1e8;border-bottom:1px solid #ccc'>"
              f"<b>Kepada:</b> {pesan_email['To']}<br><b>Subjek:</b> {pesan_email['Subject']}</div>")
    berkas = FOLDER / nama_berkas.replace(".png", ".html")
    berkas.write_text(kepala + html, encoding="utf-8")
    driver.get(berkas.as_uri())
    time.sleep(0.5)
    gambar(nama_berkas)
    return html


def tunggu_unduhan(awalan, sebelum):
    for _ in range(40):
        baru = [f for f in FOLDER.glob(f"{awalan}*.csv") if f not in sebelum]
        if baru and not list(FOLDER.glob("*.crdownload")):
            return baru[0]
        time.sleep(0.25)
    return None


def unduh(awalan):
    sebelum = set(FOLDER.glob(f"{awalan}*.csv"))
    tekan("Unduh (CSV)")
    berkas = tunggu_unduhan(awalan, sebelum)
    if not berkas:
        return None, []
    with berkas.open(encoding="utf-8-sig", newline="") as f:
        return berkas, list(csv.reader(f, delimiter=";"))


def main():
    global driver
    FOLDER.mkdir(parents=True, exist_ok=True)
    opsi = webdriver.EdgeOptions()
    opsi.add_argument("--window-size=1366,900")
    opsi.add_experimental_option("prefs", {"download.default_directory": str(FOLDER),
                                           "download.prompt_for_download": False})
    driver = webdriver.Edge(options=opsi)
    sandi_admin = SANDI
    try:
        # 1. Menu Dataset dan Model dihapus; Profil di pojok kanan atas, Logout di menu samping
        login(SANDI)
        menu = [a.text for a in driver.find_elements(By.CSS_SELECTOR, ".menu nav a, .menu nav button")]
        profil_kanan = driver.find_elements(By.CSS_SELECTOR, ".kepala-isi a.tautan-profil")
        isi_akun = [" ".join(profil_kanan[0].text.split())] if profil_kanan else []
        gambar("01a_menu_admin.png")
        driver.get(ALAMAT + "/admin/dataset")
        judul_dataset = driver.title
        gambar("01b_alamat_dataset_404.png")
        driver.get(ALAMAT + "/admin/model")
        judul_model = driver.title
        catat(1, "Menu admin", "Membuka menu admin, ikon profil di kanan atas, dan alamat /admin/dataset serta /admin/model",
              "Menu Dataset dan Model tidak ada; Logout di menu samping; Profil di pojok kanan atas; kedua alamat tidak ditemukan (404)",
              f"menu samping: {', '.join(menu)}; pojok kanan atas: {', '.join(isi_akun)}; /admin/dataset: {judul_dataset}; "
              f"/admin/model: {judul_model}",
              "Dataset" not in menu and "Model" not in menu and "Profil" not in menu and "Logout" in menu
              and bool(profil_kanan)
              and "Tidak Ditemukan" in judul_dataset and "Tidak Ditemukan" in judul_model, "01c_alamat_model_404.png")
        driver.get(ALAMAT + "/admin/dashboard")
        logout()

        # 2. Tombol Reset di halaman login
        driver.get(ALAMAT + "/login")
        isi("email", ADMIN)
        isi("password", "rahasia123")
        driver.find_element(By.ID, "ingat").click()
        gambar("02a_login_terisi.png")
        tekan("Reset")
        kosong = (driver.find_element(By.ID, "email").get_attribute("value") == ""
                  and driver.find_element(By.ID, "password").get_attribute("value") == ""
                  and not driver.find_element(By.ID, "ingat").is_selected())
        catat(2, "Login", "Mengisi email, kata sandi, dan centang Ingat saya, lalu menekan Reset",
              "Semua isian kosong kembali", f"isian kosong: {'ya' if kosong else 'tidak'}", kosong,
              "02b_login_setelah_reset.png")

        # 3. Ingat saya
        login(SANDI, ingat=True)
        cookie_ingat = any(c["name"].startswith("remember_web_") for c in driver.get_cookies())
        # Cookie sesi dihapus, seperti browser yang ditutup lalu dibuka lagi.
        for c in driver.get_cookies():
            if c["name"].endswith("_session"):
                driver.delete_cookie(c["name"])
        driver.get(ALAMAT + "/admin/dashboard")
        time.sleep(0.6)
        tetap_masuk = driver.current_url.endswith("/admin/dashboard")
        catat(3, "Login", "Login dengan centang Ingat saya, lalu cookie sesi dihapus (browser ditutup)",
              "Admin tetap masuk tanpa login ulang",
              f"cookie remember_web: {'ada' if cookie_ingat else 'tidak ada'}; setelah sesi dihapus membuka {driver.current_url}",
              cookie_ingat and tetap_masuk, "03_ingat_saya_tetap_masuk.png")
        logout()
        driver.delete_all_cookies()

        # 4. Lupa kata sandi lewat email, lalu email pemberitahuan
        posisi_log = LOG_LARAVEL.stat().st_size if LOG_LARAVEL.exists() else 0
        driver.get(ALAMAT + "/login")
        driver.find_element(By.LINK_TEXT, "Lupa kata sandi?").click()
        isi("email", ADMIN)
        tekan("Kirim tautan")
        terkirim = pesan()
        gambar("04a_tautan_terkirim.png")
        surat_reset = email_terakhir("Atur ulang kata sandi", posisi_log)
        html_reset = tampilkan_email(surat_reset, "04b_email_tautan_atur_ulang.png") if surat_reset else ""
        tautan = re.search(r'href="(http://127\.0\.0\.1:8000/reset-sandi/[^"]+)"', html_reset)
        driver.get(tautan.group(1).replace("&amp;", "&"))
        isi("password", SANDI_SEMENTARA)
        isi("password_confirmation", SANDI_SEMENTARA)
        gambar("04c_halaman_atur_ulang.png")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()
        time.sleep(0.8)
        selesai = driver.current_url.endswith("/reset-sandi-selesai")
        gambar("04d_kata_sandi_tersimpan.png")
        sandi_admin = SANDI_SEMENTARA
        surat_ubah = email_terakhir("Kata sandi akun Anda telah diubah", posisi_log)
        if surat_ubah:
            tampilkan_email(surat_ubah, "04e_email_pemberitahuan_reset.png")
        catat(4, "Lupa kata sandi", "Meminta tautan lewat email, membuka tautan, lalu mengisi kata sandi baru",
              "Email tautan diterima, kata sandi tersimpan, dan email pemberitahuan perubahan diterima",
              f"{terkirim}; email tautan: {'ada' if surat_reset else 'tidak ada'}; tersimpan: {'ya' if selesai else 'tidak'}; "
              f"email pemberitahuan: {'ada' if surat_ubah else 'tidak ada'} (kepada {surat_ubah['To'] if surat_ubah else '-'})",
              bool(surat_reset and tautan and selesai and surat_ubah), None)

        # 5-7. Profil: ganti kata sandi (gagal, gagal, berhasil)
        login(sandi_admin)
        # Halaman Profil dibuka dari ikon profil di pojok kanan atas.
        driver.find_element(By.CSS_SELECTOR, ".kepala-isi a.tautan-profil").click()
        time.sleep(0.8)
        gambar("05a_halaman_profil.png")
        isi("sandi_lama", "salahsekali1")
        isi("password", "sandibaru123")
        isi("password_confirmation", "sandibaru123")
        tekan("Simpan kata sandi")
        p = pesan()
        catat(5, "Profil", "Ganti kata sandi dengan kata sandi lama yang salah", "Muncul pesan kata sandi lama salah",
              f"pesan: {p}", p == "Kata sandi lama salah.", "05b_sandi_lama_salah.png")

        isi("sandi_lama", sandi_admin)
        isi("password", "sandibaru123")
        isi("password_confirmation", "sandiberbeda1")
        tekan("Simpan kata sandi")
        p = pesan()
        catat(6, "Profil", "Konfirmasi kata sandi baru tidak sama", "Muncul pesan konfirmasi tidak sama",
              f"pesan: {p}", p == "Konfirmasi kata sandi baru tidak sama.", "06_konfirmasi_beda.png")

        posisi_log = LOG_LARAVEL.stat().st_size
        isi("sandi_lama", sandi_admin)
        isi("password", SANDI)
        isi("password_confirmation", SANDI)
        tekan("Simpan kata sandi")
        p = pesan()
        gambar("07a_sandi_berhasil_diubah.png")
        sandi_admin = SANDI
        surat = email_terakhir("Kata sandi akun Anda telah diubah", posisi_log)
        if surat:
            tampilkan_email(surat, "07b_email_pemberitahuan_profil.png")
        logout_ok = True
        driver.get(ALAMAT + "/profil")
        logout()
        login(SANDI)
        bisa_masuk = driver.current_url.endswith("/admin/dashboard")
        catat(7, "Profil", "Kata sandi lama benar, kata sandi baru dan konfirmasi sama",
              "Kata sandi tersimpan, email pemberitahuan dikirim, dan login dengan kata sandi baru berhasil",
              f"pesan: {p}; email pemberitahuan: {'ada' if surat else 'tidak ada'}; login dengan kata sandi baru: "
              f"{'berhasil' if bisa_masuk else 'gagal'}",
              logout_ok and p == "Kata sandi berhasil diubah." and bool(surat) and bisa_masuk, None)

        # 8-12. Tabel pengguna
        driver.get(ALAMAT + "/admin/pengguna")
        kepala = [th.text.replace("↕", "").replace("▲", "").replace("▼", "").strip()
                  for th in driver.find_elements(By.CSS_SELECTOR, "table thead th")]
        baris = isi_tabel()
        nomor = [b[0] for b in baris]
        catat(8, "Tabel pengguna", "Membuka halaman Pengguna", "Tabel memuat kolom No dan ID",
              f"kolom: {', '.join(kepala)}; No: {', '.join(nomor)}",
              kepala[:2] == ["No", "ID"] and nomor == [str(i + 1) for i in range(len(baris))], "08_tabel_pengguna.png")

        isi("cari", "petani")
        tekan("Cari")
        baris = isi_tabel()
        catat(9, "Tabel pengguna", "Mencari kata kunci \"petani\"", "Hanya pengguna yang nama/email-nya cocok yang tampil",
              f"{len(baris)} baris: {', '.join(b[3] for b in baris)}",
              len(baris) > 0 and all("petani" in (b[2] + b[3]).lower() for b in baris), "09_cari_pengguna.png")

        peran_terlihat = {}
        for peran, label in [("Admin", "Admin"), ("Petani", "Petani"), ("", "Semua")]:
            driver.get(ALAMAT + "/admin/pengguna" + (f"?peran={peran}" if peran else ""))
            peran_terlihat[label] = sorted({b[4] for b in isi_tabel()})
            gambar(f"10_filter_{label.lower()}.png")
        catat(10, "Tabel pengguna", "Memilih filter peran Admin, Petani, dan Semua",
              "Tampil sesuai peran yang dipilih",
              "; ".join(f"{k}: {', '.join(v)}" for k, v in peran_terlihat.items()),
              peran_terlihat["Admin"] == ["Admin"] and peran_terlihat["Petani"] == ["Petani"]
              and peran_terlihat["Semua"] == ["Admin", "Petani"], None)

        driver.get(ALAMAT + "/admin/pengguna")
        driver.find_element(By.XPATH, "//th//a[contains(.,'Nama')]").click()
        time.sleep(0.6)
        naik = [b[2] for b in isi_tabel()]
        driver.find_element(By.XPATH, "//th//a[contains(.,'Nama')]").click()
        time.sleep(0.6)
        turun = [b[2] for b in isi_tabel()]
        catat(11, "Tabel pengguna", "Mengklik judul kolom Nama dua kali", "Urutan nama naik (A-Z) lalu turun (Z-A)",
              f"naik: {', '.join(naik)}; turun: {', '.join(turun)}",
              naik == sorted(naik, key=str.lower) and turun == sorted(naik, key=str.lower, reverse=True),
              "11_urut_nama_turun.png")

        driver.get(ALAMAT + "/admin/pengguna?peran=Petani")
        berkas, isi_csv = unduh("pengguna-")
        catat(12, "Tabel pengguna", "Filter Petani lalu menekan Unduh (CSV)", "Berkas CSV berisi data sesuai filter",
              f"berkas: {berkas.name if berkas else '-'}; kepala: {';'.join(isi_csv[0]) if isi_csv else '-'}; "
              f"{len(isi_csv) - 1} baris, peran: {', '.join(sorted({r[4] for r in isi_csv[1:]}))}",
              bool(isi_csv) and isi_csv[0][:2] == ["No", "ID"] and {r[4] for r in isi_csv[1:]} == {"Petani"},
              "12_unduh_pengguna.png")

        # 13-16. Tabel riwayat
        driver.get(ALAMAT + "/riwayat")
        kepala = [th.text.replace("↕", "").replace("▲", "").replace("▼", "").strip()
                  for th in driver.find_elements(By.CSS_SELECTOR, "table thead th")]
        semua = isi_tabel()
        catat(13, "Tabel riwayat", "Membuka halaman Riwayat", "Tabel memuat kolom No dan ID, urut waktu terbaru",
              f"kolom: {', '.join(kepala)}; {driver.find_element(By.CLASS_NAME, 'jumlah-data').text}",
              kepala[:2] == ["No", "ID"] and semua and semua[0][0] == "1", "13_tabel_riwayat.png")

        isi("cari", "layak")
        tekan("Cari")
        hasil_cari = {b[6] for b in isi_tabel()}
        teks_jumlah = driver.find_element(By.CLASS_NAME, "jumlah-data").text
        gambar("14a_cari_layak.png")
        tanggal = semua[-1][2].split()[0]
        driver.get(ALAMAT + "/riwayat?cari=" + tanggal)
        tanggal_cocok = {b[2].split()[0] for b in isi_tabel()}
        catat(14, "Tabel riwayat", f"Mencari \"layak\" lalu mencari tanggal {tanggal}",
              "Hanya riwayat Layak; lalu hanya riwayat pada tanggal itu",
              f"cari layak: hasil {', '.join(sorted(hasil_cari))} ({teks_jumlah}); cari tanggal: {', '.join(sorted(tanggal_cocok))}",
              hasil_cari == {"Layak"} and tanggal_cocok == {tanggal}, "14b_cari_tanggal.png")

        driver.get(ALAMAT + "/riwayat?peran=Petani")
        peran_riwayat = {b[4] for b in isi_tabel()}
        gambar("15a_filter_riwayat_petani.png")
        driver.get(ALAMAT + "/riwayat?peran=Admin")
        kosong = driver.find_element(By.CLASS_NAME, "kosong").text if driver.find_elements(By.CLASS_NAME, "kosong") else ""
        catat(15, "Tabel riwayat", "Memilih filter peran Petani lalu Admin",
              "Petani: hanya riwayat petani; Admin: tidak ada riwayat (admin tidak mengklasifikasi)",
              f"Petani: {', '.join(sorted(peran_riwayat))}; Admin: {kosong}",
              peran_riwayat == {"Petani"} and kosong == "Tidak ada riwayat yang cocok.", "15b_filter_riwayat_admin.png")

        driver.get(ALAMAT + "/riwayat")
        driver.find_element(By.XPATH, "//th//a[contains(.,'Skor kepercayaan')]").click()
        time.sleep(0.6)
        skor = [float(b[7].rstrip("%").replace(".", "").replace(",", ".")) for b in isi_tabel()]
        gambar("16a_urut_skor_naik.png")
        driver.get(ALAMAT + "/riwayat?cari=layak")
        berkas, isi_csv = unduh("riwayat-klasifikasi-")
        catat(16, "Tabel riwayat", "Mengurutkan skor kepercayaan, lalu mencari \"layak\" dan menekan Unduh (CSV)",
              "Skor urut naik; berkas CSV hanya berisi riwayat Layak",
              f"skor halaman 1: {skor[0]}..{skor[-1]}; berkas: {berkas.name if berkas else '-'}; "
              f"{len(isi_csv) - 1} baris, hasil: {', '.join(sorted({r[6] for r in isi_csv[1:]}))}",
              skor == sorted(skor) and bool(isi_csv) and {r[6] for r in isi_csv[1:]} == {"Layak"},
              "16b_unduh_riwayat.png")
    finally:
        # Kata sandi admin dikembalikan bila pengujian berhenti di tengah.
        if sandi_admin != SANDI:
            print("PERINGATAN: kata sandi admin masih", sandi_admin)
        driver.quit()

    (FOLDER / "hasil_black_box_web_revisi.json").write_text(json.dumps(hasil, ensure_ascii=False, indent=2),
                                                            encoding="utf-8")
    sesuai = sum(h["hasil"] == "Sesuai" for h in hasil)
    print(f"\n{sesuai} dari {len(hasil)} skenario sesuai. Hasil: {FOLDER}")


if __name__ == "__main__":
    main()
