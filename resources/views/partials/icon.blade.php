@php
    $icons = [
        'makan' => '<path d="M3 11h18a9 9 0 0 1-18 0Z"/><path d="M8 7c0-1.4 1-1.9 1-3M12 6c0-1.4 1-1.9 1-3M16 7c0-1.4 1-1.9 1-3"/>',
        'jajan' => '<path d="M4 8h12v6a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4V8Z"/><path d="M16 9h2.2a2.4 2.4 0 0 1 0 4.8H16"/><path d="M7.5 3v2M11.5 3v2"/>',
        'bensin' => '<path d="M4 20V5.5A2.5 2.5 0 0 1 6.5 3h4A2.5 2.5 0 0 1 13 5.5V20"/><path d="M3 20h11"/><path d="M13 9h2.5a2.5 2.5 0 0 1 2.5 2.5V16a2 2 0 0 0 4 0V9l-3-3"/><path d="M5.5 10h7"/>',
        'fotokopi' => '<path d="M8 8V5a1.5 1.5 0 0 1 1.5-1.5h5A1.5 1.5 0 0 1 16 5v3"/><rect x="4" y="8" width="16" height="7" rx="2"/><path d="M8 15h8v5.5H8z"/>',
        'lainnya' => '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3Z"/><path d="M9 8h6M9 12h6"/>',
        'info' => '<circle cx="12" cy="12" r="8.5"/><path d="M12 11.2v4.6"/><path d="M12 8.2h.01"/>',
        'lampu' => '<path d="M9.5 18h5"/><path d="M10.5 21h3"/><path d="M12 3.5A5.8 5.8 0 0 0 8.6 13.6c.5.4.9 1.1.9 1.9h5c0-.8.4-1.5.9-1.9A5.8 5.8 0 0 0 12 3.5Z"/>',
        'panah' => '<path d="M4.5 12h14"/><path d="m13 5.5 6.5 6.5-6.5 6.5"/>',
        'cek' => '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
        'kalender' => '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/>',
        'struk' => '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2V3Z"/><path d="M9 8h6M9 12h6M9 16h4"/>',
        'seru' => '<path d="M12 3.5 21 20H3L12 3.5Z"/><path d="M12 10v4.2"/><path d="M12 17.2h.01"/>',
        'tambah' => '<path d="M12 5v14M5 12h14"/>',
    ];
@endphp

<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">
    {!! $icons[$name] ?? $icons['lainnya'] !!}
</svg>
