<?php

namespace Tests\Feature;

use App\Models\RiwayatKlasifikasi;
use App\Models\User;
use App\Notifications\SandiDiubah;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Notification;
use Tests\TestCase;

// Revisi sistem: fitur Dataset dan Model dihapus, login dengan Reset dan "Ingat saya", halaman Profil
// (ganti kata sandi), tabel dengan No/ID, pencarian, urutan, filter peran, dan unduhan, serta pencarian
// riwayat dan ubah kata sandi di API aplikasi Android.
class RevisiSistemTest extends TestCase
{
    use RefreshDatabase;

    private function admin(array $isi = []): User
    {
        return User::factory()->create(['role' => 'Admin', 'password' => '12345678'] + $isi);
    }

    private function riwayat(User $pengguna, string $hasil, float $skor = 90, ?string $waktu = null): RiwayatKlasifikasi
    {
        $r = RiwayatKlasifikasi::create([
            'user_id' => $pengguna->id, 'path_gambar' => 'riwayat/x.jpg', 'hasil_prediksi' => $hasil, 'skor_kepercayaan' => $skor,
        ]);
        if ($waktu) {
            $r->forceFill(['created_at' => $waktu])->save();
        }

        return $r;
    }

    public function test_menu_dan_alamat_dataset_serta_model_sudah_dihapus(): void
    {
        $admin = $this->admin();

        $this->actingAs($admin)->get('/admin/dashboard')->assertOk()
            ->assertDontSee('>Dataset<', false)->assertDontSee('>Model<', false)->assertSee('>Profil<', false);
        $this->actingAs($admin)->get('/admin/dataset')->assertNotFound();
        $this->actingAs($admin)->get('/admin/model')->assertNotFound();
    }

    public function test_profil_di_pojok_kanan_atas_dan_logout_di_menu_samping(): void
    {
        $html = $this->actingAs($this->admin(['nama' => 'Admin Utama']))->get('/admin/dashboard')->assertOk()->getContent();

        $menuSamping = substr($html, strpos($html, '<aside'), strpos($html, '</aside>') - strpos($html, '<aside'));
        $kepala = substr($html, strpos($html, '<div class="kepala-isi">'), 1500);

        $this->assertStringNotContainsString('Profil', $menuSamping);
        $this->assertStringContainsString('action="'.route('logout').'"', $menuSamping);
        $this->assertStringContainsString('href="'.route('profil').'" class="tautan-profil', $kepala);
        $this->assertStringContainsString('Admin Utama', $kepala);
        $this->assertStringNotContainsString('/logout', $kepala);
    }

    public function test_halaman_login_memuat_reset_dan_ingat_saya(): void
    {
        $this->get('/login')->assertOk()
            ->assertSee('name="ingat"', false)->assertSee('Ingat saya')
            ->assertSee('data-kosongkan="form-login"', false)->assertSee('>Reset<', false);
    }

    public function test_ingat_saya_menyimpan_cookie_remember(): void
    {
        $this->admin(['email' => 'admin@benih.test']);

        $respon = $this->post('/login', ['email' => 'admin@benih.test', 'password' => '12345678', 'ingat' => '1']);

        $respon->assertRedirect('/');
        $this->assertNotNull(User::where('email', 'admin@benih.test')->value('remember_token'));
        $this->assertTrue(collect($respon->headers->getCookies())
            ->contains(fn ($c) => str_starts_with($c->getName(), 'remember_web_')));
    }

    public function test_login_tanpa_ingat_saya_tidak_menyimpan_cookie_remember(): void
    {
        $this->admin(['email' => 'admin@benih.test']);

        $respon = $this->post('/login', ['email' => 'admin@benih.test', 'password' => '12345678']);

        $this->assertFalse(collect($respon->headers->getCookies())
            ->contains(fn ($c) => str_starts_with($c->getName(), 'remember_web_')));
    }

