<?php

namespace Tests\Unit;

use App\Support\PeriodSummary;
use Carbon\CarbonImmutable;
use PHPUnit\Framework\TestCase;

class PeriodSummaryTest extends TestCase
{
    public function test_it_computes_the_weekly_metrics(): void
    {
        $summary = $this->weekSummary(150000);

        $this->assertSame(4, $summary->elapsedDays());
        $this->assertSame(4, $summary->daysLeft());
        $this->assertSame(37500.0, $summary->averagePerDay());
        $this->assertSame(262500.0, $summary->projectedTotal());
        $this->assertSame(37500.0, $summary->safeDaily());
        $this->assertSame(150000, $summary->remaining());
        $this->assertSame(50.0, $summary->usagePercent());
        $this->assertSame('aman', $summary->status());
    }

    public function test_status_is_waspada_when_spending_outpaces_the_period(): void
    {
        $summary = $this->weekSummary(190000);

        $this->assertSame('waspada', $summary->status());
        $this->assertGreaterThan(300000, $summary->projectedTotal());
    }

    public function test_status_is_boros_when_the_allowance_is_exceeded(): void
    {
        $summary = $this->weekSummary(320000);

        $this->assertSame(-20000, $summary->remaining());
        $this->assertSame(0.0, $summary->safeDaily());
        $this->assertSame('boros', $summary->status());
        $this->assertSame('Jatah sudah terlampaui', $summary->runOutCaption());
    }

    public function test_run_out_date_is_predicted_from_the_daily_average(): void
    {
        $summary = $this->weekSummary(150000);

        $this->assertSame('2026-12-14', $summary->runOutDate()->toDateString());
        $this->assertFalse($summary->runsOutWithinPeriod());
        $this->assertSame('Aman sampai akhir periode', $summary->runOutCaption());
    }

    public function test_there_is_no_run_out_date_without_expenses(): void
    {
        $summary = $this->weekSummary(0);

        $this->assertNull($summary->runOutDate());
        $this->assertSame('Belum ada pengeluaran', $summary->runOutCaption());
    }

    private function weekSummary(int $spent): PeriodSummary
    {
        $today = CarbonImmutable::parse('2026-12-10')->startOfDay();
        $start = $today->startOfWeek(CarbonImmutable::MONDAY);

        return new PeriodSummary(
            key: 'week',
            title: 'Minggu ini',
            start: $start,
            end: $start->addDays(6),
            today: $today,
            allowance: 300000,
            spent: $spent,
        );
    }
}
