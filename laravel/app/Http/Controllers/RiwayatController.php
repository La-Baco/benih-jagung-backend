<?php

namespace App\Http\Controllers;

use App\Models\RiwayatKlasifikasi;
use App\Models\User;
use App\Support\Tabel;
use Illuminate\Http\Request;

class RiwayatController extends Controller
{
    private const KOLOM_URUT = ['id', 'created_at', 'nama', 'hasil_prediksi', 'skor_kepercayaan'];

    public function index(Request $request)
    {
        return view('riwayat.index', [
            'riwayat' => $this->saring($request)->paginate(Tabel::PER_HALAMAN)->withQueryString(),
        ]);
    }

    // Unduhan berisi semua baris yang cocok dengan pencarian, filter, dan urutan yang sedang dipakai.
    public function unduh(Request $request)
    {
        $baris = (function () use ($request) {
            $no = 0;
            foreach ($this->saring($request)->lazy() as $item) {
                yield [
                    ++$no,
                    $item->id,
                    $item->created_at->format('d/m/Y H:i'),
                    $item->user->nama,
                    $item->user->email,
                    $item->user->role,
                    $item->hasil_prediksi,
                    number_format($item->skor_kepercayaan, 2, ',', '.'),
                ];
            }
        })();

        return Tabel::unduhCsv('riwayat-klasifikasi-'.now()->format('Ymd-His').'.csv',
            ['No', 'ID', 'Waktu', 'Nama pengguna', 'Email', 'Peran', 'Hasil prediksi', 'Skor kepercayaan (%)'], $baris);
    }

    private function saring(Request $request)
    {
        $admin = $request->user()->role === 'Admin';
        $cari = Tabel::cari($request);
        $peran = $admin ? Tabel::peran($request) : null;
        [$urut, $arah] = Tabel::urutan($request, self::KOLOM_URUT, 'created_at', 'desc');

        $query = RiwayatKlasifikasi::with('user')->cari($cari, $admin);

        // Petani hanya melihat riwayat miliknya, admin melihat seluruh pengguna.
        if (! $admin) {
            $query->where('user_id', $request->user()->id);
        }
        if ($peran) {
            $query->whereHas('user', fn ($q) => $q->where('role', $peran));
        }

        if ($urut === 'nama') {
            $query->orderBy(User::select('nama')->whereColumn('users.id', 'riwayat_klasifikasi.user_id'), $arah);
        } else {
            $query->orderBy($urut, $arah);
        }

        return $query->orderBy('id', $arah);
    }
}
