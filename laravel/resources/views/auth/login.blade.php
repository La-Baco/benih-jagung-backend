@extends('auth.kerangka')
@section('judul', 'Login')
@section('isi')
    <form method="POST" action="{{ url('/login') }}" id="form-login">
        @csrf
        <label for="email">Email</label>
        <input type="email" id="email" name="email" value="{{ old('email') }}" autocomplete="username" required autofocus>

        @include('auth._sandi', ['id' => 'password', 'label' => 'Kata sandi', 'isiOtomatis' => 'current-password'])

        <div class="baris-ingat">
            <label class="kotak-centang" for="ingat">
                <input type="checkbox" id="ingat" name="ingat" value="1" @checked(old('ingat'))>
                Ingat saya
            </label>
            <a href="{{ route('password.request') }}">Lupa kata sandi?</a>
        </div>

        <div class="dua-tombol">
            <button type="button" class="tombol tombol-garis" data-kosongkan="form-login">Reset</button>
            <button type="submit" class="tombol">Masuk</button>
        </div>
    </form>
@endsection
