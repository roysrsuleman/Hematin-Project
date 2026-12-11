// Tangkap tampilan HEMATIN untuk audit UI.
// Pakai: node .tools/tangkap-ui.mjs <nama-berkas-dasar> [url]
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const base = process.argv[2] || 'sebelum';
const url = process.argv[3] || 'http://127.0.0.1:8123/';
const dir = '.tools/pratinjau-ui';
mkdirSync(dir, { recursive: true });

const browser = await chromium.launch({ channel: 'chrome' });
const shots = [
  { name: 'desktop', viewport: { width: 1440, height: 1000 }, fullPage: true },
  { name: 'mobile', viewport: { width: 390, height: 844 }, fullPage: true },
];

for (const shot of shots) {
  const page = await browser.newPage({ viewport: shot.viewport, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  const file = `${dir}/${base}-${shot.name}.png`;
  await page.screenshot({ path: file, fullPage: shot.fullPage });
  console.log(file);
  await page.close();
}

await browser.close();
