<?php

namespace App\Support;

use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\StreamedResponse;

// Pencarian, filter peran, urutan, dan unduhan yang dipakai tabel Pengguna dan Riwayat.
// Nilai dari alamat (query string) selalu dicocokkan dengan daftar yang diizinkan sebelum masuk ke SQL.
class Tabel
{
    public const PER_HALAMAN = 10;

    public static function cari(Request $request): string
    {
        return mb_substr(trim((string) $request->query('cari', '')), 0, 100);
    }

    // Tanda % dan _ di kata kunci diperlakukan sebagai huruf biasa, bukan pola LIKE.
    public static function pola(string $cari): string
    {
        return '%'.addcslashes($cari, '%_\\').'%';
    }

    public static function peran(Request $request): ?string
    {
        $peran = $request->query('peran');

        return in_array($peran, ['Admin', 'Petani'], true) ? $peran : null;
    }

    /** @return array{0: string, 1: string} kolom dan arah urutan */
    public static function urutan(Request $request, array $kolomBoleh, string $bawaan, string $arahBawaan): array
    {
        $kolom = $request->query('urut');
        $arah = $request->query('arah');

        return [
            in_array($kolom, $kolomBoleh, true) ? $kolom : $bawaan,
            in_array($arah, ['asc', 'desc'], true) ? $arah : $arahBawaan,
        ];
    }

    // CSV dengan pemisah titik koma dan BOM UTF-8, supaya langsung terbaca rapi di Excel berbahasa Indonesia.
    public static function unduhCsv(string $namaBerkas, array $kepala, iterable $baris): StreamedResponse
    {
        return response()->streamDownload(function () use ($kepala, $baris) {
            $keluar = fopen('php://output', 'w');
            fwrite($keluar, "\xEF\xBB\xBF");
            fputcsv($keluar, $kepala, ';');
            foreach ($baris as $isi) {
                fputcsv($keluar, $isi, ';');
            }
            fclose($keluar);
        }, $namaBerkas, ['Content-Type' => 'text/csv; charset=UTF-8']);
    }
}
