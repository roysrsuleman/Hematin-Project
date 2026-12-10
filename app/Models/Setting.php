<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Setting extends Model
{
    protected $fillable = [
        'weekly_allowance',
        'monthly_allowance',
    ];

    protected function casts(): array
    {
        return [
            'weekly_allowance' => 'integer',
            'monthly_allowance' => 'integer',
        ];
    }

    /**
     * The app is login-free, so all visitors share one allowance setting.
     */
    public static function current(): self
    {
        return static::query()->firstOrCreate([], [
            'weekly_allowance' => 350000,
            'monthly_allowance' => 1200000,
        ]);
    }
}
