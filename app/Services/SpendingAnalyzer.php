<?php

namespace App\Services;

use App\Models\Expense;
use App\Models\Setting;
use App\Support\PeriodSummary;
use Carbon\CarbonImmutable;

class SpendingAnalyzer
{
    /**
     * Build the weekly and monthly summary cards for the given day.
     *
     * @return array{week: PeriodSummary, month: PeriodSummary}
     */
    public function summaries(?CarbonImmutable $today = null, ?Setting $setting = null): array
    {
        $today = ($today ?? CarbonImmutable::now())->startOfDay();
        $setting ??= Setting::current();

        $weekStart = $today->startOfWeek(CarbonImmutable::MONDAY);
        $weekEnd = $weekStart->addDays(6);
        $monthStart = $today->startOfMonth();
        $monthEnd = $today->endOfMonth();

        return [
            'week' => new PeriodSummary(
                key: 'week',
                title: 'Minggu ini',
                start: $weekStart,
                end: $weekEnd,
                today: $today,
                allowance: $setting->weekly_allowance,
                spent: $this->spentBetween($weekStart, $weekEnd),
            ),
            'month' => new PeriodSummary(
                key: 'month',
                title: 'Bulan ini',
                start: $monthStart,
                end: $monthEnd,
                today: $today,
                allowance: $setting->monthly_allowance,
                spent: $this->spentBetween($monthStart, $monthEnd),
            ),
        ];
    }

    private function spentBetween(CarbonImmutable $start, CarbonImmutable $end): int
    {
        return (int) Expense::query()
            ->whereBetween('spent_on', [$start->toDateString(), $end->toDateString()])
            ->sum('amount');
    }
}
