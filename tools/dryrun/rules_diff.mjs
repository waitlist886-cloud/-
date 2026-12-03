// 两张卡的显示正则过同一批回复，比展开出来的 HTML 是不是一字不差（动了兜底规则以后拿它核“正常的回复没变样”）。
// 用法：node tools/dryrun/rules_diff.mjs <旧卡.json> <新卡.json> <回复.txt> [回复.txt…]
// 样式的 <link>（地址里带样式文件的指纹）先抹掉再比。
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [a, b, ...files] = process.argv.slice(2);
const A = loadCard(a).assistantRegexReplace || [], B = loadCard(b).assistantRegexReplace || [];
const strip = (s) => s.replace(/<link[^>]*>/g, '');
let bad = 0;
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  const x = strip(applyRules(src, A)), y = strip(applyRules(src, B));
  if (x === y) { console.log('一样｜', f, x.length); continue; }
  bad++;
  let i = 0; while (i < x.length && x[i] === y[i]) i++;
  console.log('不一样｜', f, '从第', i, '个字起');
  console.log('  旧：', JSON.stringify(x.slice(Math.max(0, i - 60), i + 120)));
  console.log('  新：', JSON.stringify(y.slice(Math.max(0, i - 60), i + 120)));
}
console.log('不一样的', bad, '／', files.length);
