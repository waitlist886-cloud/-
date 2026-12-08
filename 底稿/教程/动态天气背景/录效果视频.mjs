// 逐帧截演示页：动画暂停，每一帧把动画时间拨到这一刻再截，帧与帧间隔一样、不掉帧。
// node rec_weather.mjs <出帧目录> [w=1280] [h=720] [fps=24]
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const pw = require('playwright');
const [out, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => a.split('=')));
const W = +(opt.w || 1280), H = +(opt.h || 720), FPS = +(opt.fps || 24);
fs.mkdirSync(out, { recursive: true });
const browser = await pw.chromium.launch({ channel: 'chrome', args: ['--hide-scrollbars'] });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
// 一段一段：哪种天气、从动画的第几秒起、拍几秒
const SCENES = [
  { w: '雷雨·夜', from: 2.0, secs: 9 },
  { w: '大雪·夜', from: 0, secs: 3.5 },
];
let n = 0;
for (const s of SCENES) {
  await page.goto('http://localhost:8781/%E6%BC%94%E7%A4%BA.html?w=' + encodeURIComponent(s.w));
  await page.waitForFunction(() => document.getAnimations().length >= 1, null, { timeout: 15000 });
  await page.waitForTimeout(400);
  await page.evaluate(() => { document.getElementById('panel').style.display = 'none'; document.getAnimations().forEach((a) => a.pause()); });
  const frames = Math.round(s.secs * FPS);
  for (let i = 0; i < frames; i++) {
    const t = (s.from + i / FPS) * 1000;
    await page.evaluate((t) => document.getAnimations().forEach((a) => { a.currentTime = t; }), t);
    await page.screenshot({ path: path.join(out, String(n++).padStart(4, '0') + '.png') });
  }
  console.log(s.w, frames, '帧');
}
await browser.close();
console.log('合计', n, '帧');
