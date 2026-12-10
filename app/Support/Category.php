<?php

namespace App\Support;

class Category
{
    /**
     * @return array<string, array{label: string, icon: string}>
     */
    public static function all(): array
    {
        return [
            'makan' => ['label' => 'Makan & minum', 'icon' => '🍚'],
            'jajan' => ['label' => 'Jajan', 'icon' => '🧋'],
            'bensin' => ['label' => 'Bensin', 'icon' => '⛽'],
            'fotokopi' => ['label' => 'Fotokopi', 'icon' => '📄'],
            'lainnya' => ['label' => 'Lainnya', 'icon' => '🧾'],
        ];
    }

    /**
     * @return list<string>
     */
    public static function keys(): array
    {
        return array_keys(self::all());
    }

    public static function label(string $key): string
    {
        return self::all()[$key]['label'] ?? ucfirst($key);
    }

    public static function icon(string $key): string
    {
        return self::all()[$key]['icon'] ?? '🧾';
    }
}
