<?php

namespace App\Models;

use App\Support\Category;
use Illuminate\Database\Eloquent\Model;

class Expense extends Model
{
    protected $fillable = [
        'spent_on',
        'category',
        'note',
        'amount',
    ];

    protected function casts(): array
    {
        return [
            'spent_on' => 'date',
            'amount' => 'integer',
        ];
    }

    public function categoryLabel(): string
    {
        return Category::label($this->category);
    }

    public function categoryIcon(): string
    {
        return Category::icon($this->category);
    }
}
