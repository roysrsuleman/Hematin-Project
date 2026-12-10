<?php

namespace Tests\Feature;

use App\Models\Expense;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class DashboardTest extends TestCase
{
    use RefreshDatabase;

    public function test_dashboard_shows_summary_cards_and_demo_data(): void
    {
        $response = $this->get('/');

        $response->assertOk();
        $response->assertSee('Minggu ini');
        $response->assertSee('Bulan ini');
        $response->assertSee('Jatah aman per hari');
        $response->assertSee('Perkiraan uang habis');
        $response->assertDontSee('@rupiah', false);

        $this->assertGreaterThan(0, Expense::query()->count());
        $this->assertDatabaseHas('settings', ['weekly_allowance' => 350000]);
    }

    public function test_a_daily_expense_can_be_recorded(): void
    {
        $response = $this->post('/expenses', [
            'amount' => 15000,
            'category' => 'makan',
            'spent_on' => now()->toDateString(),
            'note' => 'Nasi goreng warung',
        ]);

        $response->assertRedirect();
        $this->assertDatabaseHas('expenses', [
            'amount' => 15000,
            'category' => 'makan',
            'note' => 'Nasi goreng warung',
        ]);
    }

    public function test_expense_input_is_validated(): void
    {
        $response = $this->post('/expenses', [
            'amount' => 100,
            'category' => 'tidak-ada',
            'spent_on' => now()->addDay()->toDateString(),
        ]);

        $response->assertSessionHasErrors(['amount', 'category', 'spent_on']);
        $this->assertDatabaseCount('expenses', 0);
    }

    public function test_allowance_can_be_updated(): void
    {
        $this->put('/settings', [
            'weekly_allowance' => 400000,
            'monthly_allowance' => 1600000,
        ])->assertRedirect();

        $this->assertDatabaseHas('settings', [
            'weekly_allowance' => 400000,
            'monthly_allowance' => 1600000,
        ]);
    }

    public function test_an_expense_can_be_deleted(): void
    {
        $expense = Expense::create([
            'spent_on' => now()->toDateString(),
            'category' => 'jajan',
            'note' => 'Es kopi',
            'amount' => 12000,
        ]);

        $this->delete('/expenses/'.$expense->id)->assertRedirect();
        $this->assertDatabaseMissing('expenses', ['id' => $expense->id]);
    }

    public function test_delete_returns_json_payload_for_ajax(): void
    {
        $expense = Expense::create([
            'spent_on' => now()->toDateString(),
            'category' => 'jajan',
            'note' => 'Es kopi',
            'amount' => 12000,
        ]);

        $response = $this->deleteJson('/expenses/'.$expense->id);

        $response->assertOk();
        $response->assertJsonPath('message', 'Pengeluaran berhasil dihapus.');
        $response->assertJsonStructure(['message', 'summary', 'history']);
        $this->assertStringContainsString('Minggu ini', $response->json('summary'));
        $this->assertStringContainsString('Bulan ini', $response->json('summary'));
        $this->assertStringContainsString('Riwayat pengeluaran', $response->json('history'));
        $this->assertStringContainsString('0 transaksi', $response->json('history'));
        $this->assertStringContainsString('Belum ada pengeluaran', $response->json('history'));
        $this->assertDatabaseCount('expenses', 0);
    }
}
