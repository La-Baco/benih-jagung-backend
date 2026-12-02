@extends('layouts.app')

@section('judul', 'Kelola Pengguna')

@section('konten')
    @if ($errors->any())
        <div class="pesan-error">{{ $errors->first() }}</div>
    @endif

    <div class="baris-tombol">
        <a href="{{ route('admin.pengguna.create') }}" class="tombol">Tambah pengguna</a>
    </div>

    <div class="kotak">
        @include('komponen.saringan', [
            'rute' => 'admin.pengguna.index',
            'ruteUnduh' => 'admin.pengguna.unduh',
            'petunjuk' => 'Nama, email, atau ID',
            'denganPeran' => true,
        ])

        @php($urut = ['bawaan' => 'id', 'arahBawaan' => 'asc'])
        <div class="tabel-wrap">
            <table>
                <thead>
                <tr>
                    <th>No</th>
                    @include('komponen.kepala-urut', ['kolom' => 'id', 'label' => 'ID'] + $urut)
                    @include('komponen.kepala-urut', ['kolom' => 'nama', 'label' => 'Nama'] + $urut)
                    @include('komponen.kepala-urut', ['kolom' => 'email', 'label' => 'Email'] + $urut)
                    @include('komponen.kepala-urut', ['kolom' => 'role', 'label' => 'Peran'] + $urut)
                    <th>Aksi</th>
                </tr>
                </thead>
                <tbody>
                @forelse ($pengguna as $item)
                    <tr>
                        <td>{{ $pengguna->firstItem() + $loop->index }}</td>
                        <td>{{ $item->id }}</td>
                        <td>{{ $item->nama }}</td>
                        <td>{{ $item->email }}</td>
                        <td>{{ $item->role }}</td>
                        <td>
                            <div class="aksi">
                                <a href="{{ route('admin.pengguna.edit', $item) }}" class="tombol tombol-kecil tombol-garis">Ubah</a>
                                @if ($item->id !== auth()->id())
                                    <form method="POST" action="{{ route('admin.pengguna.destroy', $item) }}"
                                          onsubmit="return confirm('Hapus pengguna {{ $item->nama }} beserta riwayatnya?')">
                                        @csrf
                                        @method('DELETE')
                                        <button type="submit" class="tombol tombol-kecil tombol-hapus">Hapus</button>
                                    </form>
                                @endif
                            </div>
                        </td>
                    </tr>
                @empty
                    <tr><td colspan="6" class="kosong">Tidak ada pengguna yang cocok.</td></tr>
                @endforelse
                </tbody>
            </table>
        </div>

        <p class="jumlah-data">Menampilkan {{ $pengguna->count() }} dari {{ $pengguna->total() }} pengguna.</p>
        {{ $pengguna->links('pagination::default') }}
    </div>
@endsection
