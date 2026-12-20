import puppeteer from 'puppeteer';
import fs from 'fs';
import path from 'path';

const file = path.resolve('desa/scene.html');
const dur = process.env.DUR || '60';
const out = path.resolve('frames');
fs.mkdirSync(out, { recursive: true });

const browser = await puppeteer.launch({
  protocolTimeout: 1800000,
  args: [
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist',
  ],
});
const page = await browser.newPage();
page.on('console', (m) => console.log('[page]', m.text()));
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
page.on('requestfailed', (r) => console.log('[requestfailed]', r.url()));

const t0 = Date.now();
await page.goto('file://' + file + '?dur=' + dur, { waitUntil: 'load', timeout: 0 });
await page.waitForFunction('window.__ready === true', { timeout: 600000, polling: 1000 });
console.log(`Adegan siap dalam ${((Date.now() - t0) / 1000).toFixed(0)} dtk`);

const { fps, total } = await page.evaluate(() => ({
  fps: window.FPS,
  total: Math.round(window.FPS * window.DURATION),
}));
console.log(`Render ${total} frame pada ${fps} fps (${dur} detik)`);

const t1 = Date.now();
for (let i = 0; i < total; i++) {
  const url = await page.evaluate((t) => {
    window.renderFrame(t);
    return document.getElementById('c').toDataURL('image/png');
  }, i / fps);
  fs.writeFileSync(path.join(out, String(i).padStart(5, '0') + '.png'), Buffer.from(url.split(',')[1], 'base64'));
  if (i % 24 === 0 || i === total - 1) {
    const el = (Date.now() - t1) / 1000;
    console.log(`frame ${i + 1}/${total} | ${el.toFixed(0)} dtk | ${(el / (i + 1)).toFixed(2)} dtk/frame`);
  }
}

await browser.close();
fs.writeFileSync('fps.txt', String(fps));
