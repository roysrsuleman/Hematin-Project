// Render laporan/cfg-status.svg menjadi PNG untuk disisipkan ke DOCX.
import { chromium } from 'playwright';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage({ viewport: { width: 1120, height: 1045 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(resolve('laporan/cfg-status.svg')).href, { waitUntil: 'load' });
await page.waitForTimeout(300);
await page.screenshot({ path: resolve('laporan/cfg-status.png') });
await browser.close();
console.log('PNG dibuat: laporan/cfg-status.png');
