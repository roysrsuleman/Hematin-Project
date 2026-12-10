<?php

namespace App\Http\Controllers;

use App\Models\Expense;
use App\Models\Setting;
use App\Services\DemoData;
use App\Services\SpendingAnalyzer;
use App\Support\Category;
use Carbon\CarbonImmutable;

class DashboardController extends Controller
{
    public function __invoke(SpendingAnalyzer $analyzer, DemoData $demoData)
    {
        $demoData->seedIfEmpty();

        $today = CarbonImmutable::today();
        $setting = Setting::current();

        return view('dashboard', [
            'summaries' => $analyzer->summaries($today, $setting),
            'setting' => $setting,
            'categories' => Category::all(),
            'expenses' => Expense::query()
                ->orderByDesc('spent_on')
                ->orderByDesc('id')
                ->limit(40)
                ->get(),
            'expenseCount' => Expense::query()->count(),
            'today' => $today,
        ]);
    }
}
