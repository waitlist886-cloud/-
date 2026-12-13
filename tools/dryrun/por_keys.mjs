// 一条回复过完显示规则以后，对话框、同行卡、浮栏、检定面板各处的头像认的是哪个立绘键（data-portrait）和整个名字（data-full）。
// 用法：node tools/dryrun/por_keys.mjs <卡.json> <回复.txt…> [only=名字里含的字]
// 12-12 查诺伦摘盔那一套立绘换不换的时候写的：显示规则这一头给了什么键，一眼看得出；键对着哪张图另拿 por_dump.mjs 在浏览器里量。
import path from 'node:path';
import { loadCard, readText, applyRules } from './lib.mjs';
const args = process.argv.slice(2);
const opt = Object.fromEntries(args.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, ...files] = args.filter((a) => !/^[a-z]+=/.test(a));
const rules = loadCard(cardF).assistantRegexReplace || [];
for (const f of files) {
  const html = applyRules(readText(f), rules);
  const rows = [];
  const re = /<(?:div|label|i|span|b|section)\b[^>]*class="((?:sz-say|sz-npc|sz-pfc|jg-w)\b[^"]*)"[^>]*>/g;
  let m;
  while ((m = re.exec(html))) {
    const tag = m[0];
    const por = (tag.match(/data-portrait="([^"]*)"/) || [])[1];
    if (por === undefined) continue;
    const full = (tag.match(/data-full="([^"]*)"/) || [])[1] || '';
    const o = (tag.match(/data-o="([^"]*)"/) || [])[1] || '';
    if (opt.only && !(por + full).includes(opt.only)) continue;
    rows.push([m[1].split(' ')[0], por, full, o].join('｜'));
  }
  const cnt = {};
  for (const r of rows) cnt[r] = (cnt[r] || 0) + 1;
  console.log('== ' + path.basename(f));
  for (const [r, n] of Object.entries(cnt)) console.log('   ' + r + (n > 1 ? '  ×' + n : ''));
}
