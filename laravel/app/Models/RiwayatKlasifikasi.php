<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class RiwayatKlasifikasi extends Model
{
    protected $table = 'riwayat_klasifikasi';

    // PDM hanya memiliki created_at.
    const UPDATED_AT = null;

    // Nilai hasil_prediksi untuk objek yang ditolak tahap penyaring (misalnya kerikil).
    const BUKAN_KETAN = 'Bukan Jagung Ketan Putih';

    protected $fillable = [
        'user_id',
        'path_gambar',
        'hasil_prediksi',
        'skor_kepercayaan',
        'objek',
    ];

    protected $casts = [
        'skor_kepercayaan' => 'decimal:2',
        // Daftar objek hasil deteksi: x, y, w, h (0-1 terhadap ukuran foto), jenis, prediksi, skor.
        'objek' => 'array',
        'created_at' => 'datetime',
    ];

    // Kelas CSS untuk warna hasil di tabel dan halaman hasil.
    public function kelasCss(): string
    {
        return match ($this->hasil_prediksi) {
            'Layak' => 'hasil-layak',
            'Tidak Layak' => 'hasil-tidak-layak',
            default => 'hasil-bukan',
        };
    }

    // Pencarian riwayat (website dan aplikasi Android). Kata kunci bisa berupa hasil ("layak",
    // "tidak layak"), ID riwayat, tanggal (27/11/2026 atau 27-11-2026), atau nama/email pengguna.
    public function scopeCari($query, string $cari, bool $denganPengguna = false)
    {
        if ($cari === '') {
            return $query;
        }

        // "layak" saja berarti kelas Layak, supaya riwayat Tidak Layak tidak ikut muncul.
        if (mb_strtolower($cari) === 'layak') {
            return $query->where('hasil_prediksi', 'Layak');
        }

        return $query->where(function ($q) use ($cari, $denganPengguna) {
            $q->where('hasil_prediksi', 'like', '%'.addcslashes($cari, '%_\\').'%');

            if (ctype_digit($cari)) {
                $q->orWhere('id', (int) $cari);
            }
            if (preg_match('#^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$#', $cari, $m) && checkdate((int) $m[2], (int) $m[1], (int) $m[3])) {
                $q->orWhereDate('created_at', sprintf('%04d-%02d-%02d', $m[3], $m[2], $m[1]));
            }
            if ($denganPengguna) {
                $q->orWhereHas('user', function ($u) use ($cari) {
                    $pola = '%'.addcslashes($cari, '%_\\').'%';
                    $u->where('nama', 'like', $pola)->orWhere('email', 'like', $pola);
                });
            }
        });
    }

    public function user()
    {
        return $this->belongsTo(User::class);
    }
}
