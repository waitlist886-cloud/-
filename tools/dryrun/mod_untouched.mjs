// 装了「演出」以后，把它自己插的东西抹掉，别的地方应当跟没装时一字不差。
// 用法：node tools/dryrun/mod_untouched.mjs <本体卡> <本体接上模组的卡（底稿/结算/merge_local.py 出的）> <回复…>
// 带 §MOD｜演出 的回复跳过。别的模组只添 link 的（时刻）直接能用；模组往别处插了东西的，照下面 strip 的样子添它自己的那几样。
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [a, b, ...files] = process.argv.slice(2);
const A = loadCard(a).assistantRegexReplace || [], B = loadCard(b).assistantRegexReplace || [];
const strip = (s) => s.replace(/<link[^>]*>/g, '')
  .replace(/<i class="yc-env"[^>]*><\/i>/g, '')
  .replace(/<i class="yc-bg"><\/i>/g, '')
  .replace(/<i class="yc-g" data-n="[^"]*"><\/i>/g, '')
  .replace(/<i class="yc-w jg-w"[^>]*><i class="yc-p"><\/i><i class="yc-l"><\/i><i class="yc-e"><\/i><\/i>/g, '')
  .replace(/<i class="yc-st" data-o="[^"]*"><\/i>/g, '')
  .replace(/<i class="yc-dmg" data-v="[^"]*"><\/i>/g, '')
  .replace(/<p class="yc-(?:shout|hush)">/g, '<p>')
  .replace(/(<div class="sz-enc") data-s="[^"]*"/g, '$1');
let bad = 0, n = 0;
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8');
  if (/§MOD｜演出/.test(src)) continue;
  n++;
  const x = strip(applyRules(src, A)), y = strip(applyRules(src, B));
  if (x === y) continue;
  bad++;
  let i = 0; while (i < x.length && x[i] === y[i]) i++;
  console.log('不一样｜', f, '从第', i, '个字起');
  console.log('  没装：', JSON.stringify(x.slice(Math.max(0, i - 80), i + 160)));
  console.log('  装了：', JSON.stringify(y.slice(Math.max(0, i - 80), i + 160)));
}
console.log('不一样的', bad, '／', n);
