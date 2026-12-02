{{-- Judul kolom yang bisa diklik untuk mengurutkan. Parameter: $kolom, $label, $bawaan (kolom urut bawaan), $arahBawaan --}}
@php
    $urutNow = request('urut', $bawaan);
    $arahNow = request('arah', $arahBawaan);
    $aktif = $urutNow === $kolom;
    $arahBaru = $aktif && $arahNow === 'asc' ? 'desc' : 'asc';
@endphp
<th aria-sort="{{ $aktif ? ($arahNow === 'asc' ? 'ascending' : 'descending') : 'none' }}">
    <a href="{{ request()->fullUrlWithQuery(['urut' => $kolom, 'arah' => $arahBaru, 'page' => null]) }}" class="urut{{ $aktif ? ' urut-aktif' : '' }}">
        {{ $label }}
        <span aria-hidden="true">{{ $aktif ? ($arahNow === 'asc' ? '▲' : '▼') : '↕' }}</span>
    </a>
</th>
