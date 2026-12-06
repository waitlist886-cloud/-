// 千风原（模组）写歪了会不会掉回扩展页：拿一份回复，把千风原那一块换成各种写法，套本体加模组的显示正则，
// 看整块挪没挪到分支底下（sz-net qf），扩展页里还剩几行原样的千风原记录。
// 用法：node tools/dryrun/qf_probe.mjs <本体卡.json> <模组.json> <底子回复.txt> <写法.json>
//   写法.json：[{"名": "…", "块": "§MOD｜千风原｜开板｜…\n§MOD｜千风原｜热｜…"}]，块插在 §见闻 最后一行后头
import fs from 'node:fs';
import { loadCard, applyRules, readText } from './lib.mjs';
const [cardF, modF, baseF, varF] = process.argv.slice(2);
const rules = (loadCard(cardF).assistantRegexReplace || []).concat(loadCard(modF).assistantRegexReplace || []);
const base = readText(baseF).replace(/^§MOD｜千风原｜[^\n]*\n?/gm, '');
const lines = base.split('\n');
let at = -1;
lines.forEach((l, i) => { if (l.startsWith('§见闻｜')) at = i; });
let bad = 0;
for (const v of JSON.parse(fs.readFileSync(varF, 'utf8'))) {
  const ls = lines.slice();
  ls.splice(at + 1, 0, v['块']);
  const html = applyRules(ls.join('\n'), rules);
  const moved = html.includes('class="sz-net qf"');
  const raw = (html.match(/data-m="千风原"/g) || []).length;
  const posts = (html.match(/class="qf-(?:hot|post)"/g) || []).length;
  const ok = moved && raw === 0;
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + v['名'] + '｜挪到分支底下 ' + (moved ? '是' : '否') + '｜认成帖 ' + posts + '｜原样留着的行 ' + raw);
}
console.log('写歪了掉回去的', bad, '种');
