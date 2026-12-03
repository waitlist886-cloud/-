// 等待动画（“命运的丝线正在编织”那一块）认不认错：造几种气泡，看哪几种被当成等待（里头的东西被藏掉）。
// 12-04 玩家截图：写完了的回复只剩等待动画，正文被盖住。用法：CDP_PORT=9371 node tools/dryrun/wait_probe.mjs [样式文件，默认 底稿/状态栏/大框/platform_chrome.css]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { open, sleep } from '../../底稿/门面/第二轮/建档/tools/cdp.mjs';
const cssPath = process.argv[2] || '底稿/状态栏/大框/platform_chrome.css';
const css = fs.readFileSync(cssPath, 'utf8');
const dots = '<div class="flex gap-1"><span class="aspect-square bg-primary rounded-full w-2"></span><span class="aspect-square bg-primary rounded-full w-2"></span><span class="aspect-square bg-primary rounded-full w-2"></span></div>';
const R = (inner) => `<div class="text-sm rili-markdown-renderer break-words">${inner}</div>`;
const cases = [
  ['等着出字（渲染器空着，旁边三颗小点）', true, R('') + `<div class="x">${dots}</div>`],
  ['等着出字（没有渲染器，只有三颗小点）', true, `<div class="x">${dots}</div>`],
  ['回复写完了，旁边一块“展开全部”的圆角钮', false, R('<details class="sz-hud"><summary>头</summary></details>') + '<div class="x"><button class="rounded-full px-3">展开全部</button></div>'],
  ['回复写完了，旁边一块圆角的标签（不是钮）', false, R('<p>正文</p>') + '<div class="x"><span class="rounded-full px-2">已思考 12 秒</span></div>'],
  ['回复写完了，旁边还挂着三颗小点', false, R('<p>正文</p>') + `<div class="x">${dots}</div>`],
  ['渲染器空着，旁边是思考过程（带折叠框）', false, R('') + '<div class="x reasoning"><details><summary><span class="rounded-full w-2"></span>思考过程</summary><p>想了一堆</p></details></div>'],
  ['渲染器空着，旁边是思考过程（一个圆角钮加一段字）', false, R('') + '<div class="x"><button class="rounded-full">思考过程</button><p>想了一堆</p></div>'],
  ['渲染器空着，旁边是一张圆角的图', false, R('') + '<div class="x"><img class="rounded-full" src="data:,"></div>'],
  ['点了编辑（带输入框的编辑块）', false, '<div class="x"><textarea></textarea><button class="rounded-full">保存</button></div>'],
];
const html = '<!doctype html><meta charset="utf-8"><style>' + css + '</style><body>' + cases.map(([, , inner], i) =>
  `<div class="group is-assistant" id="c${i}"><div class="bubble"><div class="space-y-3">${inner}</div></div></div>`).join('') + '</body>';
const tmp = path.join(os.tmpdir(), 'wait_probe_' + process.pid + '.html');
fs.writeFileSync(tmp, html);
const P = await open(900, 900, { url: pathToFileURL(tmp).href });
await sleep(800);
const got = await P.ev(`return [...document.querySelectorAll('.is-assistant')].map((b) => { const x = b.querySelector('.x'); if (!x) return null; const kid = x.firstElementChild; return [getComputedStyle(kid).display === 'none', getComputedStyle(x, '::after').content.slice(0, 20), Math.round(x.getBoundingClientRect().height)]; })`);
let bad = 0;
cases.forEach(([name, want], i) => {
  const [hid, after, h] = got[i];
  const ok = hid === want;
  if (!ok) bad++;
  console.log(`${ok ? '对' : '错'}｜${name}｜${hid ? '当成等待，里头的东西藏了' : '没当成等待'}（该${want ? '当' : '不当'}）｜高 ${h}`);
});
console.log('认错的', bad);
await P.close();
fs.unlinkSync(tmp);
process.exit(0);
