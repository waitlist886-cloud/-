// 记录行逐栏写歪：把回复里每一种记录行（照 名目、子名目、栏数 去重）的每一栏写长、写空，行尾少一栏、多一栏、竖线后头带空格，
// 套卡里的显示正则，看三样：加进去的字还在不在（整行或那一栏被悄悄吃掉）、页上有没有多出原样的 § 和竖线、各种元素的个数变没变（落到兜底的一行字上）。
// 12-07 群里连着三处（增益栏、背包、检定）都是“模型写长了、少写一栏，规则认得太严，整行不出”，照这个把所有记录行过一遍。
// 用法：node tools/dryrun/fuzz_cells.mjs <卡.json> <报告.json> <回复.txt…> [only=名目,名目] [mods=模组.json,…（接在本体后头）] [lens=20,100]
//   出：报告.json（每一种行、每一种写法的结果），屏幕上只印有问题的，照行的种类归在一起。
//   记号：没＝整行被吃掉了（没动过的那几栏也不在页上了）；丢＝加进去的字没了；漏＝页上多出 § 或竖线；变＝元素个数变了（后头列变了哪几种类）；慢＝套一遍过 400 毫秒。
import fs from 'node:fs';
import path from 'node:path';
import { loadCard, applyRules, readText } from './lib.mjs';

const argv = process.argv.slice(2);
const opt = Object.fromEntries(argv.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, reportF, ...files] = argv.filter((a) => !/^[a-z]+=/.test(a));
if (!cardF || !reportF || !files.length) { console.log('用法：node tools/dryrun/fuzz_cells.mjs <卡.json> <报告.json> <回复.txt…> [only=] [mods=] [lens=]'); process.exit(1); }
let rules = loadCard(cardF).assistantRegexReplace || [];
for (const m of (opt.mods || '').split(',').filter(Boolean)) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
const ONLY = opt.only ? new Set(opt.only.split(',')) : null;
const LENS = (opt.lens || '20,100').split(',').map(Number);
// 头一栏是子名目的几种记录：那一栏不动
const SUB = new Set(['面板', '角色行', '角色细', '见闻', '记忆', '伟业', '能力', '物品', '装备', '家业', '背包', 'MOD', '推演', '战况', '敌情', '功能']);
const T1 = '㐀㐁', T2 = '㐂㐃';
const FILL = '，这一栏比平常多写了几句话，为的是看它写长了以后还认不认得出来';
const filler = (n) => { let s = ''; while (s.length < n) s += FILL; return s.slice(0, n); };

const text = (h) => h.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const leakCount = (h) => (text(h).match(/§|｜/g) || []).length;
function sig(h) {
  const c = new Map();
  for (const m of h.matchAll(/class="([^"]*)"/g)) for (const k of m[1].split(/\s+/)) if (k) c.set(k, (c.get(k) || 0) + 1);
  return c;
}
function sigDiff(a, b) {
  const out = [];
  for (const k of new Set([...a.keys(), ...b.keys()])) { const d = (b.get(k) || 0) - (a.get(k) || 0); if (d) out.push(k + (d > 0 ? '+' : '') + d); }
  return out;
}

const seen = new Set();
const report = [];
let runs = 0;
const t00 = Date.now();
for (const f of files) {
  const src = readText(f).replace(/\r\n/g, '\n');
  const lines = src.split('\n');
  const html0 = applyRules(src, rules);
  const leak0 = leakCount(html0), sig0 = sig(html0);
  for (let li = 0; li < lines.length; li++) {
    const m = /^§([^｜\n]{1,8})｜(.*)$/.exec(lines[li]);
    if (!m) continue;
    const name = m[1];
    if (ONLY && !ONLY.has(name)) continue;
    const cells = m[2].split('｜');
    const sub = SUB.has(name) ? cells[0] : '';
    const key = name + (sub ? '｜' + sub : '') + ' #' + cells.length;
    if (seen.has(key)) continue;
    seen.add(key);
    const first = SUB.has(name) ? 1 : 0;
    const muts = [];
    for (let ci = first; ci < cells.length; ci++) {
      for (const n of LENS) muts.push({ k: '长' + n + '@' + (ci + 1), tok: true, cells: cells.map((c, j) => j === ci ? c + T1 + filler(n) + T2 : c) });
      if (cells[ci] !== '') muts.push({ k: '空@' + (ci + 1), cells: cells.map((c, j) => j === ci ? '' : c) });
    }
    if (cells.length - first >= 2) muts.push({ k: '少末栏', cells: cells.slice(0, -1) });
    muts.push({ k: '多一栏', tok: true, cells: cells.concat([T1 + '多出来的一栏' + T2]) });
    muts.push({ k: '竖线后带空格', sep: '｜ ', cells });
    const rows = [];
    // 探子：这一行里没动过的、最长的一栏。写歪以前页上有它、写歪以后没了，就是整行被吃掉了（不是落成一行朴素的字）
    const probeOf = (mu) => {
      let best = '';
      mu.cells.forEach((c, j) => { if (c === cells[j] && c.length > best.length && c.length >= 3 && j >= first) best = c; });
      const p = best.replace(/^\s+|\s+$/g, '').split(/[｜|、，。；：（）()〔〕·→←\s]/).sort((x, y) => y.length - x.length)[0] || '';
      return p.length >= 3 && html0.includes(p) ? p : '';
    };
    for (const mu of muts) {
      const line = '§' + name + (mu.sep || '｜') + mu.cells.join(mu.sep || '｜');
      const src2 = lines.map((l, j) => j === li ? line : l).join('\n');
      const t0 = Date.now();
      const h = applyRules(src2, rules);
      const ms = Date.now() - t0;
      runs++;
      const flags = [];
      if (mu.tok && !h.includes(T2)) flags.push(h.includes(T1) ? '丢尾' : '丢');
      const pr = probeOf(mu);
      if (pr && !h.includes(pr)) flags.push('没');
      const lk = leakCount(h) - leak0;
      if (lk > 0) flags.push('漏' + lk);
      const sd = sigDiff(sig0, sig(h));
      if (sd.length) flags.push('变(' + sd.slice(0, 5).join(' ') + (sd.length > 5 ? ' …' + sd.length : '') + ')');
      if (ms > 400) flags.push('慢' + ms);
      rows.push({ k: mu.k, flags });
    }
    report.push({ file: path.basename(f), line: li + 1, key, sample: lines[li].slice(0, 120), rows });
  }
}
fs.writeFileSync(reportF, JSON.stringify(report, null, 1));
let bad = 0;
for (const r of report) {
  const b = r.rows.filter((x) => x.flags.length);
  if (!b.length) continue;
  bad++;
  // 同一种毛病的几种写法并在一起
  const by = new Map();
  for (const x of b) { const k = x.flags.join(' '); if (!by.has(k)) by.set(k, []); by.get(k).push(x.k); }
  console.log(r.key + '   〔' + r.file + ':' + r.line + '〕 ' + r.sample.slice(0, 70));
  for (const [k, v] of by) console.log('    ' + v.join(' ') + ' → ' + k);
}
console.log('行的种类', report.length, '；有问题的', bad, '；一共套了', runs, '回，', Math.round((Date.now() - t00) / 1000), '秒');
