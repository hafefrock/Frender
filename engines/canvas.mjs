import puppeteer from 'puppeteer';
import fs from 'fs';
import path from 'path';

const file = path.resolve(process.argv[2]);
const out = path.resolve('frames');
fs.mkdirSync(out, {recursive: true});

const browser = await puppeteer.launch({
  args: ['--no-sandbox', '--disable-setuid-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage();
await page.goto('file://' + file, {waitUntil: 'networkidle0'});
await page.evaluate(() => (document.fonts ? document.fonts.ready : null));

const {fps, dur} = await page.evaluate(() => ({fps: window.FPS || 30, dur: window.DURATION || 5}));
const total = Math.round(fps * dur);
console.log(`Render ${total} frame pada ${fps} fps`);

for (let i = 0; i < total; i++) {
  const url = await page.evaluate((t) => {
    window.renderFrame(t);
    return document.getElementById('c').toDataURL('image/png');
  }, i / fps);
  fs.writeFileSync(path.join(out, String(i).padStart(5, '0') + '.png'), Buffer.from(url.split(',')[1], 'base64'));
}

await browser.close();
fs.writeFileSync('fps.txt', String(fps));
