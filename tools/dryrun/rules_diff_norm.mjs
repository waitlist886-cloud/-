// 用法：node tools/dryrun/rules_diff_norm.mjs <旧卡.json> <新卡.json> <回复.txt…>
// 跟 rules_diff.mjs 一样逐字比，比之前两边都把空的 <em></em> 拿掉（12-06 装、能两条并成一条，不带说明的多一个空 em，样式里藏掉）
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [a, b, ...files] = process.argv.slice(2);
const A = loadCard(a).assistantRegexReplace || [], B = loadCard(b).assistantRegexReplace || [];
const strip = (s) => s.replace(/<link[^>]*>/g, '').replace(/<em><\/em>/g, '').replace(/ data-x=""/g, '');
let diff = 0;
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  const x = strip(applyRules(src, A)), y = strip(applyRules(src, B));
  if (x === y) { console.log('一样｜', f); continue; }
  diff++;
  let i = 0; while (i < x.length && x[i] === y[i]) i++;
  console.log('不一样｜', f, '从第', i, '个字起');
  console.log('  旧：', JSON.stringify(x.slice(Math.max(0, i - 60), i + 160)));
  console.log('  新：', JSON.stringify(y.slice(Math.max(0, i - 60), i + 160)));
}
console.log('不一样的', diff, '／', files.length);
