<?php

namespace App\Support;

class Rupiah
{
    public static function format(int|float $amount): string
    {
        return 'Rp'.number_format((float) $amount, 0, ',', '.');
    }
}
