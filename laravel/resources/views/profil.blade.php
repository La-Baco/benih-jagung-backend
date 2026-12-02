@extends('layouts.app')

@section('judul', 'Profil')

@section('konten')
    <div class="dua-kolom">
        <div class="kotak">
            <h2>Data akun</h2>
            <dl class="data">
                <dt>ID</dt>
                <dd>{{ $pengguna->id }}</dd>
                <dt>Nama</dt>
                <dd>{{ $pengguna->nama }}</dd>
                <dt>Email</dt>
                <dd>{{ $pengguna->email }}</dd>
                <dt>Peran</dt>
                <dd>{{ $pengguna->role }}</dd>
                <dt>Terdaftar</dt>
                <dd>{{ $pengguna->created_at?->format('d/m/Y') ?? '-' }}</dd>
            </dl>
        </div>

        <div class="kotak">
            <h2>Ganti kata sandi</h2>

            @if ($errors->any())
                <div class="pesan-error" role="alert">
                    <ul>
                        @foreach ($errors->all() as $error)
                            <li>{{ $error }}</li>
                        @endforeach
                    </ul>
                </div>
            @endif

            <form method="POST" action="{{ route('profil.sandi') }}" id="form-sandi">
                @csrf
                @method('PUT')

                @include('auth._sandi', ['id' => 'sandi_lama', 'label' => 'Kata sandi lama', 'isiOtomatis' => 'current-password'])
                @include('auth._sandi', ['id' => 'password', 'label' => 'Kata sandi baru (minimal 8 karakter)', 'isiOtomatis' => 'new-password'])
                @include('auth._sandi', ['id' => 'password_confirmation', 'label' => 'Konfirmasi kata sandi baru', 'isiOtomatis' => 'new-password'])

                <p class="catatan">Setelah diganti, email pemberitahuan dikirim ke {{ $pengguna->email }}.</p>

                <div class="baris-tombol">
                    <button type="submit" class="tombol">Simpan kata sandi</button>
                    <button type="button" class="tombol tombol-garis" data-kosongkan="form-sandi">Reset</button>
                </div>
            </form>
        </div>
    </div>
@endsection
