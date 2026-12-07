// 两套搭法（卡加模组）过同一批回复，各写一份展开以后的 HTML，给 pair_cmp.py 逐段比（12-07 整体检查：新旧本体配新旧模组）。
// 用法：node tools/dryrun/pair_dump.mjs <卡甲> <模组甲,…|-> <卡乙> <模组乙,…|-> <出目录> <样本单.txt 一行一个回复>
//       python -I -X utf8 tools/dryrun/pair_cmp.py <出目录>
import fs from 'node:fs';
import path from 'node:path';
import { loadCard, applyRules, readText } from './lib.mjs';
const [a, ma, b, mb, out, list] = process.argv.slice(2);
const load = (c, ms) => { let r = loadCard(c).assistantRegexReplace; if (ms && ms !== '-') for (const m of ms.split(',')) r = r.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace); return r; };
const ra = load(a, ma), rb = load(b, mb);
fs.mkdirSync(out, { recursive: true });
const files = fs.readFileSync(list, 'utf8').split(/\r?\n/).filter(Boolean);
let i = 0;
const idx = [];
for (const f of files) {
  const src = readText(f).replace(/\r\n/g, '\n');
  fs.writeFileSync(path.join(out, i + '.a.html'), applyRules(src, ra));
  fs.writeFileSync(path.join(out, i + '.b.html'), applyRules(src, rb));
  idx.push(f); i++;
}
fs.writeFileSync(path.join(out, 'index.json'), JSON.stringify(idx));
console.log('写了', i, '份；规则', ra.length, '对', rb.length);
