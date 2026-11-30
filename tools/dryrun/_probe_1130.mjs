// 11-30 复现：正文写在 §正文 同一行、底座写歪退成单行时的立绘（用法：node tools/dryrun/_probe_1130.mjs <回复.txt> [卡.json]）
import fs from 'node:fs';
import { CARD_FULL, loadCard, applyRules } from './lib.mjs';
const card = loadCard(process.argv[3] || CARD_FULL);
const out = applyRules(fs.readFileSync(process.argv[2], 'utf8'), card.assistantRegexReplace || []);
const i = out.indexOf('sz-page sz-prose'), j = out.indexOf('</details>');
console.log('正文页', i >= 0, '｜正文页在推演折叠框后头', i > j, '｜正文头四十字', i >= 0 ? out.slice(i, i + 300).replace(/<[^>]+>/g, '').slice(0, 60) : '');
const era = out.match(/class="sz-era ([^"]+)" data-y="([^"]*)"/); console.log('纪元记号', era ? era[1] + ' ' + era[2] : '没有');
console.log('莉安娜卡', /data-portrait="莉安娜"/.test(out));
