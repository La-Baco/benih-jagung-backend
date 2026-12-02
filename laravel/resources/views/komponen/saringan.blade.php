{{-- Pencarian, filter peran, dan unduhan di atas tabel. Parameter: $rute, $ruteUnduh, $petunjuk, $denganPeran --}}
@php($peran = request('peran'))
<form method="GET" action="{{ route($rute) }}" class="saringan" role="search">
    {{-- Urutan yang sedang dipakai tetap dibawa saat mencari atau memfilter. --}}
    @foreach (['urut', 'arah'] as $kunci)
        @if (request()->filled($kunci))
            <input type="hidden" name="{{ $kunci }}" value="{{ request($kunci) }}">
        @endif
    @endforeach

    <div class="saringan-cari">
        <label for="cari">Cari</label>
        <input type="search" id="cari" name="cari" value="{{ request('cari') }}" placeholder="{{ $petunjuk }}" maxlength="100">
    </div>

    @if ($denganPeran)
        <div class="saringan-peran">
            <label for="peran">Peran</label>
            <select id="peran" name="peran" onchange="this.form.submit()">
                <option value="">Semua</option>
                @foreach (['Admin', 'Petani'] as $pilihan)
                    <option value="{{ $pilihan }}" @selected($peran === $pilihan)>{{ $pilihan }}</option>
                @endforeach
            </select>
        </div>
    @endif

    <div class="saringan-tombol">
        <button type="submit" class="tombol">Cari</button>
        <a href="{{ route($rute) }}" class="tombol tombol-garis">Reset</a>
        <a href="{{ route($ruteUnduh, request()->only(['cari', 'peran', 'urut', 'arah'])) }}" class="tombol tombol-garis">Unduh (CSV)</a>
    </div>
</form>
