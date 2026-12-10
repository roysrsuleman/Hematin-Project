<?php

namespace App\Http\Controllers;

use App\Models\Expense;
use App\Support\Category;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;

class ExpenseController extends Controller
{
    public function store(Request $request)
    {
        $validated = $request->validate([
            'amount' => ['required', 'integer', 'min:500', 'max:100000000'],
            'category' => ['required', Rule::in(Category::keys())],
            'spent_on' => ['required', 'date', 'before_or_equal:today'],
            'note' => ['nullable', 'string', 'max:100'],
        ], [
            'amount.required' => 'Nominal pengeluaran wajib diisi.',
            'amount.integer' => 'Nominal harus berupa angka tanpa titik atau koma.',
            'amount.min' => 'Nominal minimal Rp500.',
            'category.required' => 'Pilih salah satu kategori.',
            'spent_on.before_or_equal' => 'Tanggal tidak boleh melewati hari ini.',
        ]);

        $validated['note'] = $validated['note'] ?? null;

        Expense::create($validated);

        return redirect()
            ->to(route('dashboard').'#riwayat')
            ->with('status', 'Pengeluaran berhasil dicatat.');
    }

    public function destroy(Expense $expense)
    {
        $expense->delete();

        return back()->with('status', 'Pengeluaran berhasil dihapus.');
    }
}
