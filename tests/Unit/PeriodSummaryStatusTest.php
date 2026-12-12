<?php

namespace Tests\Unit;

use App\Support\PeriodSummary;
use Carbon\CarbonImmutable;
use PHPUnit\Framework\TestCase;

/**
 * Uji jalur dasar (basis path testing) untuk App\Support\PeriodSummary::status().
 *
 * CFG fungsi status() — 12 simpul, 17 sisi, V(G) = 17 - 12 + 2 = 7 (P + 1 = 6 + 1 = 7):
 *
 *   N1  masuk
 *   N2  allowance <= 0          --Ya--> N3 (boros)
 *   N4  remaining < 0           --Ya--> N3
 *   N5  elapsedDays == 0        --Ya--> N6 (aman)
 *   N7  spent == 0              --Ya--> N6
 *   N8  pace > 1.2              --Ya--> N3
 *   N10 pace >= 1.0             --Ya--> N9 (waspada), --Tidak--> N11 (aman)
 *   N3/N6/N9/N11 -> N12 keluar
 *
 * Setiap fungsi uji di bawah mencatat urutan simpul yang seharusnya dilalui pada nama
 * metodenya, dan memeriksa nilai predikat (allowance, remaining, elapsedDays, spent, pace)
 * sehingga cabang yang diambil dapat dibuktikan tanpa alat pengukur cakupan kode.
 *
 * Basis data uji: periode mingguan 7-13 Desember 2026, hari ini 10 Desember 2026
 * sehingga totalDays = 7 dan elapsedDays = 4 (laju ideal = allowance x 4/7).
 */
class PeriodSummaryStatusTest extends TestCase
{
    // ---------------------------------------------------------------------
    // Tujuh jalur independen (P1-P7)
    // ---------------------------------------------------------------------

    /** P1: N1 -> N2 -Ya-> N3 -> N12. Jatah nol. */
    public function test_p1_allowance_zero_returns_boros(): void
    {
        $summary = $this->summary(allowance: 0, spent: 0);

        $this->assertSame(0, $summary->allowance, 'Predikat N2 (allowance <= 0) bernilai benar.');
        $this->assertSame(0, $summary->remaining());
        $this->assertSame('boros', $summary->status());
        $this->assertSame('Boros', $summary->statusLabel());
    }

    /** P2: N1 -> N2 -Tidak-> N4 -Ya-> N3 -> N12. Sisa uang minus sebelum laju diperiksa. */
    public function test_p2_minus_remaining_returns_boros(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 320000);