    public function test_profil_mengganti_kata_sandi_dan_mengirim_email(): void
    {
        Notification::fake();
        $admin = $this->admin();

        $this->actingAs($admin)->get('/profil')->assertOk()
            ->assertSee('Kata sandi lama')->assertSee('Konfirmasi kata sandi baru');

        $this->actingAs($admin)->put('/profil/sandi', [
            'sandi_lama' => '12345678', 'password' => 'sandiBaru99', 'password_confirmation' => 'sandiBaru99',
        ])->assertRedirect('/profil')->assertSessionHas('pesan', 'Kata sandi berhasil diubah.');

        $this->assertTrue(Hash::check('sandiBaru99', $admin->fresh()->password));
        Notification::assertSentTo($admin, SandiDiubah::class);
    }

    public function test_profil_menolak_sandi_lama_salah_dan_konfirmasi_beda(): void
    {
        $admin = $this->admin();

        $this->actingAs($admin)->from('/profil')->put('/profil/sandi', [
            'sandi_lama' => 'salah1234', 'password' => 'sandiBaru99', 'password_confirmation' => 'sandiBaru99',
        ])->assertSessionHasErrors(['sandi_lama' => 'Kata sandi lama salah.']);

        $this->actingAs($admin)->from('/profil')->put('/profil/sandi', [
            'sandi_lama' => '12345678', 'password' => 'sandiBaru99', 'password_confirmation' => 'lain12345',
        ])->assertSessionHasErrors(['password' => 'Konfirmasi kata sandi baru tidak sama.']);

        $this->assertTrue(Hash::check('12345678', $admin->fresh()->password));
    }

    public function test_tabel_pengguna_cari_filter_urut_dan_nomor(): void
    {
        $admin = $this->admin(['nama' => 'Admin Utama', 'email' => 'utama@benih.test']);
        // Admin yang sedang masuk selalu tampil di menu akun, jadi filter diperiksa dengan admin kedua.
        $this->admin(['nama' => 'Admin Kedua', 'email' => 'kedua@benih.test']);
        $budi = User::factory()->create(['nama' => 'Budi', 'email' => 'budi@benih.test']);
        User::factory()->create(['nama' => 'Siti', 'email' => 'siti@benih.test']);

        $this->actingAs($admin)->get('/admin/pengguna')->assertOk()
            ->assertSee('<th>No</th>', false)->assertSee('Unduh (CSV)');

        $this->actingAs($admin)->get('/admin/pengguna?cari=budi')->assertOk()
            ->assertSee('budi@benih.test')->assertDontSee('siti@benih.test');

        $this->actingAs($admin)->get('/admin/pengguna?cari='.$budi->id)->assertOk()->assertSee('budi@benih.test');

        $this->actingAs($admin)->get('/admin/pengguna?peran=Admin')->assertOk()
            ->assertSee('kedua@benih.test')->assertDontSee('budi@benih.test');

        $this->actingAs($admin)->get('/admin/pengguna?peran=Petani&urut=nama&arah=desc')->assertOk()
            ->assertSeeInOrder(['siti@benih.test', 'budi@benih.test'])->assertDontSee('kedua@benih.test');
    }

    public function test_urutan_tidak_dikenal_diabaikan(): void
    {
        $admin = $this->admin();

        $this->actingAs($admin)->get('/admin/pengguna?urut=password&arah=drop')->assertOk();
        $this->actingAs($admin)->get('/riwayat?urut=path_gambar')->assertOk();
    }

    public function test_unduh_pengguna_mengikuti_filter(): void
    {
        $admin = $this->admin(['nama' => 'Admin Utama']);
        User::factory()->create(['nama' => 'Budi', 'email' => 'budi@benih.test']);

        $respon = $this->actingAs($admin)->get('/admin/pengguna/unduh?peran=Petani');

        $respon->assertOk()->assertHeader('content-type', 'text/csv; charset=UTF-8');
        $isi = $respon->streamedContent();
        $this->assertStringContainsString('No;ID;Nama;Email;Peran;Terdaftar', $isi);
        $this->assertStringContainsString('budi@benih.test', $isi);
        $this->assertStringNotContainsString('Admin Utama', $isi);
    }

