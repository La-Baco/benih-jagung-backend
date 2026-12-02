<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    <title>@yield('judul') - Klasifikasi Benih Jagung Ketan Putih</title>
    <link rel="preload" href="{{ asset('fonts/plus-jakarta-sans-latin-wght.woff2') }}" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="{{ asset('css/app.css') }}?v={{ filemtime(public_path('css/app.css')) }}">
</head>
<body>
<div class="halaman">
    <aside class="menu">
        <p class="judul-aplikasi">Klasifikasi Benih<br>Jagung Ketan Putih</p>

        <nav>
            @if (auth()->user()->role === 'Admin')
                <a href="{{ route('admin.dashboard') }}" class="{{ request()->routeIs('admin.dashboard') ? 'aktif' : '' }}">Dashboard</a>
                <a href="{{ route('admin.pengguna.index') }}" class="{{ request()->routeIs('admin.pengguna.*') ? 'aktif' : '' }}">Pengguna</a>
            @else
                <a href="{{ route('dashboard') }}" class="{{ request()->routeIs('dashboard') ? 'aktif' : '' }}">Dashboard</a>
                <a href="{{ route('klasifikasi') }}" class="{{ request()->routeIs('klasifikasi') ? 'aktif' : '' }}">Klasifikasi</a>
            @endif
            <a href="{{ route('riwayat') }}" class="{{ request()->routeIs('riwayat') ? 'aktif' : '' }}">Riwayat</a>
            <form method="POST" action="{{ route('logout') }}">
                @csrf
                <button type="submit">Logout</button>
            </form>
        </nav>
    </aside>

    <main class="isi">
        <div class="kepala-isi">
            <h1>@yield('judul')</h1>

            {{-- Profil di pojok kanan atas: ikon dan nama pengguna membuka halaman Profil --}}
            <a href="{{ route('profil') }}" class="tautan-profil{{ request()->routeIs('profil') ? ' aktif' : '' }}"
               title="Profil {{ auth()->user()->nama }}">
                <span class="ikon-akun" aria-hidden="true">
                    <svg viewBox="0 0 24 24" width="22" height="22"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
                </span>
                <span class="nama-akun">{{ auth()->user()->nama }}<small>{{ auth()->user()->role }}</small></span>
                <span class="sr-only">Profil</span>
            </a>
        </div>

        @if (session('pesan'))
            <div class="pesan-sukses">{{ session('pesan') }}</div>
        @endif

        @yield('konten')
    </main>
</div>
<script src="{{ asset('js/formulir.js') }}?v={{ filemtime(public_path('js/formulir.js')) }}"></script>
@stack('skrip')
</body>
</html>
