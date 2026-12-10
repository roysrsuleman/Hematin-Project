<?php

namespace Database\Seeders;

use App\Services\DemoData;
use Illuminate\Database\Console\Seeds\WithoutModelEvents;
use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    use WithoutModelEvents;

    /**
     * Seed the application's database with sample expenses.
     */
    public function run(DemoData $demoData): void
    {
        $demoData->seedIfEmpty();
    }
}
