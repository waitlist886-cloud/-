// 流式写到一半的样子：把一条回复从头截到每一行的行尾、和每一行当中的几处，各套一遍显示正则，看三样：
//   一，写到一半时出来过、写完反而没了的东西（群里 12-07：“成型之前是好的，全部输出就崩了”，检定面板就是这样：只写到头一颗骰时认得出，后半截写出来反而落成一行字）；
//   二，写到一半时页上露出来的原样的 § 和竖线最多有几处、在哪一行（正在写的那一行露一下不算毛病，露了一整段的才是）；
//   三，哪一步套得慢（一条正则回溯炸了的话，流式的时候每来一截就卡一下）。
// 用法：node tools/dryrun/stream_probe.mjs <卡.json> <回复.txt…> [mods=模组.json,…] [mid=每行当中截几处，默认 2] [show=1 每一步都印]
import fs from 'node:fs';
import path from 'node:path';
import { loadCard, applyRules, readText } from './lib.mjs';

const argv = process.argv.slice(2);
const opt = Object.fromEntries(argv.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, ...files] = argv.filter((a) => !/^[a-z]+=/.test(a));
if (!cardF || !files.length) { console.log('用法：node tools/dryrun/stream_probe.mjs <卡.json> <回复.txt…> [mods=] [mid=2] [show=1]'); process.exit(1); }
let rules = loadCard(cardF).assistantRegexReplace || [];
for (const m of (opt.mods || '').split(',').filter(Boolean)) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
const MID = Number(opt.mid ?? 2);
// 数这些：一样东西一个类名（本体的和六个模组的）
const WATCH = ['sz-page', 'sz-say', 'sz-waza', 'sz-rite', 'sz-judge', 'sz-meal', 'sz-res', 'sz-buff', 'sz-six', 'sz-atk', 'sz-seal', 'sz-lv', 'sz-idc', 'sz-sl', 'sz-ab', 'sz-cell', 'sz-npc', 'sz-npc-st', 'sz-bond', 'sz-foe', 'sz-enc',
  'sz-pet', 'sz-mm', 'sz-pfc', 'sz-dice', 'js-box', 'js-gear', 'qf-post', 'yc-box', 'sk-box', 'sk-led', 'jd-book', 'sz-map', 'es-card'];
const text = (h) => h.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const leak = (h) => (text(h).match(/§|｜/g) || []).length;
const count = (h) => { const c = {}; for (const k of WATCH) c[k] = (h.match(new RegExp('class="(?:[^"]* )?' + k + '(?: [^"]*)?"', 'g')) || []).length; return c; };

let badAll = 0;
for (const f of files) {
  const src = readText(f).replace(/\r\n/g, '\n');
  const lines = src.split('\n');
  const cuts = [];
  let pos = 0;
  lines.forEach((l, i) => {
    for (let k = 1; k <= MID; k++) { const at = Math.floor(l.length * k / (MID + 1)); if (at > 0 && at < l.length) cuts.push({ at: pos + at, line: i + 1, mid: true }); }
    cuts.push({ at: pos + l.length, line: i + 1, mid: false });
    pos += l.length + 1;
  });
  const fin = count(applyRules(src, rules));
  const peak = {}, peakAt = {};
  let maxLeak = 0, maxLeakAt = null, slow = 0, slowAt = null, steps = 0;
  const lost = [];      // 整行写完的那一步有、写完全文反而少了的
  for (const c of cuts) {
    const part = src.slice(0, c.at);
    const t0 = Date.now();
    const h = applyRules(part, rules);
    const ms = Date.now() - t0; steps++;
    if (ms > slow) { slow = ms; slowAt = c; }
    const lk = leak(h);
    // 正在写的那一行露出来的不算：只数行尾那一步的
    if (!c.mid && lk > maxLeak) { maxLeak = lk; maxLeakAt = c; }
    const n = count(h);
    for (const k of WATCH) if (n[k] > (peak[k] || 0)) { peak[k] = n[k]; peakAt[k] = c; }
    if (opt.show) console.log(String(c.line).padStart(4), c.mid ? '当中' : '行尾', '露', lk, ms + 'ms', WATCH.filter((k) => n[k]).map((k) => k + n[k]).join(' '));
  }
  const worse = WATCH.filter((k) => (peak[k] || 0) > fin[k]);
  console.log('——', path.basename(path.dirname(f)) + '/' + path.basename(f), '｜截了', steps, '处｜最慢', slow + 'ms（第 ' + (slowAt?.line ?? '-') + ' 行）｜行尾那一步露原样记号最多', maxLeak, maxLeakAt ? '（第 ' + maxLeakAt.line + ' 行：' + lines[maxLeakAt.line - 1].slice(0, 40) + '）' : '');
  for (const k of worse) { badAll++; console.log('    ★ 写到一半时有、写完反而少了：', k, '最多', peak[k], '（写到第 ' + peakAt[k].line + ' 行' + (peakAt[k].mid ? '当中' : '行尾') + '：' + lines[peakAt[k].line - 1].slice(0, 50) + '），写完', fin[k]); }
}
console.log('写完反而少了的', badAll, '处');
