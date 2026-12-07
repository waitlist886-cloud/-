// 检定行写歪了会怎样：底子回复里的 §判 行换成各种写法，数出了几块检定面板（完整的、简的）、认出的定档、骰点、结果，有没有落成一行字。
// 12-07 群里截图：一条检定的骰那一栏写了两颗骰，整行落成一行字。写法表 底稿/状态栏/大框/样本_检定行_写歪.json（二十八种，造它的脚本 底稿/状态栏/大框/样本_检定行_写歪.py <输出.json>）。
// 用法：node tools/dryrun/judge_probe.mjs <卡.json> <带 §判 行的底子回复.txt> <写法.json> [show=1]
//   写法.json：[{"名": "…", "换": "§判｜…", "要": {"面板": 1, "完整": 1, "骰": "12", "果": "成了"}}]；底子用 底稿/演出/样本_演出_战斗.txt 就行。
import fs from 'node:fs';
import { loadCard, applyRules, readText } from './lib.mjs';
const [cardF, baseF, varF, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const rules = loadCard(cardF).assistantRegexReplace || [];
const base = readText(baseF).replace(/\r\n/g, '\n');
let bad = 0;
for (const v of JSON.parse(fs.readFileSync(varF, 'utf8'))) {
  let done = false;
  const src = base.replace(/^§判｜[^\n]*/gm, () => { if (done) return 'ⓧ删'; done = true; return v['换']; }).replace(/ⓧ删\n?/g, '');
  const html = applyRules(src, rules);
  const full = (html.match(/class="sz-judge"/g) || []).length, simp = (html.match(/class="sz-judge jg-s"/g) || []).length;
  const m = /<div class="sz-judge[^>]*data-t="([^"]*)" data-d="([^"]*)"(?: data-x="([^"]*)")? data-o="([^"]*)"/.exec(html);
  const raw = /§判|data-k="判"/.test(html);
  const want = v['要'] || { 面板: 1 };
  const ok = (full + simp) === (want['面板'] ?? 1) && (want['完整'] === undefined || full === want['完整']) && !raw && (want['骰'] === undefined || (m && m[2] === want['骰'])) && (want['果'] === undefined || (m && m[4] === want['果']));
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + v['名'] + '｜完整 ' + full + ' 简 ' + simp + (m ? '｜档 ' + m[1] + ' 骰 ' + m[2] + ' 果 ' + m[4] : '') + (raw ? '｜落成了一行字' : ''));
  if (opt.show && !ok) { const i = html.search(/§判|data-k="判"/); console.log('      ' + html.slice(Math.max(0, i - 60), i + 300).replace(/\n/g, '⏎')); }
}
console.log('有问题的', bad, '种');
