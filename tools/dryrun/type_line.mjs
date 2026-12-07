// 一行记录一个字一个字写出来的时候页上是什么样：把回复截到这一行的每一个字，各套一遍显示正则，状态变了就印一行。
// 看的是“写到一半闪一下朴素行、露一下原样的字”和“写到一半认得出、写完反而认不出”。
// 用法：node tools/dryrun/type_line.mjs <卡.json> <回复.txt> <行首的字（认哪一行）> [class=要数的类名，逗号隔开] [mods=模组.json,…]
import fs from 'node:fs';
import { loadCard, applyRules, readText } from './lib.mjs';
const argv = process.argv.slice(2);
const opt = Object.fromEntries(argv.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, f, head] = argv.filter((a) => !/^[a-z]+=/.test(a));
if (!head) { console.log('用法：node tools/dryrun/type_line.mjs <卡.json> <回复.txt> <行首的字> [class=] [mods=]'); process.exit(1); }
let rules = loadCard(cardF).assistantRegexReplace || [];
for (const m of (opt.mods || '').split(',').filter(Boolean)) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
const src = readText(f).replace(/\r\n/g, '\n');
const lines = src.split('\n');
const li = lines.findIndex((l) => l.startsWith(head));
if (li < 0) { console.log('没有以这几个字起头的行'); process.exit(1); }
const start = lines.slice(0, li).join('\n').length + (li ? 1 : 0);
const L = lines[li];
const name = (/^§([^｜\n]{1,8})/.exec(L) || [])[1] || '';
const CLS = (opt.class || 'sz-say,sz-waza,sz-rite,sz-judge,sz-meal,sz-sl,sz-ab,sz-cell,sz-buff,sz-res,sz-foe,sz-enc,sz-npc').split(',');
const base = applyRules(src.slice(0, start), rules);
const cnt = (h, k) => (h.match(new RegExp('class="(?:[^"]* )?' + k + '(?: [^"]*)?"', 'g')) || []).length;
const b0 = Object.fromEntries(CLS.map((k) => [k, cnt(base, k)]));
const row0 = (base.match(/class="sz-f sz-row"/g) || []).length;
const leak0 = (base.replace(/<[^>]+>/g, ' ').match(/§|｜/g) || []).length;
let prev = null, rowFlash = 0, leakFlash = 0;
for (let k = 1; k <= L.length; k++) {
  const h = applyRules(src.slice(0, start + k), rules);
  const got = CLS.filter((c) => cnt(h, c) > b0[c]).map((c) => c + '+' + (cnt(h, c) - b0[c]));
  const row = (h.match(/class="sz-f sz-row"/g) || []).length - row0;
  const lk = (h.replace(/<[^>]+>/g, ' ').match(/§|｜/g) || []).length - leak0;
  if (row > 0) rowFlash++; if (lk > 0) leakFlash++;
  const st = (got.join(' ') || '什么都没出') + (row > 0 ? ' 朴素行+' + row : '') + (lk > 0 ? ' 原样记号+' + lk : '');
  if (st !== prev) { console.log(String(k).padStart(4), JSON.stringify(L.slice(Math.max(0, k - 12), k)).padEnd(30), st); prev = st; }
}
console.log('这一行', L.length, '个字；当中落成朴素行的', rowFlash, '步，露原样记号的', leakFlash, '步');
