// 逐条套显示正则，盯着一个条件什么时候变：每套完一条，看“甲这几个字在乙这几个字前头吗”（或者某几个字在不在），变了就印是哪一条规则、前后各一截。
// 用来追“哪一条规则把一页塞进了另一页”。
// 用法：node tools/dryrun/trace_rules.mjs <卡.json> <回复.txt> before=<甲>,<乙> | has=<字> [mods=模组.json,…] [move=<pick 正则>;<before|after>;<anchor 正则|end|start>]
import fs from 'node:fs';
import { loadCard, readText } from './lib.mjs';
const argv = process.argv.slice(2);
const opt = Object.fromEntries(argv.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, f] = argv.filter((a) => !/^[a-z]+=/.test(a));
if (!cardF || !f || (!opt.before && !opt.has)) { console.log('用法：node tools/dryrun/trace_rules.mjs <卡.json> <回复.txt> before=<甲>,<乙> | has=<字> [mods=] [move=]'); process.exit(1); }
let rules = loadCard(cardF).assistantRegexReplace || [];
for (const m of (opt.mods || '').split(',').filter(Boolean)) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
let lines = readText(f).replace(/\r\n/g, '\n').split('\n');
if (opt.move) {
  const [pick, wh, anchor] = opt.move.split(';');
  const P = new RegExp(pick), idx = lines.map((l, i) => (P.test(l) ? i : -1)).filter((i) => i >= 0);
  const moved = idx.map((i) => lines[i]); const take = new Set(idx); const rest = lines.filter((_, i) => !take.has(i));
  let at = anchor === 'end' ? rest.length : anchor === 'start' ? 0 : (() => { const Q = new RegExp(anchor); const hit = rest.map((l, i) => (Q.test(l) ? i : -1)).filter((i) => i >= 0); return wh === 'before' ? hit[0] : hit[hit.length - 1] + 1; })();
  lines = rest.slice(0, at).concat(moved, rest.slice(at));
}
let text = lines.join('\n');
const state = (t) => {
  if (opt.has) return t.includes(opt.has) ? '有' : '没有';
  const [a, b] = opt.before.split(',');
  const i = t.indexOf(a), j = t.indexOf(b);
  return i < 0 || j < 0 ? (i < 0 ? '甲没有' : '') + (j < 0 ? '乙没有' : '') : (i < j ? '甲在前' : '乙在前');
};
let prev = state(text);
console.log('起头：', prev);
rules.forEach((r, k) => {
  if (r.enabled === false || (r.messageRole !== 'all' && r.messageRole !== 'assistant') || (r.applyMode !== 'all' && r.applyMode !== 'front-end')) return;
  const m = r.regex.startsWith('/') ? r.regex.match(/^\/([\s\S]*)\/([^/]*)$/) : null;
  const before = text;
  text = m ? text.replace(new RegExp(m[1], [...m[2]].filter((x) => 'imsg'.includes(x)).join('')), r.replaceString) : text.split(r.regex).join(r.replaceString);
  const st = state(text);
  if (st !== prev) {
    let i = 0; while (i < before.length && before[i] === text[i]) i++;
    console.log('第', k + 1, '条「' + r.name + '」以后：', prev, '→', st, '\n   式子：', r.regex.slice(0, 260), '\n   改动起头处 旧：', JSON.stringify(before.slice(Math.max(0, i - 60), i + 160)), '\n               新：', JSON.stringify(text.slice(Math.max(0, i - 60), i + 160)));
    prev = st;
  }
});
