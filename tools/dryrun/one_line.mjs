// 把回复里某一行（照行首的字找）换成给定的写法，套卡里的显示正则，印出页上跟它有关的那一截（照关键字找）。逐栏写歪查出毛病以后，拿它看单独一种写法落成什么。
// 用法：node tools/dryrun/one_line.mjs <卡.json> <回复.txt> <行首的字> <新的一行> <在页上找的字> [前后各印多少字，默认 300]
import { loadCard, applyRules, readText } from './lib.mjs';
const [cardF, replyF, head, line, find, span] = process.argv.slice(2);
if (!find) { console.log('用法：node tools/dryrun/one_line.mjs <卡.json> <回复.txt> <行首的字> <新的一行> <在页上找的字> [前后各印多少字]'); process.exit(1); }
const rules = loadCard(cardF).assistantRegexReplace || [];
const lines = readText(replyF).replace(/\r\n/g, '\n').split('\n');
const i = lines.findIndex((l) => l.startsWith(head));
if (i < 0) { console.log('回复里没有以这几个字起头的行：', head); process.exit(1); }
lines[i] = line;
const h = applyRules(lines.join('\n'), rules);
const n = Number(span || 300);
let at = 0, k = 0;
while ((at = h.indexOf(find, at)) >= 0 && k < 3) { console.log('——', at, '\n' + h.slice(Math.max(0, at - n), at + n).replace(/\n/g, '⏎')); at += find.length; k++; }
if (!k) console.log('页上找不到：', find);
const text = h.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
console.log('页上原样的 § 和竖线：', (text.match(/§|｜/g) || []).length);
