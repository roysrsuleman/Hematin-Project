(() => {
    'use strict';

    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content ?? '';
    const dialog = document.getElementById('delete-dialog');
    const dialogText = dialog?.querySelector('[data-dialog-text]');
    const toastStack = document.querySelector('[data-toast-stack]');
    const numberFormat = new Intl.NumberFormat('id-ID');

    const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

    /* ---------- Pesan flash: hilang otomatis ---------- */

    const dismissFlash = (element) => {
        element.classList.add('is-hiding');
        setTimeout(() => element.remove(), 400);
    };

    document.querySelectorAll('[data-flash]').forEach((flash) => {
        setTimeout(() => dismissFlash(flash), 5000);
    });

    document.addEventListener('click', (event) => {
        const closer = event.target.closest('[data-dismiss-flash]');
        if (closer) {
            dismissFlash(closer.closest('[data-flash]'));
        }
    });

    /* ---------- Toast ---------- */

    const showToast = (message, type = 'success') => {
        if (!toastStack) return;

        const toast = document.createElement('div');
        toast.className = `toast toast--${type}`;
        toast.setAttribute('role', type === 'error' ? 'alert' : 'status');

        const icon = document.createElement('span');
        icon.className = 'toast__icon';
        icon.setAttribute('aria-hidden', 'true');
        icon.textContent = type === 'error' ? '!' : '✓';

        const text = document.createElement('p');
        text.className = 'toast__text';
        text.textContent = message;

        const close = document.createElement('button');
        close.type = 'button';
        close.className = 'toast__close';
        close.setAttribute('aria-label', 'Tutup notifikasi');
        close.textContent = '×';

        toast.append(icon, text, close);
        toastStack.append(toast);

        let timer = setTimeout(remove, 4000);

        function remove() {
            clearTimeout(timer);
            toast.classList.add('is-leaving');
            setTimeout(() => toast.remove(), 220);
        }

        close.addEventListener('click', remove);
        toast.addEventListener('mouseenter', () => clearTimeout(timer));
        toast.addEventListener('mouseleave', () => {
            timer = setTimeout(remove, 1800);
        });
    };

    /* ---------- Ganti bagian halaman ---------- */

    const refreshSummary = (html) => {
        const grid = document.querySelector('[data-summary-grid]');
        if (!grid) return;

        grid.innerHTML = html;
        grid.classList.remove('is-updated');
        void grid.offsetWidth;
        grid.classList.add('is-updated');
    };

    const refreshHistory = (html) => {
        const current = document.querySelector('[data-history]');
        if (!current) return;

        const template = document.createElement('template');
        template.innerHTML = html.trim();
        const next = template.content.firstElementChild;
        if (!next) return;

        current.replaceWith(next);
        next.classList.add('is-updated');
    };

    /* ---------- Status tombol & error isian ---------- */

    const setLoading = (form, loading) => {
        const button = form.querySelector('[data-submit-button]');
        if (!button) return;

        const label = button.querySelector('[data-submit-label]');

        if (loading) {
            if (label) {
                button.dataset.originalLabel = label.textContent;
                label.textContent = button.dataset.loadingText || 'Menyimpan…';
            }
            button.disabled = true;
        } else {
            if (label && button.dataset.originalLabel) {
                label.textContent = button.dataset.originalLabel;
            }
            button.disabled = false;
        }
    };

    const clearFieldErrors = (form) => {
        form.querySelectorAll('[data-js-error]').forEach((element) => element.remove());
        form.querySelectorAll('[aria-invalid="true"]').forEach((element) => {
            element.removeAttribute('aria-invalid');
        });
    };

    const showFieldErrors = (form, errors) => {
        Object.entries(errors || {}).forEach(([field, messages]) => {
            const input = form.querySelector(`[name="${field}"]`);
            const container = input?.closest('.field');
            if (!input || !container) return;

            input.setAttribute('aria-invalid', 'true');

            const error = document.createElement('p');
            error.className = 'field__error';
            error.dataset.jsError = field;
            error.textContent = messages[0];
            container.append(error);
        });
    };

    const updateAllowances = (allowances) => {
        Object.entries(allowances || {}).forEach(([key, value]) => {
            const target = document.querySelector(`[data-allowance="${key}"]`);
            if (target) target.textContent = value;
        });
    };

    const resetExpenseForm = (form) => {
        form.reset();

        const amount = form.querySelector('[name="amount"]');
        const note = form.querySelector('[name="note"]');

        if (amount) {
            amount.value = '';
            amount.focus();
        }
        if (note) note.value = '';
    };

    /* ---------- Simpan tanpa reload ---------- */

    document.addEventListener('submit', async (event) => {
        const form = event.target.closest('[data-ajax-form]');
        if (!form) return;

        event.preventDefault();
        clearFieldErrors(form);
        setLoading(form, true);

        try {
            const response = await fetch(form.action, {
                method: 'POST',
                headers: {
                    'X-CSRF-TOKEN': csrfToken,
                    'Accept': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest',
                },
                credentials: 'same-origin',
                body: new FormData(form),
            });

            const data = await response.json().catch(() => null);

            if (response.status === 422) {
                showFieldErrors(form, data?.errors);
                showToast('Periksa lagi isianmu.', 'error');
                form.querySelector('[aria-invalid="true"]')?.focus();
                return;
            }

            if (!response.ok || !data) {
                throw new Error(`Permintaan gagal (${response.status})`);
            }

            refreshSummary(data.summary);

            if (data.history) refreshHistory(data.history);
            if (data.allowances) updateAllowances(data.allowances);
            if (form.dataset.ajaxForm === 'expense') resetExpenseForm(form);

            showToast(data.message);
        } catch (error) {
            showToast('Gagal menyimpan. Coba lagi.', 'error');
        } finally {
            setLoading(form, false);
        }
    });

    /* ---------- Hapus tanpa reload ---------- */

    const deleteExpense = async (form) => {
        const row = form.closest('[data-expense-row]');
        const button = form.querySelector('button[type="submit"]');

        row?.classList.add('is-removing');
        if (button) button.disabled = true;

        try {
            const response = await fetch(form.action, {
                method: 'DELETE',
                headers: {
                    'X-CSRF-TOKEN': csrfToken,
                    'Accept': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest',
                },
                credentials: 'same-origin',
            });

            if (!response.ok) {
                throw new Error(`Permintaan gagal (${response.status})`);
            }

            const data = await response.json();

            await wait(180);
            refreshSummary(data.summary);
            refreshHistory(data.history);
            showToast(data.message);
        } catch (error) {
            row?.classList.remove('is-removing');
            if (button) button.disabled = false;
            showToast('Gagal menghapus pengeluaran. Coba lagi.', 'error');
        }
    };

    let pendingForm = null;

    document.addEventListener('submit', (event) => {
        const form = event.target.closest('[data-delete-form]');
        if (!form) return;

        if (!dialog || typeof dialog.showModal !== 'function') {
            if (!window.confirm('Hapus pengeluaran ini?')) {
                event.preventDefault();
            }
            return;
        }

        event.preventDefault();
        pendingForm = form;

        if (dialogText) {
            const label = form.dataset.label || 'Transaksi ini';
            const amount = Number(form.dataset.amount || 0);
            dialogText.textContent = `“${label}” sebesar Rp${numberFormat.format(amount)} akan dihapus dari catatanmu.`;
        }

        dialog.returnValue = '';
        dialog.showModal();
    });

    dialog?.addEventListener('close', () => {
        const form = pendingForm;
        pendingForm = null;

        if (dialog.returnValue === 'confirm' && form) {
            deleteExpense(form);
        }
    });

    dialog?.addEventListener('click', (event) => {
        if (event.target === dialog) {
            dialog.close('cancel');
        }
    });
})();
