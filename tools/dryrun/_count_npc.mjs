// 数同行页出了几张角色卡、浮栏有谁（11-30 查琥珀并进埃莉诺卡里那一回写的）。用法：node tools/dryrun/_count_npc.mjs <回复.txt> [卡.json]
import fs from 'node:fs';
import { CARD_FULL, loadCard, applyRules } from './lib.mjs';
const card = loadCard(process.argv[3] || CARD_FULL);
const out = applyRules(fs.readFileSync(process.argv[2], 'utf8'), card.assistantRegexReplace || []);
const names = [...out.matchAll(/<div class="sz-npc-name"><b>([^<]*)<\/b><span>([^<]*)<\/span>/g)].map((m) => m[1] + '｜' + m[2]);
console.log('卡片', names.length); for (const n of names) console.log('  ', n);
const left = out.match(/§角色｜[^\n<]{0,60}/g); console.log('残留', left || 0);
const fl = [...out.matchAll(/class="sz-pf[^"]*"[^>]*data-n="([^"]*)"/g)].map((m) => m[1]); console.log('浮栏', fl.join('、'));
