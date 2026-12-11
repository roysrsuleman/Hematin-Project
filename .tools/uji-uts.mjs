// Uji BVA aturan "catatan maksimal 100 karakter" lewat antarmuka HEMATIN.
// Jalankan: node .tools/uji-uts.mjs  (server: php artisan serve --port=8000)
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const BASE = process.env.BASE_URL || 'http://127.0.0.1:8000';
const OUT = 'bukti';
mkdirSync(OUT, { recursive: true });

const BASE_TEXT = 'Nasi goreng '.repeat(8); // 96 karakter
const cases = [
  { id: 'uts-01', label: 'Kasus 1 — di bawah batas', typed: BASE_TEXT + 'war', expectedSaved: 99 },
  { id: 'uts-02', label: 'Kasus 2 — tepat batas', typed: BASE_TEXT + 'waru', expectedSaved: 100 },
  { id: 'uts-03', label: 'Kasus 3 — di atas batas', typed: BASE_TEXT + 'warun', expectedSaved: 100 },
];

const results = [];

const annotate = async (page, label, extra, noteText) => {
  await page.evaluate(({ label, extra, noteText }) => {
    document.getElementById('bva-badge')?.remove();
    const box = document.createElement('div');
    box.id = 'bva-badge';
    box.style.cssText = [
      'position:fixed', 'top:12px', 'left:50%', 'transform:translateX(-50%)',
      'z-index:99999', 'background:#111827', 'color:#fff', 'padding:10px 16px',
      'border-radius:10px', 'font:13px/1.5 ui-monospace,Consolas,monospace',
      'box-shadow:0 8px 24px rgba(0,0,0,.28)', 'width:min(94vw,1100px)',
      'text-align:left', 'white-space:pre-wrap', 'word-break:break-word',
    ].join(';');
    const head = document.createElement('div');
    head.style.cssText = 'font-weight:700;margin-bottom:4px';
    head.textContent = `${label} — ${extra}`;
    box.append(head);
    if (noteText !== undefined && noteText !== null) {
      const body = document.createElement('div');
      body.style.cssText = 'opacity:.85';
      body.textContent = `catatan tersimpan: "${noteText}"`;
      box.append(body);
    }
    document.body.append(box);
  }, { label, extra, noteText });
};

const browser = await chromium.launch({ channel: 'chrome' });

for (const c of cases) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 1000 } });
  const page = await context.newPage();
  await page.goto(BASE, { waitUntil: 'networkidle' });

  // Kontrol tetap: nominal 15000, kategori "Makan & minum", tanggal default (hari ini).
  await page.fill('#amount', '15000');
  await page.check('input[name="category"][value="makan"]');
  await page.click('#note');
  await page.keyboard.type(c.typed, { delay: 0 });

  const typedLength = c.typed.length;
  const fieldLength = await page.$eval('#note', (el) => el.value.length);
  const maxlength = await page.$eval('#note', (el) => el.getAttribute('maxlength'));

  // Bukti 1: isi field + panjang sebenarnya.
  await page.$eval('[data-expense-form]', (el) => el.scrollIntoView({ block: 'center' }));
  await annotate(
    page,
    c.label + ' (masukan)',
    `diketik ${typedLength} karakter · isi field ${fieldLength} karakter · maxlength=${maxlength}`,
    await page.$eval('#note', (el) => el.value),
  );
  await page.screenshot({ path: `${OUT}/${c.id}-masukan.png`, fullPage: false });

  // Kirim lewat antarmuka.
  await page.click('[data-expense-form] button[type="submit"]');
  await page.waitForFunction(() => document.querySelector('.toast__text'), null, { timeout: 15000 });
  const toast = (await page.textContent('.toast__text')).trim();
  const toastError = await page.$eval('.toast', (el) => el.classList.contains('toast--error'));
  const fieldError = await page.$$eval('[data-expense-form] .field__error', (nodes) =>
    nodes.map((n) => n.textContent.trim()),
  );
  await page.waitForTimeout(700);

  // Bukti 2: toast + baris riwayat terbaru yang memuat catatan.
  const savedNoteVisible = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('[data-expense-row]')];
    return rows.some((row) => row.textContent.includes('Nasi goreng'));
  });
  // Baris riwayat terbaru = <li> pertama pada grup hari pertama.
  const newestRow = await page.evaluate(() => {
    const row = document.querySelector('[data-expense-row]');
    if (!row) return null;
    return row.querySelector('.expense__title')?.textContent ?? null;
  });
  const savedNoteLength = newestRow ? newestRow.length : null;
  const historyText = await page.evaluate(() => {
    const rows = [...document.querySelectorAll('[data-expense-row]')].slice(0, 6);
    return rows.map((r) => r.textContent.replace(/\s+/g, ' ').trim().slice(0, 140));
  });

  await page.evaluate(() => document.querySelector('#riwayat')?.scrollIntoView({ block: 'start' }));
  await annotate(
    page,
    c.label + ' (hasil simpan)',
    `toast: "${toast}" · panjang catatan di baris riwayat: ${savedNoteLength}`,
    newestRow,
  );
  await page.screenshot({ path: `${OUT}/${c.id}-hasil.png`, fullPage: false });

  results.push({
    kasus: c.id,
    label: c.label,
    diketik: typedLength,
    isiField: fieldLength,
    maxlength,
    toast,
    toastError,
    fieldError,
    barisRiwayatMemuatCatatan: savedNoteVisible,
    catatanTersimpan: newestRow,
    panjangTeksRiwayat: savedNoteLength,
    contohRiwayat: historyText,
  });

  await context.close();
}

// Kasus tambahan: lapisan server, maxlength dilepas lalu 101 karakter dikirim.
{
  const context = await browser.newContext({ viewport: { width: 1280, height: 1000 } });
  const page = await context.newPage();
  await page.goto(BASE, { waitUntil: 'networkidle' });
  await page.fill('#amount', '15000');
  await page.check('input[name="category"][value="makan"]');
  await page.$eval('#note', (el) => el.removeAttribute('maxlength'));
  const serverNote = 'Nasi goreng '.repeat(8) + 'warun';
  await page.$eval('#note', (el, val) => {
    const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }, serverNote);
  const forcedLength = await page.$eval('#note', (el) => el.value.length);
  await page.click('[data-expense-form] button[type="submit"]');
  await page.waitForFunction(() => document.querySelector('.toast__text'), null, { timeout: 15000 });
  const toast = (await page.textContent('.toast__text')).trim();
  const fieldError = await page.$$eval('[data-expense-form] .field__error', (nodes) =>
    nodes.map((n) => n.textContent.trim()),
  );
  await page.waitForTimeout(600);
  await page.$eval('[data-expense-form]', (el) => el.scrollIntoView({ block: 'center' }));
  await annotate(
    page,
    'Tambahan — lapisan server',
    `maxlength dilepas · dikirim ${forcedLength} karakter · galat: ${fieldError[0] || '-'}`,
    null,
  );
  await page.screenshot({ path: `${OUT}/uts-04-server-101.png` });
  results.push({ kasus: 'uts-04', label: 'Tambahan — lapisan server', dikirim: forcedLength, toast, fieldError });
  await context.close();
}

await browser.close();
console.log(JSON.stringify(results, null, 2));
