// Pratinjau PDF lewat penampil PDF bawaan Chrome untuk memeriksa tata letak hasil cetak.
// Jalankan: node .tools/pratinjau-pdf.mjs laporan/Laporan-UTS-HEMATIN.pdf
import { chromium } from 'playwright';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { mkdirSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const pdf = process.argv[2];
const outDir = join(dirname(fileURLToPath(import.meta.url)), 'pratinjau');
rmSync(outDir, { recursive: true, force: true });
mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1180, height: 1180 } });
await page.goto(pathToFileURL(resolve(pdf)).href);
await page.waitForTimeout(2500);

// Fokuskan area halaman, lalu pindah halaman dengan PageDown.
await page.mouse.click(700, 500);
for (let i = 0; i < 8; i += 1) {
  await page.screenshot({ path: join(outDir, `layar-${i + 1}.png`) });
  await page.keyboard.press('PageDown');
  await page.waitForTimeout(600);
}
await page.screenshot({ path: join(outDir, 'layar-9.png') });

await browser.close();
console.log('pratinjau selesai');
