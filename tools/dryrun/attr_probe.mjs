// 结算模组的属性行写歪了会怎样：把样本里的属性行换成各种写法，套本体加模组的显示正则，数认出几枚小签、还漏出什么原样的字。
// 12-12 玩家截图：MANA(光原力) 1671→1704、MIND 1966+20→1999+20 两项没认上。
// 用法：node tools/dryrun/attr_probe.mjs <merge_mods.py 出的卡> [底子回复，默认 底稿/结算/样本_结算_战斗.txt] [show=1]
import path from 'node:path';
import { loadCard, applyRules, readText, ROOT } from './lib.mjs';
const [cardF, baseF0, ...rest] = process.argv.slice(2);
const show = (baseF0 || '').startsWith('show=') || rest.includes('show=1');
const baseF = baseF0 && !baseF0.startsWith('show=') ? baseF0 : path.join(ROOT, '底稿', '结算', '样本_结算_战斗.txt');
const rules = loadCard(cardF).assistantRegexReplace || [];
const base = readText(baseF);
// [名, 换进去的那一行的后半截, 该认出几枚]
const V = [
  ['原样', 'STR 46→48｜VGR 42→44', 2],
  ['玩家那一行', 'DEX 1395→1428｜MANA(光原力) 1671→1704｜MIND 1966+20→1999+20｜FTH 1542→1575', 4],
  ['全角括号注', 'MANA（光原力）1671→1704｜STR（臂力） 46→48', 2],
  ['带冒号', 'STR：46→48｜DEX: 30→31', 2],
  ['数后头写涨多少', 'STR 46→48（+2）｜VGR 42→44(+2)', 2],
  ['两头都带加成', 'MIND 1966+20→1999+20', 1],
  ['只有后头带加成', 'MIND 1966→1999+20', 1],
  ['全角加号', 'MIND 1966＋20→1999＋20', 1],
  ['七位数', 'STR 1234567→1234600', 1],
  ['加号写法', 'STR +2｜VGR +2', 2],
  ['加号带括号注', 'MANA(光原力) +33｜STR：+2', 2],
  ['顿号隔开', 'STR 46→48、VGR 42→44、DEX 30→31', 3],
  ['逗号隔开', 'STR 46→48，VGR 42→44', 2],
  ['别的箭头', 'STR 46->48｜VGR 42 → 44｜DEX 30=>31', 3],
  ['六项全写', 'STR 46→48｜DEX 30→31｜MANA 48→50｜MIND 39→40｜VGR 42→44｜FTH 20→21', 6],
  ['后头带一句话', 'STR 46→48｜VGR 42→44｜越阶苦战逼出来的', 2],
  ['括号注里带数', 'MANA(光原力·二阶) 1671→1704', 1],
];
let bad = 0;
for (const [name, tail, want] of V) {
  let n = 0;
  const src = base.replace(/^§MOD｜结算｜属性｜洛恩·维斯特｜[^\n]*$/m, () => { n++; return '§MOD｜结算｜属性｜洛恩·维斯特｜' + tail; });
  if (!n) { console.log('底子里没有洛恩那一行属性'); process.exit(1); }
  const html = applyRules(src, rules);
  const m = /<span class="js-r js-at">([\s\S]*?)<i class="js-ae"><\/i><\/span>/.exec(html);
  if (!m) { bad++; console.log('坏  ' + name + '｜属性那一格没出来'); continue; }
  const chips = [...m[1].matchAll(/<span class="js-a" data-k="(\w+)">([\s\S]*?)<\/span>/g)];
  const left = m[1].replace(/<span class="js-a"[\s\S]*?<\/span>/g, '').replace(/<[^>]+>/g, '').trim();
  const txt = chips.map((c) => c[1] + ' ' + c[2].replace(/<b>[^<]*<\/b>/, '').replace(/<u>([^<]*)<\/u>/, (a, b) => (b ? '〔' + b + '〕' : '')).replace(/<\/i>/, ' ▸ ').replace(/<[^>]+>/g, '').trim()).join('｜');
  const ok = chips.length === want && (!left || name === '后头带一句话');
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + name + '｜小签 ' + chips.length + '/' + want + (left ? '｜剩下的字：' + left : '') + (show || !ok ? '｜' + txt : ''));
}
console.log('不对的', bad);
