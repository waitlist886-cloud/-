// 一条回复过一张或几张卡的显示正则，看正文落在哪：手札页开没开、正文头一段在手札页里还是在推演的折叠框里、对话和分支各有几条在手札页里。
// 用法：node tools/dryrun/prose_where.mjs <回复.txt> <卡.json> [卡.json…]
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [fx, ...cards] = process.argv.slice(2);
const src = fs.readFileSync(fx, 'utf8').replace(/\r/g, '');
const first = (src.split('\n').find((l) => l.trim() && !l.startsWith('§')) || '').slice(0, 12);
for (const c of cards) {
  const out = applyRules(src, loadCard(c).assistantRegexReplace || []);
  const iPage = out.indexOf('<div class="sz-page sz-prose">');
  const iHud = out.indexOf('<div class="sz-hud-body">');
  const iHudEnd = out.indexOf('</details>', iHud);
  const iTxt = out.indexOf(first);
  const iTabs = out.indexOf('<nav class="sz-tabs">');
  const inPage = (re) => [...out.matchAll(re)].filter((m) => iPage >= 0 && m.index > iPage && (iTabs < 0 || m.index < iTabs)).length;
  const all = (re) => [...out.matchAll(re)].length;
  const where = iPage < 0 ? '手札页没开，正文在推演的折叠框里' : iTxt > iPage ? '在手札页里' : '手札页开了，可是正文头一段在它前头';
  console.log(`${c.split(/[\\/]/).slice(-2).join('/')}｜${where}｜对话 ${inPage(/<div class="sz-say"/g)}／${all(/<div class="sz-say"/g)} 在手札页｜分支 ${inPage(/<li data-action/g)}／${all(/<li data-action/g)}｜页签 ${iTabs >= 0 ? '有' : '没有'}｜推演框收在第 ${iHudEnd} 个字，正文在第 ${iTxt} 个字｜残留 § ${(out.match(/^§[^\n<]{0,20}/gm) || []).length} 行`);
}
