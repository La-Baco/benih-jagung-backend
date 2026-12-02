<?php

namespace App\Notifications;

use Illuminate\Bus\Queueable;
use Illuminate\Notifications\Messages\MailMessage;
use Illuminate\Notifications\Notification;
use Illuminate\Support\Facades\Log;
use Throwable;

// Email pemberitahuan setelah kata sandi diganti (dari halaman Profil, aplikasi Android, atau tautan lupa sandi),
// supaya pemilik akun tahu bila ada perubahan yang tidak ia lakukan.
class SandiDiubah extends Notification
{
    use Queueable;

    // Kata sandi tetap berganti walau email gagal terkirim (misalnya SMTP belum diatur); kegagalannya dicatat di log.
    public static function kirimKe(object $pengguna): void
    {
        try {
            $pengguna->notify(new self);
        } catch (Throwable $e) {
            Log::warning('Email pemberitahuan ganti kata sandi gagal dikirim: '.$e->getMessage());
        }
    }

    public function via(object $pengguna): array
    {
        return ['mail'];
    }

    public function toMail(object $pengguna): MailMessage
    {
        return (new MailMessage)
            ->subject('Kata sandi akun Anda telah diubah')
            ->greeting('Halo, '.$pengguna->nama)
            ->line('Kata sandi akun '.$pengguna->email.' baru saja diubah pada '.now()->format('d/m/Y H:i').' WIB.')
            ->line('Bila Anda tidak melakukannya, segera atur ulang kata sandi lewat menu "Lupa kata sandi" di halaman login.')
            ->salutation('Klasifikasi Benih Jagung Ketan Putih');
    }
}
