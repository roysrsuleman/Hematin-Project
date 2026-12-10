<?php

namespace App\Http\Controllers;

use App\Models\Setting;
use Illuminate\Http\Request;

class SettingController extends Controller
{
    public function update(Request $request)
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

        Setting::current()->update($validated);

        return back()->with('status', 'Jatah uang saku berhasil diperbarui.');
    }
}
