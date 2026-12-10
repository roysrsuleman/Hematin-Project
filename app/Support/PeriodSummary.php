<?php

namespace App\Support;

use Carbon\CarbonImmutable;

/**
 * All numbers shown on one summary card ("Minggu ini" / "Bulan ini").
 */
class PeriodSummary
{
    public function __construct(
        public readonly string $key,
        public readonly string $title,
        public readonly CarbonImmutable $start,
        public readonly CarbonImmutable $end,
        public readonly CarbonImmutable $today,
        public readonly int $allowance,
        public readonly int $spent,
    ) {}

    public function remaining(): int
    {
        return $this->allowance - $this->spent;
    }

    public function totalDays(): int
    {
        return (int) $this->start->diffInDays($this->end) + 1;
    }

    public function elapsedDays(): int
    {
        if ($this->today->lt($this->start)) {
            return 0;
        }

        if ($this->today->gt($this->end)) {
            return $this->totalDays();
        }

        return (int) $this->start->diffInDays($this->today) + 1;
    }

    /**
     * Days still available to spend, today included.
     */
    public function daysLeft(): int
    {
        return max(0, $this->totalDays() - $this->elapsedDays() + 1);
    }

    public function averagePerDay(): float
    {
        return $this->elapsedDays() > 0 ? $this->spent / $this->elapsedDays() : 0.0;
    }

    public function averagePerDayRounded(): int
    {
        return (int) (round($this->averagePerDay() / 100) * 100);
    }

    /**
     * Spending if the current daily pace continues for the whole period.
     */
    public function projectedTotal(): float
    {
        return $this->averagePerDay() * $this->totalDays();
    }

    public function projectedTotalRounded(): int
    {
        return (int) (round($this->projectedTotal() / 1000) * 1000);
    }

    public function safeDaily(): float
    {
        if ($this->daysLeft() === 0) {
            return 0.0;
        }

        return max(0, $this->remaining()) / $this->daysLeft();
    }

    /**
     * Rounded down to the nearest Rp500 so the advice stays realistic.
     */
    public function safeDailyRounded(): int
    {
        return (int) (floor($this->safeDaily() / 500) * 500);
    }

    public function usagePercent(): float
    {
        if ($this->allowance <= 0) {
            return 0.0;
        }

        return min(100, max(0, $this->spent / $this->allowance * 100));
    }

    public function timePercent(): float
    {
        if ($this->totalDays() === 0) {
            return 0.0;
        }

        return min(100, (float) $this->elapsedDays() / $this->totalDays() * 100);
    }

    /**
     * 1.0 means spending exactly on the ideal linear pace.
     */
    public function pace(): float
    {
        $ideal = $this->allowance * $this->elapsedDays() / max(1, $this->totalDays());

        return $ideal > 0 ? $this->spent / $ideal : 0.0;
    }

    public function status(): string
    {
        if ($this->allowance <= 0 || $this->remaining() < 0) {
            return 'boros';
        }

        if ($this->elapsedDays() === 0 || $this->spent === 0) {
            return 'aman';
        }

        if ($this->pace() > 1.2) {
            return 'boros';
        }

        if ($this->pace() >= 1.0) {
            return 'waspada';
        }

        return 'aman';
    }

    public function statusLabel(): string
    {
        return match ($this->status()) {
            'waspada' => 'Waspada',
            'boros' => 'Boros',
            default => 'Aman',
        };
    }

    public function statusMessage(): string
    {
        return match ($this->status()) {
            'waspada' => 'Sedikit di atas batas aman. Kurangi jajan beberapa hari ke depan.',
            'boros' => $this->remaining() < 0
                ? 'Jatah periode ini sudah terlewati. Rem pengeluaran mulai sekarang.'
                : 'Dengan pola ini, uang habis sebelum periode selesai.',
            default => 'Pengeluaran masih sesuai jalur. Pertahankan, ya.',
        };
    }

    /**
     * Predicted date the allowance runs out at the current daily pace.
     */
    public function runOutDate(): ?CarbonImmutable
    {
        $average = $this->averagePerDay();

        if ($average <= 0) {
            return null;
        }

        $days = (int) ceil($this->allowance / $average) - 1;

        return $this->start->addDays(max(0, $days));
    }

    public function runsOutWithinPeriod(): bool
    {
        return $this->runOutDate() !== null && $this->runOutDate()->lte($this->end);
    }

    public function runOutCaption(): string
    {
        if ($this->runOutDate() === null) {
            return 'Belum ada pengeluaran';
        }

        if ($this->remaining() <= 0) {
            return 'Jatah sudah terlampaui';
        }

        if (! $this->runsOutWithinPeriod()) {
            return 'Aman sampai akhir periode';
        }

        $days = (int) $this->today->diffInDays($this->runOutDate(), false);

        return match (true) {
            $days <= 0 => 'Diperkirakan habis hari ini',
            $days === 1 => 'Sekitar 1 hari lagi',
            default => 'Sekitar '.$days.' hari lagi',
        };
    }

    public function periodLabel(): string
    {
        if ($this->key === 'month') {
            return $this->start->translatedFormat('F Y');
        }

        if ($this->start->format('m Y') === $this->end->format('m Y')) {
            return $this->start->translatedFormat('j').' – '.$this->end->translatedFormat('j M Y');
        }

        return $this->start->translatedFormat('j M').' – '.$this->end->translatedFormat('j M Y');
    }

    public function progressLabel(): string
    {
        $elapsed = min($this->elapsedDays(), $this->totalDays());

        return 'Hari ke-'.$elapsed.' dari '.$this->totalDays();
    }
}
