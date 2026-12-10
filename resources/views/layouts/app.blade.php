<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'HEMATIN — Catat pengeluaran kos, tahu kapan uang habis')</title>
    <meta name="description" content="Catat pengeluaran harian anak kos dan lihat perkiraan kapan uang saku mingguan maupun bulanan habis.">
    <meta name="csrf-token" content="{{ csrf_token() }}">

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    @php
        $cssVersion = is_file(public_path('css/app.css')) ? filemtime(public_path('css/app.css')) : 1;
        $jsVersion = is_file(public_path('js/app.js')) ? filemtime(public_path('js/app.js')) : 1;
    @endphp
    <link rel="stylesheet" href="{{ asset('css/app.css') }}?v={{ $cssVersion }}">
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%2316795a'/%3E%3Ctext x='32' y='44' font-family='Arial, sans-serif' font-size='34' font-weight='bold' fill='white' text-anchor='middle'%3EH%3C/text%3E%3C/svg%3E">
</head>
<body>
    <a class="skip-link" href="#konten">Lewati ke konten</a>

    <header class="topbar">
        <div class="container topbar__inner">
            <a href="{{ route('dashboard') }}" class="brand" aria-label="HEMATIN — beranda">
                <span class="brand__mark" aria-hidden="true">H</span>
                <span class="brand__text">
                    <strong>HEMATIN</strong>
                    <small>Kelola uang kos</small>
                </span>
            </a>

            <div class="topbar__meta">
                <span class="date-chip">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <rect x="3.5" y="5" width="17" height="15.5" rx="3"></rect>
                        <path d="M8 3v4M16 3v4M3.5 10h17"></path>
                    </svg>
                    {{ now()->translatedFormat('l, j M Y') }}
                </span>
                <span class="pill pill--ghost">Tanpa login</span>
            </div>
        </div>
    </header>

    <main class="container page" id="konten">
        @if (session('status'))
            <div class="alert alert--success" role="status" data-flash>
                <span class="alert__icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="m5 12.5 4.5 4.5L19 7.5"></path>
                    </svg>
                </span>
                <span>{{ session('status') }}</span>
            </div>
        @endif

        @yield('content')
    </main>

    <footer class="site-footer">
        <div class="container site-footer__inner">
            <p><strong>HEMATIN</strong> — pencatat pengeluaran anak kos.</p>
            <p>Proyek tugas kuliah · Laravel · data tersimpan di SQLite</p>
        </div>
    </footer>

    <div class="toast-stack" data-toast-stack aria-live="polite" aria-atomic="false"></div>

    <dialog class="modal" id="delete-dialog" aria-labelledby="delete-dialog-title">
        <form method="dialog" class="modal__body">
            <span class="modal__icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M4 7h16M9.5 7V5.5A1.5 1.5 0 0 1 11 4h2a1.5 1.5 0 0 1 1.5 1.5V7M6.5 7l.8 11.3A1.7 1.7 0 0 0 9 20h6a1.7 1.7 0 0 0 1.7-1.7L17.5 7"></path>
                    <path d="M10.2 11v5.2M13.8 11v5.2"></path>
                </svg>
            </span>
            <h2 class="modal__title" id="delete-dialog-title">Hapus pengeluaran?</h2>
            <p class="modal__text" data-dialog-text>Transaksi ini akan dihapus dari catatanmu.</p>
            <div class="modal__actions">
                <button type="submit" value="cancel" class="btn btn--secondary">Batal</button>
                <button type="submit" value="confirm" class="btn btn--danger">Ya, hapus</button>
            </div>
        </form>
    </dialog>

    <script src="{{ asset('js/app.js') }}?v={{ $jsVersion }}" defer></script>
</body>
</html>
