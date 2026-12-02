<?php

namespace App\Http\Controllers;

use App\Notifications\SandiDiubah;
use Illuminate\Http\Request;

// Halaman Profil: data akun yang sedang masuk dan ganti kata sandi
// (kata sandi lama, kata sandi baru, konfirmasi kata sandi baru).
class ProfilController extends Controller
{
    public function edit(Request $request)
    {
        return view('profil', ['pengguna' => $request->user()]);
    }

    public function ubahSandi(Request $request)
    {
        $request->validate([
            'sandi_lama' => ['required', 'current_password'],
            'password' => ['required', 'min:8', 'confirmed', 'different:sandi_lama'],
        ], [
            'sandi_lama.required' => 'Kata sandi lama wajib diisi.',
            'sandi_lama.current_password' => 'Kata sandi lama salah.',
            'password.required' => 'Kata sandi baru wajib diisi.',
            'password.min' => 'Kata sandi baru minimal 8 karakter.',
            'password.confirmed' => 'Konfirmasi kata sandi baru tidak sama.',
            'password.different' => 'Kata sandi baru harus berbeda dari kata sandi lama.',
        ]);

        $pengguna = $request->user();
        $pengguna->forceFill(['password' => $request->input('password')])->save();
        // Token aplikasi Android dicabut, jadi perangkat lain harus masuk dengan kata sandi baru.
        $pengguna->tokens()->delete();
        $request->session()->regenerate();

        SandiDiubah::kirimKe($pengguna);

        return redirect()->route('profil')->with('pesan', 'Kata sandi berhasil diubah.');
    }
}
