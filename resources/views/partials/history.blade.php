<section class="card history" id="riwayat" data-history>
    <div class="card__head card__head--history">
        <div>
            <p class="eyebrow">Transaksi</p>
            <h2 class="card__title">Riwayat pengeluaran</h2>
            <p class="card__lede">
                @if ($expenseCount > $expenses->count())
                    Menampilkan {{ $expenses->count() }} transaksi terbaru dari {{ $expenseCount }} transaksi.
                @else
                    Semua pengeluaran yang sudah kamu catat.
                @endif
            </p>
        </div>
        <span class="pill">{{ $expenseCount }} transaksi</span>
    </div>

    @forelse ($expenses->groupBy(fn ($expense) => $expense->spent_on->toDateString()) as $date => $items)
        @php $day = $items->first()->spent_on; @endphp
        <div class="history-day">
            <div class="history-day__head">
                <span class="history-day__date" aria-hidden="true">
                    <strong>{{ $day->format('j') }}</strong>
                    <small>{{ $day->translatedFormat('M') }}</small>
                </span>

                <div class="history-day__meta">
                    <p class="history-day__weekday">
                        {{ $day->translatedFormat('l') }}
                        @if ($day->isToday())
                            <span class="history-day__tag">Hari ini</span>
                        @elseif ($day->isYesterday())
                            <span class="history-day__tag">Kemarin</span>
                        @endif
                    </p>
                    <p class="history-day__count">{{ $items->count() }} catatan</p>
                </div>

                <div class="history-day__total">
                    <span>Total</span>
                    <strong>@rupiah($items->sum('amount'))</strong>
                </div>
            </div>

            <ul class="expense-list">
                @foreach ($items as $expense)
                    <li class="expense" data-expense-row data-category="{{ $expense->category }}">
                        <span class="expense__icon" aria-hidden="true">
                            @include('partials.icon', ['name' => $expense->category])
                        </span>
                        <div class="expense__info">
                            <p class="expense__title">{{ $expense->note ?: $expense->categoryLabel() }}</p>
                            <p class="expense__meta">{{ $expense->categoryLabel() }}</p>
                        </div>
                        <span class="expense__amount">−@rupiah($expense->amount)</span>
                        <form method="POST" action="{{ route('expenses.destroy', $expense) }}"
                              data-delete-form
                              data-label="{{ $expense->note ?: $expense->categoryLabel() }}"
                              data-amount="{{ $expense->amount }}">
                            @csrf
                            @method('DELETE')
                            <button type="submit" class="icon-btn" aria-label="Hapus {{ $expense->note ?: $expense->categoryLabel() }}" title="Hapus pengeluaran">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                                    <path d="M4 7h16M9.5 7V5.5A1.5 1.5 0 0 1 11 4h2a1.5 1.5 0 0 1 1.5 1.5V7M6.5 7l.8 11.3A1.7 1.7 0 0 0 9 20h6a1.7 1.7 0 0 0 1.7-1.7L17.5 7"></path>
                                    <path d="M10.2 11v5.2M13.8 11v5.2"></path>
                                </svg>
                            </button>
                        </form>
                    </li>
                @endforeach
            </ul>
        </div>
    @empty
        <div class="empty">
            <span class="empty__icon" aria-hidden="true">
                @include('partials.icon', ['name' => 'struk'])
            </span>
            <h3>Belum ada pengeluaran</h3>
            <p>Catat pengeluaran pertamamu lewat formulir di atas. Ringkasan akan langsung diperbarui.</p>
        </div>
    @endforelse
</section>
