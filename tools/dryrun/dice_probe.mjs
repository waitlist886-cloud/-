// 命运骰的骰盘认不认得上（12-05 夜，群里：开头的 §骰 玩几轮就不显示了）。
// 一条回复先过骰盘以前的显示正则，量 <details class="sz-hud"> 到 §骰 那一行隔了多少字（骰盘那一条只往后看 6000 字），再过骰盘那一条看认没认上。
// 用法：node tools/dryrun/dice_probe.mjs <卡.json> <回复.txt…>
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [cardF, ...files] = process.argv.slice(2);
const c = loadCard(cardF);
const rules = c.assistantRegexReplace || c.prompt.assistantRegexReplace;
const k = rules.findIndex((r) => r.replaceString.includes('class="sz-dice"'));
for (const f of files) {
  const src = fs.readFileSync(f, 'utf8').replace(/\r/g, '');
  const has = /^§骰｜/m.test(src);
  const mid = applyRules(src, rules.slice(0, k));
  const iHud = mid.indexOf('<details class="sz-hud">');
  const iDice = mid.indexOf('\n§骰｜');
  const after = applyRules(mid, rules.slice(k, k + 1));
  const ok = after.includes('class="sz-dice"');
  console.log(`${f.split(/[\/]/).slice(-2).join('/')}｜原文${has ? '有' : '没有'} §骰｜页签块在第 ${iHud} 字，§骰 在第 ${iDice} 字，隔 ${iDice >= 0 && iHud >= 0 ? iDice - iHud : '—'} 字｜骰盘${ok ? '认上了' : '没认上'}`);
}
