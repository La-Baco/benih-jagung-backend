<?php

use App\Http\Controllers\DashboardController;
use App\Http\Controllers\KlasifikasiController;
use App\Http\Controllers\LoginController;
use App\Http\Controllers\LupaSandiController;
use App\Http\Controllers\PenggunaController;
use App\Http\Controllers\ProfilController;
use App\Http\Controllers\RiwayatController;
use Illuminate\Support\Facades\Route;

Route::middleware('guest')->group(function () {
    Route::get('/login', [LoginController::class, 'create'])->name('login');
    Route::post('/login', [LoginController::class, 'store']);

    Route::get('/lupa-sandi', [LupaSandiController::class, 'create'])->name('password.request');
    Route::post('/lupa-sandi', [LupaSandiController::class, 'store'])->middleware('throttle:6,1,lupa-sandi-web')->name('password.email');
    Route::get('/reset-sandi/{token}', [LupaSandiController::class, 'edit'])->name('password.reset');
    Route::post('/reset-sandi', [LupaSandiController::class, 'update'])->middleware('throttle:10,1,reset-sandi')->name('password.update');
    Route::get('/reset-sandi-selesai', [LupaSandiController::class, 'selesai'])->name('password.selesai');
});

Route::middleware('auth')->group(function () {
    Route::get('/', function () {
        return auth()->user()->role === 'Admin'
            ? redirect()->route('admin.dashboard')
            : redirect()->route('dashboard');
    });

    Route::post('/logout', [LoginController::class, 'destroy'])->name('logout');
    Route::get('/riwayat', [RiwayatController::class, 'index'])->name('riwayat');
    Route::get('/riwayat/unduh', [RiwayatController::class, 'unduh'])->name('riwayat.unduh');

    Route::get('/profil', [ProfilController::class, 'edit'])->name('profil');
    Route::put('/profil/sandi', [ProfilController::class, 'ubahSandi'])
        ->middleware('throttle:10,1,ubah-sandi-web')->name('profil.sandi');

    Route::middleware('role:Petani')->group(function () {
        Route::get('/dashboard', [DashboardController::class, 'petani'])->name('dashboard');
        Route::get('/klasifikasi', [KlasifikasiController::class, 'create'])->name('klasifikasi');
        Route::post('/klasifikasi', [KlasifikasiController::class, 'store']);
    });

    Route::middleware('role:Admin')->prefix('admin')->name('admin.')->group(function () {
        Route::get('/dashboard', [DashboardController::class, 'admin'])->name('dashboard');
        Route::get('/pengguna/unduh', [PenggunaController::class, 'unduh'])->name('pengguna.unduh');
        Route::resource('pengguna', PenggunaController::class)
            ->except('show')
            ->parameters(['pengguna' => 'pengguna']);
    });
});
