<?php

/**
 * Menyiapkan data lokal untuk bukti screenshot jalur status() P2, P4, P5, P6, P7.
 * Pemakaian: php .tools/uas-siapkan-data.php <kode-kasus>
 */

$db = __DIR__.'/../database/database.sqlite';
$pdo = new PDO('sqlite:'.$db);
$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

$cases = [
    // Kartu mingguan: 7-13 Des 2026, hari ini 12 Des -> elapsed 6, laju ideal = jatah x 6/7
    'p2' => [
        'weekly' => 350000,
        'monthly' => 1200000,
        'rows' => [
            ['2026-12-10', 'makan', 'Uji P2 sisa minus', 200000],
            ['2026-12-11', 'jajan', 'Uji P2 sisa minus', 170000],
        ],
    ],
    'p4' => [
        'weekly' => 350000,
        'monthly' => 1200000,
        'rows' => [
            ['2026-11-20', 'makan', 'Uji P4 di luar periode minggu', 50000],
        ],
    ],
    // Kartu bulanan: 1-31 Des 2026, hari ini 12 Des -> elapsed 12, laju ideal = jatah x 12/31
    'p5' => [
        'weekly' => 350000,
        'monthly' => 1200000,
        'rows' => [
            ['2026-12-01', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
            ['2026-12-02', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
            ['2026-12-03', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
            ['2026-12-04', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
            ['2026-12-05', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
            ['2026-12-06', 'fotokopi', 'Uji P5 laju di atas 120%', 100650],
        ],
    ],
    'p6' => [
        'weekly' => 350000,
        'monthly' => 1200000,
        'rows' => [
            ['2026-12-07', 'makan', 'Uji P6 laju 100-120%', 110000],
            ['2026-12-09', 'makan', 'Uji P6 laju 100-120%', 110000],
            ['2026-12-11', 'jajan', 'Uji P6 laju 100-120%', 110000],
        ],
    ],
    'p7' => [
        'weekly' => 350000,
        'monthly' => 1200000,
        'rows' => [
            ['2026-12-07', 'makan', 'Uji P7 laju di bawah 100%', 80000],
            ['2026-12-09', 'makan', 'Uji P7 laju di bawah 100%', 80000],
            ['2026-12-11', 'jajan', 'Uji P7 laju di bawah 100%', 80000],
        ],
    ],
];

$case = $argv[1] ?? '';
if (! isset($cases[$case])) {
    fwrite(STDERR, "Kasus tidak dikenal: {$case}\n");
    exit(1);
}

$data = $cases[$case];

$pdo->beginTransaction();
$pdo->exec('DELETE FROM expenses');
$pdo->exec('UPDATE settings SET weekly_allowance = '.(int) $data['weekly'].', monthly_allowance = '.(int) $data['monthly']);

$insert = $pdo->prepare(
    'INSERT INTO expenses (spent_on, category, note, amount, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)'
);

foreach ($data['rows'] as [$date, $category, $note, $amount]) {
    $insert->execute([$date, $category, $note, $amount, date('Y-m-d H:i:s'), date('Y-m-d H:i:s')]);
}

$pdo->commit();

echo "Data kasus {$case} siap.\n";