    public function test_tabel_riwayat_cari_filter_dan_unduh(): void
    {
        $admin = $this->admin();
        $budi = User::factory()->create(['nama' => 'Budi']);
        $siti = User::factory()->create(['nama' => 'Siti']);
        $this->riwayat($budi, 'Layak', 97.5, '2026-11-27 10:00:00');
        $this->riwayat($siti, 'Tidak Layak', 88, '2026-11-28 09:00:00');

        $this->actingAs($admin)->get('/riwayat')->assertOk()->assertSee('<th>No</th>', false)->assertSee('<th>Peran</th>', false);

        // "layak" hanya kelas Layak, bukan "Tidak Layak".
        $this->actingAs($admin)->get('/riwayat?cari=layak')->assertOk()->assertSee('Budi')->assertDontSee('Siti');
        $this->actingAs($admin)->get('/riwayat?cari=tidak')->assertOk()->assertSee('Siti')->assertDontSee('Budi');
        $this->actingAs($admin)->get('/riwayat?cari=28/11/2026')->assertOk()->assertSee('Siti')->assertDontSee('Budi');
        $this->actingAs($admin)->get('/riwayat?cari=budi')->assertOk()->assertSee('Budi')->assertDontSee('Siti');
        $this->actingAs($admin)->get('/riwayat?peran=Admin')->assertOk()->assertSee('Tidak ada riwayat yang cocok.');
        $this->actingAs($admin)->get('/riwayat?urut=skor_kepercayaan&arah=asc')->assertOk()->assertSeeInOrder(['88,00%', '97,50%']);

        $isi = $this->actingAs($admin)->get('/riwayat/unduh?cari=layak')->streamedContent();
        $this->assertStringContainsString('Budi', $isi);
        $this->assertStringContainsString('97,50', $isi);
        $this->assertStringNotContainsString('Siti', $isi);
    }

    public function test_api_riwayat_bisa_dicari_dan_ringkasan_tetap_utuh(): void
    {
        $petani = User::factory()->create();
        $this->riwayat($petani, 'Layak');
        $this->riwayat($petani, 'Tidak Layak');
        $this->riwayat($petani, 'Tidak Layak');

        $this->actingAs($petani, 'sanctum')->getJson('/api/riwayat?cari=tidak layak')->assertOk()
            ->assertJsonPath('total', 2)
            ->assertJsonPath('ringkasan.layak', 1)
            ->assertJsonPath('ringkasan.tidak_layak', 2);

        $this->actingAs($petani, 'sanctum')->getJson('/api/riwayat?cari=layak')->assertOk()->assertJsonPath('total', 1);
    }

    public function test_api_ubah_sandi_mencabut_token_hp_lain(): void
    {
        Notification::fake();
        $petani = User::factory()->create(['email' => 'petani@benih.test', 'password' => '12345678']);
        $tokenLain = $petani->createToken('hp-lain')->plainTextToken;
        $tokenIni = $petani->createToken('hp-ini')->plainTextToken;

        $this->withToken($tokenIni)->putJson('/api/ubah-sandi', [
            'sandi_lama' => '12345678', 'password' => 'sandiBaru99', 'password_confirmation' => 'sandiBaru99',
        ])->assertOk()->assertJsonPath('message', 'Kata sandi berhasil diubah.');

        $this->assertTrue(Hash::check('sandiBaru99', $petani->fresh()->password));
        $this->assertSame(['hp-ini'], $petani->tokens()->pluck('name')->all());
        $this->assertNotSame($tokenLain, $tokenIni);
        Notification::assertSentTo($petani, SandiDiubah::class);
    }

    public function test_api_ubah_sandi_menolak_sandi_lama_salah(): void
    {
        $petani = User::factory()->create(['password' => '12345678']);

        $this->actingAs($petani, 'sanctum')->putJson('/api/ubah-sandi', [
            'sandi_lama' => 'salah1234', 'password' => 'sandiBaru99', 'password_confirmation' => 'sandiBaru99',
        ])->assertStatus(422)->assertJsonPath('errors.sandi_lama.0', 'Kata sandi lama salah.');
    }

    public function test_reset_lewat_email_mengirim_pemberitahuan(): void
    {
        Notification::fake();
        $admin = $this->admin(['email' => 'admin@benih.test']);
        $token = app('auth.password.broker')->createToken($admin);

        $this->post('/reset-sandi', [
            'token' => $token, 'email' => 'admin@benih.test', 'password' => 'sandiBaru99', 'password_confirmation' => 'sandiBaru99',
        ])->assertRedirect(route('password.selesai'));

        Notification::assertSentTo($admin, SandiDiubah::class);
    }
}
