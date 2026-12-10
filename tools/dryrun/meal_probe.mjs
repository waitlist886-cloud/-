// 开饭那一行（§膳）写歪了会怎样：拿玩家那一条回复当底子，把 §膳 那一行换成各种写法，套卡里的显示正则，
// 数开饭卡里认出几条特性、几条饭技能、管到有没有，特性的字有没有漏在卡外头。
// 12-10 群里一位玩家一直碰上开饭卡只有菜名和品质档、特性一条没有，拿不到那几条回复的原文，照这个把写法一种一种试（life_fx.py 的「膳」）。
// 用法：node tools/dryrun/meal_probe.mjs <卡.json> <底子回复.txt，要带一行 §膳> [show=1]
//   底子可以用 底稿/状态栏/大框/样本_开饭行_底子.txt（玩家 12-10 那一条回复，头一轮在金穗晨光餐馆吃早饭）
import { loadCard, applyRules, readText } from './lib.mjs';

const [cardF, baseF, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const rules = loadCard(cardF).assistantRegexReplace || [];
const base = readText(baseF).replace(/\r\n/g, '\n');

const N = '汤鳞温泉蛋火腿焗饭配湖雾茶';
const T7 = ['【爆汁】力量', '【山脉的醇】力量潜力', '【满满一盆】体魄', '【寒泉】精神潜力', '【回荡七夜】感应潜力', '【抗寒】一段', '【醒神】二段'];
const T = T7.join('、');
const SK = '饭技能 酒馆里的耳朵、不怕冷的肚子';
const TO = '管到 下一回睡醒';
const L = (s) => s;
const V = [
  ['照骨架', `§膳｜${N}｜名店的｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['玩家这一条（自编形容词）', null, 3],
  ['特性带冒号', `§膳｜${N}｜名店的｜特性：${T}｜${SK}｜${TO}`, 7],
  ['没写特性两个字', `§膳｜${N}｜名店的｜${T}｜${SK}｜${TO}`, 7],
  ['逗号隔开', `§膳｜${N}｜名店的｜特性 ${T7.join('，')}｜${SK}｜${TO}`, 7],
  ['分号隔开', `§膳｜${N}｜名店的｜特性 ${T7.join('；')}｜${SK}｜${TO}`, 7],
  ['空格隔开', `§膳｜${N}｜名店的｜特性 ${T7.join(' ')}｜${SK}｜${TO}`, 7],
  ['挨着不隔', `§膳｜${N}｜名店的｜特性 ${T7.join('')}｜${SK}｜${TO}`, 7],
  ['一条一栏', `§膳｜${N}｜名店的｜特性 ${T7.join('｜')}｜${SK}｜${TO}`, 7],
  ['名目叫词条', `§膳｜${N}｜名店的｜词条 ${T}｜${SK}｜${TO}`, 7],
  ['名目叫味道词', `§膳｜${N}｜名店的｜味道词 ${T}｜${SK}｜${TO}`, 7],
  ['名目叫特性词条', `§膳｜${N}｜名店的｜特性词条 ${T}｜${SK}｜${TO}`, 7],
  ['饭技能在前', `§膳｜${N}｜名店的｜${SK}｜特性 ${T}｜${TO}`, 7],
  ['管到在前', `§膳｜${N}｜名店的｜${TO}｜特性 ${T}｜${SK}`, 7],
  ['多一栏价钱', `§膳｜${N}｜名店的｜价钱 1索恩20便士｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['多一栏谁做的', `§膳｜${N}｜名店的｜掌勺 金穗晨光餐馆的主厨｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['品质档带注', `§膳｜${N}｜名店的（多三成，推一条一段）｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['品质档写成品质 名店的', `§膳｜${N}｜品质 名店的｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['特性带说明（长）', `§膳｜${N}｜名店的｜特性 ${T7.map((t) => t + '（来自炭烤火腿的油脂与湖鳞温泉蛋的蛋黄，在舌尖化开时带着地脉的温热）').join('、')}｜${SK}｜${TO}`, 7],
  ['维写在括号里', `§膳｜${N}｜名店的｜特性 【爆汁】（力量）、【山脉的醇】（力量潜力）、【满满一盆】（体魄）、【寒泉】（精神潜力）、【回荡七夜】（感应潜力）、【抗寒】（一段）、【醒神】（二段）｜${SK}｜${TO}`, 7],
  ['特性换到下一行', `§膳｜${N}｜名店的｜${SK}｜${TO}\n特性 ${T}`, 7],
  ['名字很长', `§膳｜汤鳞温泉蛋配炭烤熏火腿与黄油焗烤白麦饭佐银镜湖雾茶与暖泉百花蜜煎白麦厚吐司早膳全套｜名店的｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['粗体', `**§膳｜${N}｜名店的｜特性 ${T}｜${SK}｜${TO}**`, 7],
  ['膳后冒号', `§膳：${N}｜名店的｜特性 ${T}｜${SK}｜${TO}`, 7],
  ['两道菜两行', `§膳｜${N}｜名店的｜特性 ${T}｜${SK}｜${TO}\n§膳｜露玫蔷薇花酒可丽饼｜像样的｜特性 【蜜甜】魔力、【沁心】精神｜｜管到 下一回睡醒`, 9],
  ['只写名和档', `§膳｜${N}｜名店的`, 0],
  ['下一行是味道起头的正文', `§膳｜${N}｜名店的｜特性 ${T}｜${SK}｜${TO}\n味道比想象中还要好，伊莉丝在旁边看得直咽口水。`, 7, '味道比想象中还要好'],
];
const page = (h) => h.replace(/<style[\s\S]*?<\/style>/g, '');
const txt = (h) => h.replace(/<[^>]+>/g, ' ').replace(/[ⓐ-ⓩⒶ-Ⓩ]/g, '').replace(/\s+/g, ' ');
let bad = 0;
for (const [name, line, want, stay] of V) {
  const src = line === null ? base : base.replace(/^§膳｜[^\n]*$/m, line);
  const html = page(applyRules(src, rules));
  const meals = [...html.matchAll(/<div class="sz-meal"[\s\S]*?<\/span><\/span><\/div>/g)].map((m) => m[0]);
  const trs = meals.flatMap((m) => [...m.matchAll(/<span class="sz-tr" data-w="([^"]*)" data-k="([^"]*)"/g)].filter((x) => x[1] || x[2]).map((x) => x[1] + (x[2] ? '/' + x[2] : '')));
  const sks = meals.flatMap((m) => [...m.matchAll(/<span class="sz-or" data-p="饭技能">([^<]+)</g)].map((x) => x[1]));
  const tos = meals.flatMap((m) => [...m.matchAll(/class="ml-to" data-v="([^"]*)"/g)].map((x) => x[1])).filter(Boolean);
  let out = html; for (const m of meals) out = out.split(m).join(' ');
  const left = txt(out);
  const leak = ['爆汁', '山脉的醇', '满满一盆', '回荡七夜', '§膳', '酒馆里的耳朵'].filter((w) => left.includes(w));
  if (stay && !left.includes(stay)) leak.push('正文被吃进卡里');
  const ok = meals.length && trs.length === want && !leak.length && (want === 0 || (sks.length >= 1 && tos.length >= 1));
  if (!ok && line !== null) bad++;
  console.log((ok ? '好  ' : '坏  ') + name + '｜卡 ' + meals.length + '｜特性 ' + trs.length + '/' + want + '｜饭技能 ' + sks.length + '｜管到 ' + (tos[0] || '无') + (leak.length ? '｜卡外漏出：' + leak.join('、') : ''));
  if (opt.show) console.log('      ' + trs.join('  ').slice(0, 300));
}
console.log('有问题的', bad, '种');
