// 记录行写歪了会怎样：拿一份回复，把其中几行换成各种写法，套卡里的显示正则，看那一页上认出了几样、有没有原样的字漏出来。
// 12-07 群里：“buff 怎么消失了”“我的 buff 栏是不显示的”“我的背包物品为啥一直崩掉”，拿不到玩家那一条回复的原文，照这个把写法一种一种试。
// 用法：node tools/dryrun/line_probe.mjs <卡.json> <底子回复.txt> <写法.json> [show=1 把那一页看得见的字印出来]
//   写法.json：[{"名": "…", "去": "^§状态｜[^\\n]*", "换": "§状态｜…", "页": "p-panel"}]
//     去：一条正则（带 m 旗），底子里对得上的行全拿掉；换：插在头一处拿掉的地方（可以好几行）；页：看哪一页（p-panel、p-bag、p-npc……）
//   出：每种写法一行。增益 n（名字）、物品格 n、朴素行 n、漏出来的原样字（§、竖线，或者“换”里头四个字以上的片段落在了认出来的东西外头）。
import fs from 'node:fs';
import { loadCard, applyRules, readText } from './lib.mjs';

const [cardF, baseF, varF, ...rest] = process.argv.slice(2);
if (!cardF || !baseF || !varF) { console.log('用法：node tools/dryrun/line_probe.mjs <卡.json> <底子回复.txt> <写法.json> [show=1]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const rules = loadCard(cardF).assistantRegexReplace || [];
const base = readText(baseF).replace(/\r\n/g, '\n');

const page = (h, cls) => { const i = h.indexOf('sz-pane ' + cls); if (i < 0) return null; const j = h.indexOf('</section>', i); return h.slice(i, j < 0 ? h.length : j); };
const text = (h) => h.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/[ⓐ-ⓩⒶ-Ⓩ]/g, '').replace(/\s+/g, ' ').trim();
// 把认出来的东西整块抹掉，剩下的字里要是还有“换”里的片段，就是漏出来的
function known(h) {
  return h.replace(/<div class="(?:sz-f )?sz-buffs[\s\S]*?<\/span><\/span><\/div>/g, ' ')
    .replace(/<span class="sz-it sz-cell"[\s\S]*?<label class="sz-tip-x"><input type="radio" name="sz-it"><\/label><\/span><\/span><\/span>/g, ' ')
    .replace(/<div class="sz-meal"[\s\S]*?<\/div>/g, ' ');
}
let bad = 0;
for (const v of JSON.parse(fs.readFileSync(varF, 'utf8'))) {
  const re = new RegExp(v['去'], 'm');
  const reg = new RegExp(v['去'], 'gm');
  const m = re.exec(base);
  if (!m) { console.log('底子里没有对得上的行：', v['名']); continue; }
  let done = false;
  const src = base.replace(reg, () => { if (done) return 'ⓧ删'; done = true; return v['换']; }).replace(/ⓧ删\n?/g, '');
  const html = applyRules(src, rules);
  const pg = page(html, v['页'] || 'p-panel');
  if (pg === null) { bad++; console.log('坏  ' + v['名'] + '｜这一页没开出来'); continue; }
  const buffs = [...pg.matchAll(/<span class="sz-buff" tabindex="0" data-n="([^"]*)"><b>[^<]*<\/b><em>([^<]*)<\/em>/g)].filter((x) => x[1]);
  const cells = (pg.match(/class="sz-it sz-cell"/g) || []).length;
  const rows = (pg.match(/<div class="sz-f sz-row"><span>/g) || []).length;
  const left = text(known(pg));
  const bits = v['换'].split(/[｜·\n、，]/).map((s) => s.trim()).filter((s) => s.length >= 4 && !s.startsWith('§'));
  const leaked = bits.filter((b) => left.includes(b));
  const raw = (left.match(/§|｜/g) || []).length;
  const want = v['要'] || {};
  const ok = !leaked.length && !raw && (want['增益'] === undefined || buffs.length === want['增益']) && (want['格'] === undefined || cells === want['格']) && (want['行'] === undefined || rows === want['行']);
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + v['名'] + '｜增益 ' + buffs.length + (buffs.length ? '（' + buffs.map((x) => x[1] + (x[2] ? '/' + x[2] : '')).join('、').slice(0, 60) + '）' : '')
    + '｜物品格 ' + cells + '｜朴素行 ' + rows + (raw ? '｜页上有 § 或竖线 ' + raw + ' 处' : '') + (leaked.length ? '｜漏出来的字：' + leaked.join(' ⏎ ').slice(0, 120) : ''));
  if (opt.show) console.log('      ' + left.slice(0, 400));
}
console.log('有问题的', bad, '种');
