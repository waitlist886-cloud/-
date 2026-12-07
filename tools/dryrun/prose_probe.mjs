// 正文有没有被「推演」那个折叠框吞掉：把样本里 §正文 那一行（和它前后的行）换成各种写歪的写法，过一遍显示正则，
// 看手札页开没开、正文头一段落在手札页里还是折叠框里。
// 12-04 玩家（烤鹅）截图：一条回复只剩地名牌和页签，“点开展现全部，正文栏目被思考栏吞了”。
// 「正文开卷」那一条认到 §正文｜地点 这一行才把推演的折叠框收掉、开手札页；这一行没写、写歪了，后头的正文就全留在折叠框里。
// 用法：node tools/dryrun/prose_probe.mjs <回复.txt> <卡.json> [只跑这个标签]
import fs from 'node:fs';
import { loadCard, applyRules } from './lib.mjs';
const [fx, cardPath, only] = process.argv.slice(2);
const rules = loadCard(cardPath).assistantRegexReplace || [];
const src = fs.readFileSync(fx, 'utf8').replace(/\r/g, '').split('\n');
const iP = src.findIndex((l) => l.startsWith('§正文｜'));
const loc = src[iP].slice('§正文｜'.length);
const iT = src.findIndex((l, i) => i > iP && l.trim() && !l.startsWith('§'));   // 正文头一段
const first = src[iT].slice(0, 12);
const iD0 = src.findIndex((l) => l.startsWith('§推演｜'));
let iD1 = iD0; while (src[iD1 + 1] && src[iD1 + 1].startsWith('§推演｜')) iD1++;
const V = {
  '照骨架': (L) => L,
  '没写正文那一行': (L) => { L.splice(iP, 1); return L; },
  '只写了 §正文': (L) => { L[iP] = '§正文'; return L; },
  '§正文｜后头是空的': (L) => { L[iP] = '§正文｜'; return L; },
  '写成冒号': (L) => { L[iP] = '§正文：' + loc; return L; },
  '半角竖线': (L) => { L[iP] = '§正文|' + loc; return L; },
  '漏了 §': (L) => { L[iP] = '正文｜' + loc; return L; },
  '写成方括号': (L) => { L[iP] = '【正文】' + loc; return L; },
  '写成井号标题': (L) => { L[iP] = '## 正文｜' + loc; return L; },
  '名目写成叙事': (L) => { L[iP] = '§叙事｜' + loc; return L; },
  '名目写成手札': (L) => { L[iP] = '§手札｜' + loc; return L; },
  '加粗': (L) => { L[iP] = '**§正文｜' + loc + '**'; return L; },
  '前头有空格': (L) => { L[iP] = '  §正文｜' + loc; return L; },
  '正文跟地点写在一行（短）': (L) => { L[iP] = '§正文｜' + loc + ' ' + L[iT].slice(0, 30); return L; },
  '正文跟地点写在一行（长）': (L) => { L[iP] = '§正文｜' + loc + '。' + L[iT]; L.splice(iT, 1); return L; },
  '地点写了一百五十字': (L) => { L[iP] = '§正文｜' + (loc + '的门洞里头靠墙那一堆火旁边').repeat(8).slice(0, 150); return L; },
  '推演也没写、正文那一行也没写': (L) => { L.splice(iD0, iP - iD0 + 1); return L; },
  // 12-07 上一种一直是坏的：兜底要 §环境 后头紧跟着正文，可 §骰 就写在 §环境 下一行。底子里带 §骰 的才试得出来（越阶那一局、各模组的样本）
  '推演和正文那一行都没写、头一行是对话': (L) => { L.splice(iD0, iP - iD0 + 1, '§话｜路过的人｜平常｜喂，前头的。'); return L; },
  '推演和正文那一行都没写、骰后头空两行': (L) => { L.splice(iD0, iP - iD0 + 1, '', ''); return L; },
  '推演、正文那一行、骰都没写': (L) => { L.splice(iD0, iP - iD0 + 1); return L.filter((l) => !l.startsWith('§骰')); },
  '推演没写、正文那一行有': (L) => { L.splice(iD0, iD1 - iD0 + 1); return L; },
  '正文那一行写在推演前头': (L) => { const x = L.splice(iP, 1)[0]; L.splice(iD0, 0, x); return L; },
  '推演和正文之间空两行': (L) => { L.splice(iP, 0, '', ''); return L; },
  '推演包在代码围栏里': (L) => { L.splice(iD1 + 1, 0, '```'); L.splice(iD0, 0, '```'); return L; },
  '推演包在 details 里': (L) => { L.splice(iD1 + 1, 0, '</details>'); L.splice(iD0, 0, '<details><summary>推演</summary>'); return L; },
  '推演写成 <think> 包着': (L) => { L.splice(iD1 + 1, 0, '</think>'); L.splice(iD0, 0, '<think>'); return L; },
  '正文那一行写了两遍': (L) => { L.splice(iP, 0, L[iP]); return L; },
  '推演的行号写成两位数': (L) => { L.splice(iD1 + 1, 0, '§推演｜10｜补充｜无', '§推演｜11｜自检｜无'); return L; },
  '推演的栏名写得很长': (L) => { L[iD0 + 3] = L[iD0 + 3].replace(/^§推演｜(\d)｜[^｜]*｜/, '§推演｜$1｜在场人物各自的打算和底线｜'); return L; },
  '推演末尾多一行说明': (L) => { L.splice(iD1 + 1, 0, '（以上是本轮推演，下面进入正文。）'); return L; },
  '推演末尾多一行没写正文那一行': (L) => { L[iP] = '（以上是本轮推演，下面进入正文。）'; return L; },
};
let bad = 0;
for (const [tag, f] of Object.entries(V)) {
  if (only && tag !== only) continue;
  const out = applyRules(f(src.slice()).join('\n'), rules);
  const iPage = out.indexOf('<div class="sz-page sz-prose">');
  const iTxt = out.indexOf(first);
  const iTabs = out.indexOf('<nav class="sz-tabs">');
  const ok = iPage >= 0 && iTxt > iPage && (iTabs < 0 || iTxt < iTabs);
  const where = iPage < 0 ? '手札页没开' : iTxt < 0 ? '正文头一段找不到' : iTxt < iPage ? '正文在折叠框里' : '在手札页里';
  const sec = (out.match(/<div class="sz-sec"><span>([^<]*)<\/span>/) || [])[1];
  const left = (out.match(/§(?:正文|推演)[^\n<]{0,30}/g) || []).slice(0, 2).join(' / ');
  if (!ok) bad++;
  console.log(`${ok ? '好' : '坏'}｜${tag}｜${where}｜页头的地点：${sec === undefined ? '—' : JSON.stringify(sec.slice(0, 24))}${left ? '｜残留 ' + left : ''}`);
}
console.log('坏的', bad);
