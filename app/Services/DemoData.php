<?php

namespace App\Services;

use App\Models\Expense;
use App\Models\Setting;
use Carbon\CarbonImmutable;
use Illuminate\Support\Facades\DB;

/**
 * Fills the app with believable sample expenses the first time it is opened,
 * so the summary cards can be tried without any setup.
 */
class DemoData
{
    public function seedIfEmpty(): void
    {
        if (Expense::query()->exists()) {
            return;
        }

        DB::transaction(function () {
            Setting::current();

            $today = CarbonImmutable::today();
            $start = $today->startOfMonth();

            // Keep the weekly card useful even when the month just started.
            if ((int) $start->diffInDays($today) < 6) {
                $start = $today->subDays(6);
            }

            $rows = [];

            for ($date = $start; $date->lte($today); $date = $date->addDay()) {
                $seed = crc32($date->toDateString());

                $amount = function (int $min, int $max, int $shift) use ($seed): int {
                    $steps = intdiv($max - $min, 500);

                    return $min + (($seed >> $shift) % ($steps + 1)) * 500;
                };

                $pick = fn (array $items, int $shift) => $items[($seed >> $shift) % count($items)];

                $entries = [
                    ['makan', $pick([
                        'Nasi campur warung Bu Tini',
                        'Ayam geprek + es teh',
                        'Mie ayam porsi biasa',
                        'Nasi uduk + tempe',
                        'Pecel lele malam',
                    ], 0), $amount(12000, 18000, 2)],
                    ['makan', $pick([
                        'Indomie + telur',
                        'Nasi + lauk sisa siang',
                        'Bubur ayam',
                        'Roti + susu',
                        'Sate ayam',
                    ], 4), $amount(13000, 20000, 6)],
                ];

                if ($seed % 3 !== 0) {
                    $entries[] = ['jajan', $pick([
                        'Es kopi susu',
                        'Gorengan sore',
                        'Boba',
                        'Ciki & minuman',
                        'Martabak mini',
                    ], 8), $amount(7000, 14000, 10)];
                }

                if ($date->dayOfWeek === CarbonImmutable::TUESDAY || $seed % 5 === 0) {
                    $entries[] = ['bensin', 'Bensin motor', $amount(15000, 25000, 12)];
                }

                if ($seed % 4 === 0) {
                    $entries[] = ['fotokopi', $pick([
                        'Fotokopi materi kuliah',
                        'Print tugas',
                        'Fotokopi jurnal',
                    ], 14), $amount(4000, 10000, 16)];
                }

                foreach ($entries as [$category, $note, $value]) {
                    $rows[] = [
                        'spent_on' => $date->toDateString(),
                        'category' => $category,
                        'note' => $note,
                        'amount' => $value,
                        'created_at' => now(),
                        'updated_at' => now(),
                    ];
                }
            }

            foreach (array_chunk($rows, 100) as $chunk) {
                DB::table('expenses')->insert($chunk);
            }
        });
    }
}
