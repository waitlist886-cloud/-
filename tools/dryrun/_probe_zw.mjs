// 正文那一句落在推演折叠框（<details class="sz-hud">…</details>）里还是外头
import fs from 'node:fs';
import { CARD_FULL, loadCard, applyRules } from './lib.mjs';
const card = loadCard(process.argv[3] || CARD_FULL);
const out = applyRules(fs.readFileSync(process.argv[2], 'utf8'), card.assistantRegexReplace || []);
const k = out.indexOf(process.argv[4]), a = out.indexOf('<details class="sz-hud"'), b = out.indexOf('</details>', a);
console.log('句子位置', k, '推演框', a, '到', b, k > a && k < b ? '在推演框里头（坏）' : '在外头（好）');
const sec = out.match(/<div class="sz-sec"><span>([^<]*)<\/span>/); console.log('地点那一格', sec ? sec[1] : '没有');
