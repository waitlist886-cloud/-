// node diff_all.mjs <旧卡> <新卡> <样本单.txt>：两张卡的显示正则过同一批回复，展开出来的逐字比。
// 不一样的分两种：样本自己没写 §记忆 也没写 §预载（等于没写完的回复，新卡照设计停在“状态栏写入中”）；别的（要看）。
import fs from 'node:fs';
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const lib = await import('file:///' + ROOT + '/tools/dryrun/lib.mjs');
const [a, b, listF] = process.argv.slice(2);
const A = lib.loadCard(a).assistantRegexReplace, B = lib.loadCard(b).assistantRegexReplace;
const strip = (s) => s.replace(/<link[^>]*>/g, '');
const files = fs.readFileSync(listF, 'utf8').split('\n').filter(Boolean);
let same = 0; const gated = [], other = [];
for (const f of files) {
  const src = lib.readText(ROOT + '/' + f);
  const x = strip(lib.applyRules(src, A)), y = strip(lib.applyRules(src, B));
  if (x === y) { same++; continue; }
  const done = /\n§(?:记忆｜|预载)/.test(src);
  let i = 0; while (i < x.length && x[i] === y[i]) i++;
  (done ? other : gated).push({ f, i, x: x.slice(Math.max(0, i - 80), i + 160), y: y.slice(Math.max(0, i - 80), i + 160), wr: y.includes('data-k="写入"') });
}
console.log('样本', files.length, '份：一样', same, '；没写记忆也没写预载、照设计收着的', gated.length, '；别的不一样', other.length);
for (const o of other) { console.log('!! 别的不一样｜', o.f, '从第', o.i, '字起'); console.log('   旧：', JSON.stringify(o.x)); console.log('   新：', JSON.stringify(o.y)); }
console.log('--- 收着的（都该有“写入”那一行）：');
for (const g of gated) console.log('  ', g.wr ? '有' : '没有！', g.f);
