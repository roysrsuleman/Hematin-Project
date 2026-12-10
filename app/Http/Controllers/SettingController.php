<?php

namespace App\Http\Controllers;

use App\Models\Setting;
use App\Services\SpendingAnalyzer;
use App\Support\Rupiah;
use Illuminate\Http\Request;

class SettingController extends Controller
{
    public function update(Request $request, SpendingAnalyzer $analyzer)
    {
        $validated = $request->validate([
            'weekly_allowance' => ['required', 'integer', 'min:10000', 'max:100000000'],
            'monthly_allowance' => ['required', 'integer', 'min:10000', 'max:100000000'],
        ], [
            'weekly_allowance.required' => 'Jatah mingguan wajib diisi.',
            'weekly_allowance.min' => 'Jatah mingguan minimal Rp10.000.',
            'monthly_allowance.required' => 'Jatah bulanan wajib diisi.',
            'monthly_allowance.min' => 'Jatah bulanan minimal Rp10.000.',
        ]);

        $setting = Setting::current();
        $setting->update($validated);

        $message = 'Jatah uang saku berhasil diperbarui.';

        if ($request->wantsJson()) {
            return response()->json([
                'message' => $message,
                'summary' => view('partials.summary-grid', [
                    'summaries' => $analyzer->summaries(null, $setting),
                ])->render(),
                'allowances' => [
                    'weekly' => Rupiah::format($setting->weekly_allowance),
                    'monthly' => Rupiah::format($setting->monthly_allowance),
                ],
            ]);
        }

        return back()->with('status', $message);
    }
}
