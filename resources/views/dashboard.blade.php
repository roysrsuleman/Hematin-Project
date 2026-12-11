@extends('layouts.app')

@section('content')
    <section class="hero">
        <div class="hero__copy">
            <p class="eyebrow">Catatan pengeluaran anak kos</p>
            <h1>Uang kos, <span class="hero__accent">aman sampai kapan?</span></h1>
            <p class="hero__sub">
                Catat pengeluaran harian, lihat sisa jatah, dan ketahui perkiraan kapan
                uang sakumu habis — per minggu dan per bulan.
            </p>
            <ul class="hero__points">
                <li>Catat dalam hitungan detik</li>
                <li>Perkiraan otomatis</li>
                <li>Tanpa login</li>
            </ul>
        </div>

        <aside class="hero__panel" aria-label="Jatah uang saku aktif">
            <p class="hero__panel-title">Jatah aktif</p>
            <div class="hero__stat">
                <span>Mingguan</span>
                <strong data-allowance="weekly">@rupiah($setting->weekly_allowance)</strong>
            </div>
            <div class="hero__stat">
                <span>Bulanan</span>
                <strong data-allowance="monthly">@rupiah($setting->monthly_allowance)</strong>
            </div>
            <a href="#atur-jatah" class="hero__link">
                Ubah jatah
                @include('partials.icon', ['name' => 'panah'])
            </a>
        </aside>
    </section>

    @if ($errors->any())
        <div class="alert alert--error" role="alert">
            <span class="alert__icon" aria-hidden="true">!</span>
            <div>
                <strong>Periksa lagi isianmu.</strong>
                <ul class="alert__list">
                    @foreach ($errors->all() as $error)
                        <li>{{ $error }}</li>
                    @endforeach
                </ul>
            </div>
        </div>
    @endif

    <div class="summary-grid" data-summary-grid>
        @include('partials.summary-grid')
    </div>

    <p class="section-note">
        <span class="section-note__icon" aria-hidden="true">
            @include('partials.icon', ['name' => 'info'])
        </span>
        Perkiraan dihitung dari rata-rata pengeluaran harian sejak awal periode. Minggu berjalan Senin–Minggu,
        bulan mengikuti kalender, dan sisa hari sudah termasuk hari ini.
    </p>

    <div class="tools-grid">
        <section class="card card--form" id="catat">
            <div class="card__head">
                <div>
                    <p class="eyebrow">Input cepat</p>
                    <h2 class="card__title">Catat pengeluaran</h2>
                </div>
                <span class="pill">± 10 detik</span>
            </div>

            <form method="POST" action="{{ route('expenses.store') }}" novalidate
                  data-ajax-form="expense" data-expense-form>
                @csrf

                <div class="field">
                    <label for="amount">Nominal</label>
                    <div class="input-rupiah">
                        <span class="input-rupiah__prefix">Rp</span>
                        <input
                            id="amount"
                            name="amount"
                            type="number"
                            inputmode="numeric"
                            min="500"
                            step="500"
                            placeholder="15000"
                            value="{{ old('amount') }}"
                            required
                            autocomplete="off"
                        >
                    </div>
                    @error('amount')
                        <p class="field__error">{{ $message }}</p>
                    @enderror
                </div>

                <fieldset class="field field--fieldset">
                    <legend>Kategori</legend>
                    <div class="category-picker">
                        @foreach ($categories as $key => $category)
                            <label class="category">
                                <input type="radio" name="category" value="{{ $key }}"
                                       @checked(old('category', 'makan') === $key)>
                                <span class="category__body">
                                    <span class="category__icon" aria-hidden="true">
                                        @include('partials.icon', ['name' => $key])
                                    </span>
                                    {{ $category['label'] }}
                                </span>
                            </label>
                        @endforeach
                    </div>
                    @error('category')
                        <p class="field__error">{{ $message }}</p>
                    @enderror
                </fieldset>

                <div class="form-grid">
                    <div class="field">
                        <label for="spent_on">Tanggal</label>
                        <input id="spent_on" name="spent_on" type="date"
                               value="{{ old('spent_on', $today->toDateString()) }}"
                               max="{{ $today->toDateString() }}" required>
                        @error('spent_on')
                            <p class="field__error">{{ $message }}</p>
                        @enderror
                    </div>

                    <div class="field">
                        <label for="note">Catatan <span class="label__optional">opsional</span></label>
                        <input id="note" name="note" type="text" maxlength="100"
                               placeholder="Nasi goreng, bensin, fotokopi…"
                               value="{{ old('note') }}" autocomplete="off">
                        @error('note')
                            <p class="field__error">{{ $message }}</p>
                        @enderror
                    </div>
                </div>

                <button type="submit" class="btn btn--primary btn--block" data-submit-button data-loading-text="Menyimpan…">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">
                        <path d="M12 5v14M5 12h14"></path>
                    </svg>
                    <span data-submit-label>Simpan pengeluaran</span>
                </button>
            </form>
        </section>

        <section class="card card--settings" id="atur-jatah">
            <div class="card__head">
                <div>
                    <p class="eyebrow">Pengaturan</p>
                    <h2 class="card__title">Atur jatah</h2>
                </div>
            </div>

            <p class="card__lede">Sesuaikan dengan uang saku yang benar-benar kamu terima.</p>

            <form method="POST" action="{{ route('settings.update') }}" novalidate
                  data-ajax-form="settings" data-settings-form>
                @csrf
                @method('PUT')

                <div class="field">
                    <label for="weekly_allowance">Jatah per minggu</label>
                    <div class="input-rupiah input-rupiah--sm">
                        <span class="input-rupiah__prefix">Rp</span>
                        <input id="weekly_allowance" name="weekly_allowance" type="number"
                               inputmode="numeric" min="10000" step="5000"
                               value="{{ old('weekly_allowance', $setting->weekly_allowance) }}" required>
                    </div>
                    @error('weekly_allowance')
                        <p class="field__error">{{ $message }}</p>
                    @enderror
                </div>

                <div class="field">
                    <label for="monthly_allowance">Jatah per bulan</label>
                    <div class="input-rupiah input-rupiah--sm">
                        <span class="input-rupiah__prefix">Rp</span>
                        <input id="monthly_allowance" name="monthly_allowance" type="number"
                               inputmode="numeric" min="10000" step="5000"
                               value="{{ old('monthly_allowance', $setting->monthly_allowance) }}" required>
                    </div>
                    @error('monthly_allowance')
                        <p class="field__error">{{ $message }}</p>
                    @enderror
                </div>

                <button type="submit" class="btn btn--secondary btn--block" data-submit-button data-loading-text="Menyimpan…">
                    <span data-submit-label>Simpan jatah</span>
                </button>
            </form>

            <div class="tip">
                <span class="tip__icon" aria-hidden="true">
                    @include('partials.icon', ['name' => 'lampu'])
                </span>
                <p>Minggu dihitung Senin–Minggu. Bulan mengikuti kalender, jadi jatah otomatis diperbarui setiap periode baru.</p>
            </div>
        </section>
    </div>

    @include('partials.history')
@endsection
