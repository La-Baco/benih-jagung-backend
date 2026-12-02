@extends('layouts.app')

@section('judul', 'Riwayat Klasifikasi')

@section('konten')
    @php($admin = auth()->user()->role === 'Admin')

    <div class="kotak">
        @include('komponen.saringan', [
            'rute' => 'riwayat',
            'ruteUnduh' => 'riwayat.unduh',
            'petunjuk' => $admin ? 'Nama, email, hasil, ID, atau tanggal (27/11/2026)' : 'Hasil, ID, atau tanggal (27/11/2026)',
            'denganPeran' => $admin,
        ])

        @php($urut = ['bawaan' => 'created_at', 'arahBawaan' => 'desc'])
        <div class="tabel-wrap">
            <table>
                <thead>
                <tr>
                    <th>No</th>
                    @include('komponen.kepala-urut', ['kolom' => 'id', 'label' => 'ID'] + $urut)
                    @include('komponen.kepala-urut', ['kolom' => 'created_at', 'label' => 'Waktu'] + $urut)
                    @if ($admin)
                        @include('komponen.kepala-urut', ['kolom' => 'nama', 'label' => 'Nama pengguna'] + $urut)
                        <th>Peran</th>
                    @endif
                    <th>Citra</th>
                    @include('komponen.kepala-urut', ['kolom' => 'hasil_prediksi', 'label' => 'Hasil prediksi'] + $urut)
                    @include('komponen.kepala-urut', ['kolom' => 'skor_kepercayaan', 'label' => 'Skor kepercayaan'] + $urut)
                </tr>
                </thead>
                <tbody>
                @forelse ($riwayat as $item)
                    <tr>
                        <td>{{ $riwayat->firstItem() + $loop->index }}</td>
                        <td>{{ $item->id }}</td>
                        <td>{{ $item->created_at->format('d/m/Y H:i') }}</td>
                        @if ($admin)
                            <td>{{ $item->user->nama }}</td>
                            <td>{{ $item->user->role }}</td>
                        @endif
                        <td>@include('riwayat._gambar', ['item' => $item, 'kecil' => true])</td>
                        <td class="{{ $item->kelasCss() }}">{{ $item->hasil_prediksi }}</td>
                        <td>{{ number_format($item->skor_kepercayaan, 2, ',', '.') }}%</td>
                    </tr>
                @empty
                    <tr>
                        <td colspan="{{ $admin ? 8 : 6 }}" class="kosong">
                            {{ request()->hasAny(['cari', 'peran']) ? 'Tidak ada riwayat yang cocok.' : 'Belum ada riwayat klasifikasi.' }}
                        </td>
                    </tr>
                @endforelse
                </tbody>
            </table>
        </div>

        <p class="jumlah-data">Menampilkan {{ $riwayat->count() }} dari {{ $riwayat->total() }} riwayat.</p>
        {{ $riwayat->links('pagination::default') }}
    </div>
@endsection