        $this->assertGreaterThan(0, $summary->allowance, 'Predikat N2 bernilai salah.');
        $this->assertSame(-20000, $summary->remaining(), 'Predikat N4 (remaining < 0) bernilai benar.');
        $this->assertSame('boros', $summary->status());
        // Pesan ini hanya keluar dari cabang "sisa minus", bukan dari cabang laju.
        $this->assertSame('Jatah periode ini sudah terlewati. Rem pengeluaran mulai sekarang.', $summary->statusMessage());
    }

    /** P3: N1 -> N2 -> N4 -> N5 -Ya-> N6 -> N12. Hari ini sebelum periode dimulai. */
    public function test_p3_period_not_started_returns_aman(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 0, today: '2026-12-06');

        $this->assertGreaterThanOrEqual(0, $summary->remaining(), 'Predikat N4 bernilai salah.');
        $this->assertSame(0, $summary->elapsedDays(), 'Predikat N5 (elapsedDays == 0) bernilai benar.');
        $this->assertSame('aman', $summary->status());
    }

    /** P4: N1 -> N2 -> N4 -> N5 -> N7 -Ya-> N6 -> N12. Belum ada pengeluaran. */
    public function test_p4_no_spending_returns_aman(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 0);

        $this->assertSame(4, $summary->elapsedDays(), 'Predikat N5 bernilai salah (periode sudah berjalan).');
        $this->assertSame(0, $summary->spent, 'Predikat N7 (spent == 0) bernilai benar.');
        $this->assertSame(0.0, $summary->pace());
        $this->assertSame('aman', $summary->status());
    }

    /** P5: N1 -> N2 -> N4 -> N5 -> N7 -> N8 -Ya-> N3 -> N12. Laju > 120% tetapi sisa masih positif. */
    public function test_p5_pace_above_120_percent_returns_boros(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 210000);

        $this->assertSame(90000, $summary->remaining(), 'Predikat N4 bernilai salah (sisa masih positif).');
        $this->assertGreaterThan(0, $summary->spent, 'Predikat N7 bernilai salah.');
        $this->assertGreaterThan(1.2, $summary->pace(), 'Predikat N8 (pace > 1.2) bernilai benar.');
        $this->assertSame('boros', $summary->status());
        // Pesan berbeda dari P2: bukti bahwa jalur boros ini lewat N7, bukan N3.
        $this->assertSame('Dengan pola ini, uang habis sebelum periode selesai.', $summary->statusMessage());
    }

    /** P6: N1 -> N2 -> N4 -> N5 -> N7 -> N8 -> N10 -Ya-> N9 -> N12. Laju 100%-120%. */
    public function test_p6_pace_between_100_and_120_percent_returns_waspada(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 200000);

        $this->assertGreaterThan(0, $summary->remaining(), 'Predikat N4 bernilai salah.');
        $this->assertLessThanOrEqual(1.2, $summary->pace(), 'Predikat N8 bernilai salah.');
        $this->assertGreaterThanOrEqual(1.0, $summary->pace(), 'Predikat N10 (pace >= 1.0) bernilai benar.');
        $this->assertSame('waspada', $summary->status());
        $this->assertSame('Waspada', $summary->statusLabel());
    }

    /** P7: N1 -> N2 -> N4 -> N5 -> N7 -> N8 -> N10 -Tidak-> N11 -> N12. Laju < 100%. */
    public function test_p7_pace_below_100_percent_returns_aman(): void
    {
        $summary = $this->summary(allowance: 300000, spent: 150000);

        $this->assertGreaterThan(0, $summary->spent, 'Predikat N7 bernilai salah.');
        $this->assertLessThanOrEqual(1.2, $summary->pace(), 'Predikat N8 bernilai salah.');
        $this->assertLessThan(1.0, $summary->pace(), 'Predikat N10 (pace >= 1.0) bernilai salah.');
        $this->assertSame('aman', $summary->status());
        $this->assertSame('Pengeluaran masih sesuai jalur. Pertahankan, ya.', $summary->statusMessage());
    }

    // ---------------------------------------------------------------------
    // Nilai tepat di batas (memastikan perbandingan > dan >= tidak tertukar)
    // ---------------------------------------------------------------------

    /** Laju tepat 120% (24/20) harus Waspada, bukan Boros: N8 memakai ">". */
    public function test_pace_exactly_120_percent_returns_waspada(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 240000);

        $this->assertEqualsWithDelta(200000.0, $summary->allowance * $summary->elapsedDays() / $summary->totalDays(), 0.01);
        $this->assertEqualsWithDelta(1.2, $summary->pace(), 1e-12);
        $this->assertSame(110000, $summary->remaining());
        $this->assertSame('waspada', $summary->status());
    }

    /** Laju satu rupiah di atas 120% harus Boros: N8 bernilai benar. */
    public function test_pace_one_rupiah_above_120_percent_returns_boros(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 240001);

        $this->assertGreaterThan(1.2, $summary->pace());
        $this->assertGreaterThan(0, $summary->remaining());
        $this->assertSame('boros', $summary->status());
    }

    /** Laju tepat 100% (20/20) harus Waspada: N10 memakai ">=". */
    public function test_pace_exactly_100_percent_returns_waspada(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 200000);

        $this->assertEqualsWithDelta(1.0, $summary->pace(), 1e-12);
        $this->assertSame('waspada', $summary->status());
    }

    /** Laju satu rupiah di bawah 100% harus Aman: N10 bernilai salah. */
    public function test_pace_one_rupiah_below_100_percent_returns_aman(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 199999);

        $this->assertLessThan(1.0, $summary->pace());
        $this->assertSame('aman', $summary->status());
    }

    /** Sisa tepat nol (bukan minus) tidak memicu N4; status ditentukan laju di N8. */
    public function test_remaining_exactly_zero_falls_through_to_the_pace_check(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 350000);

        $this->assertSame(0, $summary->remaining(), 'Predikat N4 bernilai salah karena 0 bukan minus.');
        $this->assertGreaterThan(1.2, $summary->pace());
        $this->assertSame('boros', $summary->status());
        $this->assertSame('Dengan pola ini, uang habis sebelum periode selesai.', $summary->statusMessage());
    }

    /**
     * Pengamatan: pada hari terakhir dengan sisa tepat nol, laju = 100% sehingga
     * status "waspada" (sesuai aturan README: boros hanya bila sisa minus atau laju > 120%).
     */
    public function test_last_day_with_zero_remaining_reports_waspada(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 350000, today: '2026-12-13');

        $this->assertSame(7, $summary->elapsedDays());
        $this->assertSame(0, $summary->remaining());
        $this->assertEqualsWithDelta(1.0, $summary->pace(), 1e-12);
        $this->assertSame('waspada', $summary->status());
    }

    /** Pengamatan: status ditentukan laju, bukan sisa, ketika jatah dan pengeluaran sama besar. */
    public function test_status_uses_pace_even_when_allowance_equals_spending(): void
    {
        $summary = $this->summary(allowance: 350000, spent: 350000, today: '2026-12-08');

        $this->assertSame(2, $summary->elapsedDays());
        $this->assertEqualsWithDelta(3.5, $summary->pace(), 1e-12);
        $this->assertSame('boros', $summary->status());
    }

    private function summary(int $allowance, int $spent, string $today = '2026-12-10'): PeriodSummary
    {
        $day = CarbonImmutable::parse($today)->startOfDay();
        $start = CarbonImmutable::parse('2026-12-07')->startOfDay();

        return new PeriodSummary(
            key: 'week',
            title: 'Minggu ini',
            start: $start,
            end: $start->addDays(6),
            today: $day,
            allowance: $allowance,
            spent: $spent,
        );
    }
}
