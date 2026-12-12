// Menyiapkan data lokal lalu memotret kartu ringkasan untuk bukti uji jalur UAS.
// Jalankan: node .tools/tangkap-uas.mjs http://127.0.0.1:8123/
import { chromium } from 'playwright';
import { execFileSync } from 'node:child_process';

const base = process.argv[2] ?? 'http://127.0.0.1:8123/';

const cases = [
  { code: 'p2', card: 0, file: 'bukti/uas-p2-boros-sisa-minus.png' },
  { code: 'p4', card: 0, file: 'bukti/uas-p4-aman-belum-ada-pengeluaran.png' },
  { code: 'p5', card: 1, file: 'bukti/uas-p5-boros-laju-bulanan.png' },
  { code: 'p6', card: 0, file: 'bukti/uas-p6-waspada.png' },
  { code: 'p7', card: 0, file: 'bukti/uas-p7-aman.png' },
];

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1440, height: 1200 } });

for (const c of cases) {
  execFileSync('php', ['.tools/uas-siapkan-data.php', c.code], { stdio: 'inherit' });

  await page.goto(base, { waitUntil: 'networkidle' });
  const card = page.locator('.summary-card').nth(c.card);
  await card.waitFor({ state: 'visible' });
  await page.waitForTimeout(400);

  const info = await card.evaluate((el) => ({
    judul: el.querySelector('.summary-card__title')?.textContent?.trim(),
    rentang: el.querySelector('.summary-card__range')?.textContent?.trim(),
    badge: el.querySelector('.badge')?.textContent?.trim(),
    sisa: el.querySelector('.balance__value')?.textContent?.trim(),
    catatan: el.querySelector('.balance__note')?.textContent?.replace(/\s+/g, ' ').trim(),
    laju: el.querySelector('.progress__legend')?.textContent?.replace(/\s+/g, ' ').trim(),
    pesan: el.querySelector('.status-note')?.textContent?.replace(/\s+/g, ' ').trim(),
  }));

  await card.screenshot({ path: c.file });
  console.log(c.code, JSON.stringify(info));
}

await browser.close();
