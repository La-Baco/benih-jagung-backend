// Ikon mata: menampilkan dan menyembunyikan kata sandi secara bergantian.
document.querySelectorAll('[data-mata]').forEach(function (tombol) {
    tombol.addEventListener('click', function () {
        var kolom = document.getElementById(tombol.dataset.mata);
        var tampil = kolom.type === 'password';
        kolom.type = tampil ? 'text' : 'password';
        tombol.setAttribute('aria-pressed', tampil ? 'true' : 'false');
        tombol.setAttribute('aria-label', tampil ? 'Sembunyikan kata sandi' : 'Tampilkan kata sandi');
        // Ikon berupa <svg>, yang tidak punya properti .hidden, jadi atributnya diubah langsung.
        tombol.querySelector('.mata-buka').toggleAttribute('hidden', tampil);
        tombol.querySelector('.mata-tutup').toggleAttribute('hidden', !tampil);
    });
});

// Tombol Reset: mengosongkan semua isian form. <button type="reset"> tidak dipakai karena hanya
// mengembalikan nilai awal, padahal email bisa sudah terisi dari percobaan login sebelumnya.
document.querySelectorAll('[data-kosongkan]').forEach(function (tombol) {
    tombol.addEventListener('click', function () {
        var form = document.getElementById(tombol.dataset.kosongkan);
        form.querySelectorAll('input:not([type=hidden])').forEach(function (kolom) {
            if (kolom.type === 'checkbox') {
                kolom.checked = false;
            } else {
                kolom.value = '';
            }
        });
        var pertama = form.querySelector('input:not([type=hidden])');
        if (pertama) pertama.focus();
    });
});

