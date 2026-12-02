"""Uji ketahanan keempat model hasil Colab (27 November 2026) tanpa melatih ulang.

1. Selang kepercayaan 95% akurasi uji (Wilson).
2. Putar 0/90/180/270 derajat, dengan dan tanpa pencerminan (8 varian).
3. Kecerahan: nilai piksel dikali 0,8; 0,9; 1,1; 1,2.
4. Ganti alas: 30 benih uji (15 layak, 15 tidak layak, acak seed 42) ditempel dengan topeng Otsu
   ke 30 potongan alas. Potongan alas 1.330 x 1.330 piksel diambil dari pojok foto asli data latih yang
   tidak berisi benih (topeng Otsu kosong), sehingga alasnya tetap alas penelitian dengan skala yang sama.
Hasil: bukti/05_evaluasi/uji_ketahanan/hasil_uji_ketahanan.json dan log_uji_ketahanan.txt
"""

import json
import random

import cv2
import numpy as np

import config
import model_colab
import prapemrosesan as pp

KELUAR = config.FOLDER_BUKTI / "05_evaluasi" / "uji_ketahanan"
ASLI = {1: "layak_tanam", 0: "tidak_layak_tanam"}


def muat(bagian):
    x, y, n = [], [], []
    for lab, k in [(0, "tidak_layak"), (1, "layak")]:
        for f in sorted((config.FOLDER_OLAH / bagian / k).glob("*.png")):
            x.append(cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2RGB))
            y.append(lab)
            n.append(f.name)
    return np.stack(x), np.array(y), n


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round((c - h) * 100, 1), round((c + h) * 100, 1)


def main():
    KELUAR.mkdir(parents=True, exist_ok=True)
    x, y, nama = muat("uji")
    _, y_latih, nama_latih = muat("latih")
    rng = random.Random(42)
    pilih = (rng.sample([i for i in range(len(y)) if y[i] == 1], 15)
             + rng.sample([i for i in range(len(y)) if y[i] == 0], 15))
    # Potongan alas bersisi 1.330 piksel (sama dengan sisi potong), sehingga skala tekstur alas sama
    # dengan citra latih. Diambil dari pojok foto yang tidak berisi piksel benih menurut topeng Otsu.
    alas = []
    for i in rng.sample(range(len(nama_latih)), len(nama_latih)):
        f = config.FOLDER_DATASET / ASLI[y_latih[i]] / nama_latih[i].replace(".png", ".jpg")
        c = pp.samakan_lebar(cv2.imread(str(f)))
        _, _, b = pp.ke_biner(c)
        t, l = c.shape[:2]
        for y0, x0 in ((0, 0), (0, l - 1330), (t - 1330, 0), (t - 1330, l - 1330)):
            if b[y0:y0 + 1330, x0:x0 + 1330].max() == 0:
                alas.append(cv2.cvtColor(cv2.resize(c[y0:y0 + 1330, x0:x0 + 1330], (224, 224),
                                                    interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
                break
        if len(alas) == 30:
            break

    tempel = []
    for i in pilih:
        c = pp.samakan_lebar(cv2.imread(str(config.FOLDER_DATASET / ASLI[y[i]] / nama[i].replace(".png", ".jpg"))))
        _, _, b = pp.ke_biner(c)
        kt = pp.cari_kotak_benih(b)
        kon, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        t = np.zeros(b.shape, np.uint8)
        cv2.drawContours(t, [k for k in kon if cv2.boundingRect(k) == kt], -1, 255, cv2.FILLED)
        pot = cv2.cvtColor(pp.ubah_ukuran(pp.potong_persegi(c, kt, 1330)), cv2.COLOR_BGR2RGB)
        a = cv2.GaussianBlur(pp.ubah_ukuran(pp.potong_persegi(t, kt, 1330)).astype(np.float32) / 255, (5, 5), 0)[..., None]
        tempel.append(np.stack([(pot * a + L * (1 - a)).astype(np.uint8) for L in alas]))
    tempel = np.stack(tempel)
    cv2.imwrite(str(KELUAR / "contoh_ganti_alas.jpg"),
                cv2.cvtColor(np.hstack(list(tempel[0][:6])), cv2.COLOR_RGB2BGR))

    hasil, log = {}, []
    for s in model_colab.SKENARIO:
        m = model_colab.muat(s)

        def pr(v):
            return m.predict(v.astype(np.float32) / 255.0, batch_size=32, verbose=0).ravel()

        p = pr(x)
        benar = int(((p >= .5) == y).sum())
        r = {"akurasi_uji_%": round(benar / len(y) * 100, 2), "ci95_akurasi_%": wilson(benar, len(y))}
        var = [np.rot90(x, k, axes=(1, 2)) for k in range(4)]
        var += [v[:, :, ::-1] for v in var]
        c = np.stack([pr(np.ascontiguousarray(v)) for v in var]) >= .5
        r["putar_cermin"] = {"citra_berubah_kelas_%": round(float((c.min(0) != c.max(0)).mean() * 100), 1),
                             "akurasi_min_%": round(float(min((k == y).mean() for k in c) * 100), 2),
                             "akurasi_maks_%": round(float(max((k == y).mean() for k in c) * 100), 2)}
        r["kecerahan"] = {}
        for f in (0.8, 0.9, 1.1, 1.2):
            q = pr(np.clip(x.astype(np.float32) * f, 0, 255).astype(np.uint8)) >= .5
            r["kecerahan"][f"x{f}"] = {"akurasi_%": round(float((q == y).mean() * 100), 2),
                                       "berubah_kelas_%": round(float((q != (p >= .5)).mean() * 100), 1)}
        q = pr(tempel.reshape(-1, 224, 224, 3)).reshape(len(pilih), -1) >= .5
        r["ganti_alas"] = {"akurasi_rata2_%": round(float((q == y[pilih][:, None]).mean() * 100), 1),
                           "benih_hasilnya_berubah_%": round(float((q.min(1) != q.max(1)).mean() * 100), 1),
                           "jumlah_alas": len(alas)}
        hasil[s] = r
        log.append(f"{s}: {json.dumps(r, ensure_ascii=False)}")
        print(log[-1], flush=True)
    (KELUAR / "hasil_uji_ketahanan.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False), encoding="utf-8")
    (KELUAR / "log_uji_ketahanan.txt").write_text("\n".join(log) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
