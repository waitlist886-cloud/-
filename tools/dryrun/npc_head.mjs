// 同行页认不认某一种写法的角色头（§角色｜…）：把样本里头一位的头换成各种写法，过一遍显示正则，看出了几张卡、有没有残留、这一位的卡是哪一种。
// 12-04 玩家的差评条：“巴尔缇娜角色卡因立绘短名或档案字段不匹配被前端解析器跳过未显示”，拿它查。
// 用法：node tools/dryrun/npc_head.mjs <回复.txt> <卡.json> <写法.json>
//   写法.json：{"底座": "§底座｜……（可不写，写了就换掉样本的底座）", "写法": {"标签": "§角色｜……", …}}
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [fx, cardPath, varPath] = process.argv.slice(2);
const rules = loadCard(cardPath).assistantRegexReplace || [];
const v = JSON.parse(fs.readFileSync(varPath, 'utf8'));
const lines = fs.readFileSync(fx, 'utf8').replace(/\r/g, '').split('\n');
if (v['底座']) { const i = lines.findIndex((l) => l.startsWith('§底座｜')); lines[i] = v['底座']; }
const i0 = lines.findIndex((l) => l.startsWith('§角色｜'));
console.log('原来的｜', lines[i0]);
for (const [tag, head] of Object.entries(v['写法'])) {
  const L = lines.slice(); L[i0] = head;
  const out = applyRules(L.join('\n'), rules);
  const cards = [...out.matchAll(/<div class="sz-npc"([^>]*)>[\s\S]{0,400}?<div class="sz-npc-name"><b>([^<]*)<\/b><span>([^<]*)<\/span>/g)].map((m) => `${m[2]}〔${m[3]}〕${/walkon/.test(m[1]) ? '路人卡' : ''}`);
  const por = (out.match(/<div class="sz-npc"[^>]*>[\s\S]{0,300}?data-portrait="([^"]*)"/) || [])[1];
  const left = out.match(/§角色[^\n<]{0,50}/g);
  const fl = [...out.matchAll(/<b class="sz-pfn">([^<]*)<\/b>/g)].map((m) => m[1]).join('、');
  console.log(`${tag}｜卡 ${cards.length}：${cards.join('；')}｜立绘键 ${por ?? '—'}｜浮栏 ${fl}${left ? '｜残留 ' + left.join(' / ') : ''}`);
}
