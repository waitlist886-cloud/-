// 千风原（模组）认楼号：拿一份回复，把千风原那一块换成各种写法，套本体加模组的显示正则，
// 看每一帖的每一楼认出来的楼号、ID、头像上的字对不对，整块挪没挪到分支底下。
// 用法：node tools/dryrun/qf_floor_probe.mjs <本体卡.json> <模组.json> <底子回复.txt> <写法.json> [show=1]
//   写法.json：[{"名": "…", "块": "§MOD｜千风原｜开板｜…\n§MOD｜千风原｜热｜…", "期": ["41|分会执事甲", "|路人"], "从": ["41", ""]}]
//   期：照页面上的次序，一楼一项，写成 楼号|ID（没写楼号的楼号那一截空着）；从：每一帖“从第几楼看起”那一行的数（没有写空串），可不写
import fs from 'node:fs';
import { loadCard, applyRules, readText } from './lib.mjs';
const args = process.argv.slice(2);
const show = args.includes('show=1');
const [cardF, modF, baseF, varF] = args.filter(a => !a.startsWith('show='));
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
  const floors = [];
  for (const m of html.matchAll(/<span class="qr[^"]*">([\s\S]*?)<u class="qfn">(\d*)<\/u><\/span>/g)) {
    const id = (m[1].match(/<b>([^<]*)/) || [, '?'])[1];
    const av = (m[1].match(/<i class="qav[^>]*>(?:<s>)?([^<])/) || [, ''])[1];
    floors.push(m[2] + '|' + id + (av && av !== id[0] ? '〔头像字 ' + av + '〕' : '') + (m[1].includes('class="qop"') ? '〔楼主〕' : ''));
  }
  const loose = (html.match(/<span class="qr[^"]*">(?:(?!<\/span>)[\s\S])*?<\/span>/g) || []).filter(s => !s.includes('class="qfn"')).length;
  const from = [...html.matchAll(/<div class="qh-r"( data-from="(\d+)")?>/g)].map(m => m[2] || '');
  const want = v['期'] || [];
  const okF = JSON.stringify(floors) === JSON.stringify(want);
  const okFrom = !v['从'] || JSON.stringify(from) === JSON.stringify(v['从']);
  const ok = moved && raw === 0 && okF && okFrom && loose === 0;
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + v['名'] + '｜挪到分支底下 ' + (moved ? '是' : '否') + '｜原样留着的行 ' + raw + '｜认出的楼 ' + floors.length + (loose ? '｜没带楼号格的楼 ' + loose : ''));
  if (!ok || show) {
    console.log('     认出：' + JSON.stringify(floors));
    if (!okF) console.log('     该是：' + JSON.stringify(want));
    console.log('     从第几楼看起：' + JSON.stringify(from) + (okFrom ? '' : '  该是 ' + JSON.stringify(v['从'])));
  }
}
console.log('跟预期不一样的', bad, '种');
