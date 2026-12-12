// 正文不当账本的几道保险（12-12e）在真回复上改了什么：新旧两张卡过同一批回复，比“发回模型的那一份”（只套全部应用的规则）。
// 用法：node tools/dryrun/ledger_diff.mjs <旧卡.json> <新卡.json> <回复.txt…>
//   先把破折号换逗号、去加粗这两样全局的在旧的那一份上做掉，剩下的改动才是【】和括号注那两条带来的：数改了几行、落在哪几类行上，
//   列出拿掉了哪些括号注、哪些【】。“不该动却动了的行”要是 0（改动只许落在正文段落和 §话 上）。
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [a, b, ...files] = process.argv.slice(2);
const A = loadCard(a).assistantRegexReplace || [], B = loadCard(b).assistantRegexReplace || [];
const glob = (s) => s.replace(/\*\*([^*\n]{1,60})\*\*/g, '$1').replace(/([^\n—\s])——(?=[^\n—\s！？!?。，、…」”）)])/g, '$1，');
let n0 = 0, n1 = 0; const kinds = {}, kinds0 = {}; const show = [], odd = [];
let brk = 0, par = 0;
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n');
  const x = applyRules(src, A, 'back-end').split('\n'), y = applyRules(src, B, 'back-end').split('\n');
  if (x.length !== y.length) { odd.push(f); continue; }
  for (let i = 0; i < x.length; i++) {
    if (x[i] === y[i]) continue;
    const k = x[i].startsWith('§') ? x[i].split('｜')[0] : '正文段落';
    kinds0[k] = (kinds0[k] || 0) + 1; n0++;
    if (glob(x[i]) === y[i]) continue;
    n1++; kinds[k] = (kinds[k] || 0) + 1;
    brk += (x[i].match(/【/g) || []).length - (y[i].match(/【/g) || []).length;
    par += (x[i].match(/[（(]/g) || []).length - (y[i].match(/[（(]/g) || []).length;
    if (k !== '正文段落' && k !== '§话') odd.push(f + ' ｜ ' + x[i].slice(0, 80));
    else if (show.length < 400) show.push([f.split('/').slice(-3).join('/'), glob(x[i]), y[i]]);
  }
}
console.log('全部改动', n0, '行', JSON.stringify(kinds0));
console.log('除去破折号和加粗以后还改了的', n1, '行', JSON.stringify(kinds), '；拿掉的【】', brk, '对，拿掉的括号', par, '处；不该动却动了的行', odd.length);
for (const o of odd.slice(0, 10)) console.log('   怪：', o);
// 列出每一处拿掉的东西（逐处对照）
const removed = {};
for (const [f, o, n] of show) {
  for (const m of o.matchAll(/(?:(?:Normal|Rare|Epic|Legend|Unique)级?)?【[^】\n]{1,24}】|[（(][^（）()\n]{0,120}[）)]/g)) {
    if (!n.includes(m[0])) removed[m[0]] = (removed[m[0]] || 0) + 1;
  }
}
const list = Object.entries(removed).sort((p, q) => q[1] - p[1]);
console.log('拿掉的东西', list.length, '种。括号注那一类：');
for (const [s, c] of list.filter(([s]) => /^[（(]/.test(s))) console.log('   ', c, s.slice(0, 110));
console.log('【】那一类（头 40 种）：');
console.log('   ' + list.filter(([s]) => !/^[（(]/.test(s)).slice(0, 40).map(([s, c]) => s + '×' + c).join('  '));
