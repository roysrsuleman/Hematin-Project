@php
    $status = $summary->status();
    $remaining = $summary->remaining();
    $runOut = $summary->runOutDate();
    $remainingText = ($remaining < 0 ? '−' : '').\App\Support\Rupiah::format(abs($remaining));
    $statusIcons = ['aman' => 'cek', 'waspada' => 'seru', 'boros' => 'seru'];
@endphp

<article class="summary-card summary-card--{{ $status }}">
    <header class="summary-card__head">
        <div>
            <h2 class="summary-card__title">{{ $summary->title }}</h2>
            <p class="summary-card__range">{{ $summary->periodLabel() }} · {{ $summary->progressLabel() }}</p>
        </div>
        <span class="badge badge--{{ $status }}">
            <span class="badge__dot" aria-hidden="true"></span>
            {{ $summary->statusLabel() }}
        </span>
    </header>

    <div class="balance">
        <p class="balance__label">Sisa uang</p>
        <p class="balance__value {{ $remaining < 0 ? 'balance__value--minus' : '' }}">{{ $remainingText }}</p>
        <p class="balance__note">
            dari jatah <b>@rupiah($summary->allowance)</b> · terpakai <b>@rupiah($summary->spent)</b>
        </p>
    </div>

    <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
         aria-valuenow="{{ round($summary->usagePercent()) }}" aria-label="Pemakaian jatah {{ $summary->title }}">
        <span class="progress__fill" style="width: {{ $summary->usagePercent() }}%"></span>
        <span class="progress__marker" style="left: {{ min(99, $summary->timePercent()) }}%"
              title="Waktu periode berjalan {{ round($summary->timePercent()) }}%"></span>
    </div>
    <div class="progress__legend">
        <span><strong>{{ round($summary->usagePercent()) }}%</strong> jatah terpakai</span>
        <span>Waktu berjalan <strong>{{ round($summary->timePercent()) }}%</strong></span>
    </div>

    <dl class="metrics">
        <div class="metric">
            <dt class="metric__label">Rata-rata per hari</dt>
            <dd class="metric__value">@rupiah($summary->averagePerDayRounded())</dd>
            <dd class="metric__hint">dari {{ $summary->elapsedDays() }} hari berjalan</dd>
        </div>
        <div class="metric">
            <dt class="metric__label">Perkiraan total periode</dt>
            <dd class="metric__value {{ $summary->projectedTotal() > $summary->allowance ? 'metric__value--over' : '' }}">
                @rupiah($summary->projectedTotalRounded())
            </dd>
            <dd class="metric__hint">jatah @rupiah($summary->allowance)</dd>
        </div>
        <div class="metric">
            <dt class="metric__label">Jatah aman per hari</dt>
            <dd class="metric__value">@rupiah($summary->safeDailyRounded())</dd>
            <dd class="metric__hint">untuk {{ $summary->daysLeft() }} hari tersisa</dd>
        </div>
        <div class="metric">
            <dt class="metric__label">Perkiraan uang habis</dt>
            <dd class="metric__value">{{ $runOut ? $runOut->translatedFormat('j M Y') : '—' }}</dd>
            <dd class="metric__hint">{{ $summary->runOutCaption() }}</dd>
        </div>
    </dl>

    <p class="status-note status-note--{{ $status }}">
        <span class="status-note__icon" aria-hidden="true">
            @include('partials.icon', ['name' => $statusIcons[$status]])
        </span>
        <span><strong>{{ $summary->statusLabel() }}.</strong> {{ $summary->statusMessage() }}</span>
    </p>
</article>
