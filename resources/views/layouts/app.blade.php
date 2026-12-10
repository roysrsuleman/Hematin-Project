<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>@yield('title', 'HEMATIN — Catat pengeluaran kos, tahu kapan uang habis')</title>
    <meta name="description" content="Catat pengeluaran harian anak kos dan lihat perkiraan kapan uang saku mingguan maupun bulanan habis.">

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="{{ asset('css/app.css') }}">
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
            <div class="alert alert--success" role="status">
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
</body>
</html>
