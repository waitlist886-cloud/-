// 正文不当账本的四道保险（12-12e）：拿两份样本过卡里“全部应用”的规则（就是存进历史、发回模型的那一份），逐项核。
//   平常的一轮（用户 12-12 截图里的原话拼的）：正文段落和 §话 里的【】、紧挨着的品阶、带数值的括号注、加粗、破折号都要清掉；
//     骨架那一段装备说明、〔名｜一句〕、台词里拖长音的“啊——！”、不带数值的括号、§记忆 那一行不许动。
//   存档轮：代码块里的字除了破折号以外一个不许动（六维的括号、命星和背包里的【】、Rare级）。
// 用法：node tools/dryrun/ledger_probe.mjs <卡.json> [show=1]      末行要“不对的 0”
import fs from 'node:fs';
import path from 'node:path';
import { loadCard, applyRules, readText, ROOT } from './lib.mjs';

const [cardF, ...rest] = process.argv.slice(2);
if (!cardF) { console.log('用法：node tools/dryrun/ledger_probe.mjs <卡.json> [show=1]'); process.exit(1); }
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const rules = loadCard(cardF).assistantRegexReplace || [];
const D = path.join(ROOT, '底稿', '状态栏', '大框', '正文不当账本_12-12');
const normal = readText(path.join(D, '样本_平常的一轮.txt')), func = readText(path.join(D, '样本_存档轮.txt'));
const N = applyRules(normal, rules, 'back-end'), F = applyRules(func, rules, 'back-end');
let bad = 0;
const check = (name, ok, more = '') => { if (!ok) bad++; console.log((ok ? '  对  ' : '  不对 ') + name + (ok ? '' : '　' + more)); };

const lines = N.split('\n');
const prose = lines.filter((l) => l && (!l.startsWith('§') || l.startsWith('§话｜')) && !l.startsWith('【'));
const left = prose.flatMap((l) => l.match(/【[^】]*】/g) || []);
check('正文和对话里的【】都拿掉了', left.length === 0, '还剩 ' + left.join(' '));
check('紧挨着的品阶一起拿掉了', !prose.some((l) => /Rare级?(?=[一-龥])/.test(l) && /Rare级?(风雷|矿瘤|老石鳞|断脉)/.test(l)), '');
const notes = prose.flatMap((l) => l.match(/[（(][^（）()\n]*(?:HP|\d%|\dkg|习得|完整率)[^（）()\n]*[）)]/g) || []);
check('带数值的括号注都拿掉了', notes.length === 0, '还剩 ' + notes.join(' '));
check('加粗拿掉了', !N.includes('**'));
check('叙述里的破折号换成了逗号', !/[^\n—\s]——[^\n—\s！]/.test(N));
check('装备说明那一段没动', N.includes('【矿瘤石鳞背甲】Rare·胸甲｜PV +6｜背上的矿瘤能弹开一次钝击｜一天一次｜老石鳞蜥背上整副剥下来的'));
check('〔名｜一句〕没动', N.includes('〔断脉山铜｜山铜矿脉断口上伴生的金青色砂矿〕'));
check('台词里拖长音的破折号没动', N.includes('啊——！林恩你看！'));
check('不带数值的括号没动', N.includes('（她其实一直没睡着。）'));
check('§记忆 那一行没动', N.includes('§记忆｜短期｜[1]（1001-萌芽-上旬五日）矿窝 | 剥了背甲 -> 手艺升档（解剖学 匠人）'));
check('§分支、§面板 没动', N.includes('§分支｜把矿背回去') && N.includes('§面板｜身份｜林恩｜人类｜男｜19'));
const want = func.replace('——继烹饪之后', '，继烹饪之后');
check('存档轮的代码块只有破折号变了', F === want, '');
if (opt.show) { console.log('---- 平常的一轮（发回模型的那一份）----\n' + N + '\n---- 存档轮 ----\n' + F); }
console.log('不对的 ' + bad);
