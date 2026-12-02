"""Memuat model hasil pelatihan Google Colab (27 November 2026) di laptop.

Berkas .keras dari Colab gagal dideserialisasi oleh Keras lokal, jadi arsitektur dibangun ulang
persis seperti notebook training_jagung_ketan_colab.ipynb, lalu bobotnya dimuat dari berkas .keras.
"""

from pathlib import Path

import keras
from keras import layers, models

FOLDER_COLAB = Path(r"D:\SKRIPSI\hasil_pelatihan_colab_s1-s4")
SKENARIO = {"s1": (3, 16), "s2": (3, 32), "s3": (4, 16), "s4": (4, 32)}   # (jumlah blok, batch)


def bangun(jumlah_blok):
    model = models.Sequential(name=f"Custom_CNN_{jumlah_blok}_Blok")
    model.add(layers.Input(shape=(224, 224, 3), name="masukan"))
    for i, f in enumerate([32, 64, 128, 128][:jumlah_blok], 1):
        model.add(layers.Conv2D(f, (3, 3), padding="same", activation="relu", name=f"konvolusi_{i}"))
        model.add(layers.MaxPooling2D((2, 2), name=f"max_pooling_{i}"))
    model.add(layers.Flatten(name="flatten"))
    model.add(layers.Dense(128, activation="relu", name="fully_connected"))
    model.add(layers.Dropout(0.5, name="dropout"))
    model.add(layers.Dense(1, activation="sigmoid", name="keluaran"))
    return model


def muat(skenario):
    model = bangun(SKENARIO[skenario][0])
    model.load_weights(str(FOLDER_COLAB / f"model_{skenario.upper()}.keras"))
    return model
