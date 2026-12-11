// Cetak laporan HTML ke PDF A4 memakai Chrome yang sudah terpasang.
// Jalankan: node .tools/cetak-laporan.mjs laporan/laporan-uts.html laporan/Laporan-UTS-HEMATIN.pdf
import { chromium } from 'playwright';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const [input, output] = process.argv.slice(2);
if (!input || !output) {
  console.error('Pemakaian: node .tools/cetak-laporan.mjs <masukan.html> <keluaran.pdf>');
  process.exit(1);
}

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
await page.goto(pathToFileURL(resolve(input)).href, { waitUntil: 'load' });
await page.emulateMedia({ media: 'print' });
await page.waitForTimeout(400);
await page.pdf({
  path: resolve(output),
  format: 'A4',
  printBackground: true,
  margin: { top: '18mm', bottom: '16mm', left: '16mm', right: '16mm' },
});
await browser.close();
console.log(`PDF dibuat: ${resolve(output)}`);
