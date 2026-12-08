// node stream_check.mjs <旧卡> <新卡> <样本单.txt> [mid=9 状态栏那一段每行再在行内第几个字截一刀] [only=子串] [shard=k/n 只跑第 k 份（从 0 起），几份并着跑]
// 逐行截断模拟流式，把新旧两张卡每一刀的输出解析成树再比（parse5，平台也是它）。
// 参照是“旧规则照同一段原文会展开成什么”：
//   两张卡在「预载藏起来」以前的规则逐条一样（先核），这一刀的原文先过这一截，得到“到闸门口的字”；
//   - 闸认上了（没写完，状态栏收着）：新卡的树里正好一行 写入，拿掉它以后 ＝ 旧规则把“到闸门口的字去掉状态栏那一段”展开、再拿掉地图页；
//   - 闸没认上、§记忆 也还没冒头（正文那一段，或者写歪了不收的）：新卡的树 ＝ 旧卡的树拿掉地图页；
//   - §记忆 冒头以后：新旧逐字一样。
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const parse5 = require('parse5');
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const lib = await import('file:///' + ROOT + '/tools/dryrun/lib.mjs');
const [a, b, listF, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((x) => { const i = x.indexOf('='); return [x.slice(0, i), x.slice(i + 1)]; }));
const MID = Number(opt.mid || 9);
const [SK, SN] = (opt.shard || '0/1').split('/').map(Number);
const A = lib.loadCard(a).assistantRegexReplace, B = lib.loadCard(b).assistantRegexReplace;
const PRE = '/^§预载｜[^\\n]*\\n?/gm';
const jA = A.findIndex((r) => r.regex === PRE), jP = B.findIndex((r) => r.regex === PRE);
const jB = B.findIndex((r) => r.regex.startsWith('/^(?![\\s\\S]*\\n§(?:记忆｜|预载))') && r.replaceString.includes('§写入｜'));
if (jA < 0 || jB < 0 || jP !== jB + 1 || jA !== jB) { console.log('两张卡的规则对不上：旧卡预载藏起来在', jA, '新卡闸在', jB, '预载藏起来在', jP); process.exit(2); }
for (let i = 0; i < jA; i++) if (A[i].regex !== B[i].regex || A[i].replaceString !== B[i].replaceString) { console.log('闸门口以前的规则第', i, '条不一样'); process.exit(2); }
const A0 = A.slice(0, jA), A1 = A.slice(jA), B1 = B.slice(jB);
const gm = B[jB].regex.match(/^\/([\s\S]*)\/([a-z]*)$/);
const GATE = new RegExp(gm[1], gm[2]);
const strip = (s) => s.replace(/<link[^>]*>/g, '');
const hasCls = (n, c) => (n.attrs || []).some((x) => x.name === 'class' && (' ' + x.value + ' ').includes(' ' + c + ' '));
const attr = (n, k) => ((n.attrs || []).find((x) => x.name === k) || {}).value;
function prune(n, pred) { if (!n.childNodes) return 0; let k = 0; n.childNodes = n.childNodes.filter((c) => { if (c.tagName && pred(c)) { k++; return false; } return true; }); for (const c of n.childNodes) k += prune(c, pred); return k; }
const norm = (html, { map = false, wr = false } = {}) => {
  const d = parse5.parseFragment(html);
  const nMap = map ? prune(d, (c) => c.tagName === 'section' && hasCls(c, 'p-map')) : 0;
  const nWr = wr ? prune(d, (c) => c.tagName === 'div' && hasCls(c, 'sz-row') && attr(c, 'data-k') === '写入') : 0;
  return { s: parse5.serialize(d), nMap, nWr };
};
const all = fs.readFileSync(listF, 'utf8').split('\n').filter((f) => f && !/_全文/.test(f) && (!opt.only || f.includes(opt.only)));
const files = all.filter((_, i) => i % SN === SK);
const HEADRX = /\n§(?:战斗|敌情|战况|首领|史诗势|史诗况|史诗|面板)｜/;
let total = 0, bad = 0, gatedCuts = 0, nGate = 0, liveCuts = 0, doneCuts = 0, emptyName = 0; const notes = []; const perFile = [];
const firstDiff = (x, y) => { let k = 0; while (k < x.length && x[k] === y[k]) k++; return k; };
for (const f of files) {
  const full = lib.readText(ROOT + '/' + f);
  if (/^\s*§功能｜/.test(full) || !/(^|\n)§底座｜/.test(full.slice(0, 4000))) continue;
  const mH = HEADRX.exec(full); const p0 = mH ? mH.index : -1;     // 原文里头一回出现状态栏头一行的地方：从这里起每行多截一刀
  const cuts = new Set();
  let i = 0;
  while (true) { const j = full.indexOf('\n', i); if (j < 0) break; cuts.add(j); if (p0 >= 0 && j >= p0 && j + 1 + MID < full.length) cuts.add(j + 1 + MID); i = j + 1; }
  cuts.add(full.length);
  let fileBad = 0, fileGate = 0;
  const note = (c, what, x, y) => { fileBad++; if (fileBad <= 2) { const k = firstDiff(x, y); notes.push(`!! ${f} 截到 ${c}：${what}，从第 ${k} 字起\n   该：${JSON.stringify(x.slice(Math.max(0, k - 70), k + 110))}\n   出：${JSON.stringify(y.slice(Math.max(0, k - 70), k + 110))}`); } };
  for (const c of [...cuts].sort((x, y) => x - y)) {
    const part = full.slice(0, c);
    const mid = lib.applyRules(part, A0);
    const n = strip(lib.applyRules(mid, B1));
    total++;
    if (/\n§记忆｜/.test(mid)) { doneCuts++; const o = strip(lib.applyRules(mid, A1)); if (o !== n) note(c, '写到记忆以后新旧不一样', o, n); continue; }
    if (GATE.test(mid)) {
      fileGate++;
      const want = norm(strip(lib.applyRules(mid.replace(GATE, '$1$2'), A1)), { map: true }).s;
      const x = norm(n, { wr: true });
      if (x.nWr !== 1) note(c, `写入那一行出了 ${x.nWr} 回`, want, x.s);
      else if (x.s !== want) note(c, '状态栏收着的那一段，跟“旧规则展开去掉状态栏的原文”不一样', want, x.s);
      else if (/§写入|写入｜/.test(x.s)) note(c, '露出了记录的原字', want, x.s);     // 别的记录名不用另查：跟参照逐字一样，参照里没有状态栏那一段
      if (/data-k="写入"><b>写入<\/b><span><\/span>/.test(n)) emptyName++;
    } else {
      liveCuts++;
      const x = norm(strip(lib.applyRules(mid, A1)), { map: true }).s, y = norm(n).s;
      if (x !== y) note(c, '没收着的那一段，新卡跟“旧卡拿掉地图页”不一样', x, y);
    }
  }
  bad += fileBad; gatedCuts += fileGate; if (fileGate) nGate++;
  perFile.push(`${fileBad ? '!!' : 'ok'}\t${cuts.size}\t${fileGate}\t${f}`);
}
console.log(`样本 ${files.length} 份，一共 ${total} 刀：没收着的 ${liveCuts}，状态栏收着的 ${gatedCuts}（${nGate} 份里有），写到记忆以后 ${doneCuts}；写入那一行没带名目的 ${emptyName} 刀；不对的 ${bad} 刀`);
for (const s of notes.slice(0, 24)) console.log(s);
if (opt.list) for (const s of perFile) console.log(s);
