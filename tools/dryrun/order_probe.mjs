// 记录段挪了位置以后各页还对不对：把回复里的某一类记录行整段挪到别处（模型常见的写乱：模组的行写到记忆后头、状态写到面板末尾、家业写到面板前头……），
// 套显示正则，跟原来的次序比三样：每一行的内容还在不在页上、在不在原来那一页、页上多没多出原样的 § 和竖线。
// 12-07 整体检查用的（「正文被推演框吞掉」「家业页吞掉正文」都是这一类：一个开页的记号换了地方，后头整段进了别的页）。
// 用法：node tools/dryrun/order_probe.mjs <卡.json> <回复.txt> [mods=模组.json,…] [only=第几种,…] [show=1 把挪了页的那几行印出来]
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { loadCard, applyRules, readText } from './lib.mjs';

const argv = process.argv.slice(2);
const opt = Object.fromEntries(argv.filter((a) => /^[a-z]+=/.test(a)).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const [cardF, replyF] = argv.filter((a) => !/^[a-z]+=/.test(a));
if (!cardF || !replyF) { console.log('用法：node tools/dryrun/order_probe.mjs <卡.json> <回复.txt> [mods=] [only=] [show=1]'); process.exit(1); }
let rules = loadCard(cardF).assistantRegexReplace || [];
for (const m of (opt.mods || '').split(',').filter(Boolean)) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
const src = readText(replyF).replace(/\r\n/g, '\n');
const L0 = src.split('\n');
const is = (re) => (l) => re.test(l);
const R = (names) => new RegExp('^§(?:' + names + ')[｜ ]');
// 挪法：把 pick 认到的行（连同夹在它们当中的空行）拿出来，放到 anchor 认到的头一行前头（before）或者末一行后头（after）；anchor 写 'end' 是文末，'start' 是文首
const MOVES = [
  ['模组的行写到记忆后头（文末）', R('MOD'), 'after', 'end'],
  ['模组的行写到见闻前头', R('MOD'), 'before', R('见闻')],
  ['模组的行写到同行那一段前头', R('MOD'), 'before', R('角色')],
  ['模组的行写到面板前头', R('MOD'), 'before', R('面板')],
  ['模组的行写到分支后头（正文末尾）', R('MOD'), 'after', R('分支')],
  ['模组的行写到正文那一行前头', R('MOD'), 'before', R('正文')],
  ['只有结算的行写到分支前头', /^§MOD｜结算｜/, 'before', R('分支')],
  ['只有演出的行写到正文那一行后头', /^§MOD｜演出｜/, 'after', R('正文')],
  ['只有时刻的行写到文末', /^§MOD｜时刻｜/, 'after', 'end'],
  ['只有千风原的行写到文末', /^§MOD｜千风原｜/, 'after', 'end'],
  ['只有相遇日记的行写到同行那一段后头', /^§MOD｜相遇日记｜/, 'after', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场')],
  ['状态写到面板那一段末尾', R('状态'), 'after', R('面板|装备|能力|伟业')],
  ['状态写到装备后头', R('状态'), 'after', R('装备')],
  ['状态写到文末', R('状态'), 'after', 'end'],
  ['家业写到面板前头', R('家业'), 'before', R('面板')],
  ['家业写到文末', R('家业'), 'after', 'end'],
  ['家业写到同行那一段后头', R('家业'), 'after', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场')],
  ['记忆写到见闻前头', R('记忆'), 'before', R('见闻')],
  ['记忆写到面板前头', R('记忆'), 'before', R('面板')],
  ['见闻写到同行那一段前头', R('见闻'), 'before', R('角色')],
  ['见闻写到文末', R('见闻'), 'after', 'end'],
  ['背包写到同行那一段后头', R('背包|物品'), 'after', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场')],
  ['背包写到面板前头', R('背包|物品'), 'before', R('面板')],
  ['同行那一段写到面板前头', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场'), 'before', R('面板')],
  ['同行那一段写到文末', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场'), 'after', 'end'],
  ['魔宠写到见闻后头', R('宠'), 'after', R('见闻')],
  ['装备和能力写到背包后头', R('装备|能力'), 'after', R('背包|物品')],
  ['伟业写到面板最前头', R('伟业'), 'before', R('面板')],
  ['检定写到分支后头', R('判'), 'after', R('分支')],
  ['招式和起手写到分支后头', R('技|起手|咏唱'), 'after', R('分支')],
  ['开饭那一行写到分支后头', R('膳'), 'after', R('分支')],
  ['推演写到正文后头（分支后）', R('推演'), 'after', R('分支')],
  ['推演写到文末', R('推演'), 'after', 'end'],
  ['骰写到文末', R('骰'), 'after', 'end'],
  ['骰写到底座前头', R('骰'), 'before', 'start'],
  ['分支写到文末', R('分支'), 'after', 'end'],
  ['面板那一段写到文末', R('面板|状态|装备|能力|伟业'), 'after', 'end'],
  // 模组的行后头（记忆前头）又跟着别的东西：扩展页里模组那几块后头不干净
  ['魔宠写到模组的行后头', R('宠'), 'after', R('MOD')],
  ['状态写到模组的行后头', R('状态'), 'after', R('MOD')],
  ['同行那一段写到模组的行后头', R('角色|角色签|角色行|角色细|角色念|角色话|宠|在场'), 'after', R('MOD')],
  ['检定写到模组的行后头', R('判'), 'after', R('MOD')],
  ['分支写到模组的行后头', R('分支'), 'after', R('MOD')],
  ['背包写到模组的行后头', R('背包|物品'), 'after', R('MOD')],
  ['装备和能力写到模组的行后头', R('装备|能力'), 'after', R('MOD')],
  ['模组的行后头多一段话', null, 'after', R('MOD'), '（以上是这一轮的结算和各处的动静，下一轮照旧。）'],
  ['模组的行后头多一行认不得的记录', null, 'after', R('MOD'), '§备注｜这一轮没有别的要记的'],
  ['模组的行后头多一行对话', null, 'after', R('MOD'), '§话｜艾莉娅·罗森塔尔｜认真｜走吧，钟声停了。'],
  ['模组的行当中夹一段话', null, 'after', /^§MOD｜结算｜/, '（结算到这里。）'],
  ['模组的行前头多一段话', null, 'before', R('MOD'), '（下面是各个模组的记录。）'],
];

function move(lines, pick, where, anchor, ins) {
  const idx = pick ? lines.map((l, i) => (pick.test(l) ? i : -1)).filter((i) => i >= 0) : [];
  if (pick && !idx.length) return null;
  const take = new Set(idx);
  const moved = pick ? idx.map((i) => lines[i]) : [ins];
  const rest = lines.filter((_, i) => !take.has(i));
  let at;
  if (anchor === 'end') at = rest.length; else if (anchor === 'start') at = 0;
  else {
    const hit = rest.map((l, i) => (anchor.test(l) ? i : -1)).filter((i) => i >= 0);
    if (!hit.length) return null;
    at = where === 'before' ? hit[0] : hit[hit.length - 1] + 1;
  }
  const out = rest.slice(0, at).concat(moved, rest.slice(at));
  return out.join('\n') === lines.join('\n') ? null : out;
}

// 每一行挑一个探子：这一行里最长的一截不带标点的字。页上找它在哪一页
const PUNCT = /[｜|、，。；：！？（）()〔〕【】《》“”"'·→←\s/\\\-+×%]/;
function probes(lines) {
  const out = [];
  const seen = new Set();
  lines.forEach((l, i) => {
    const m = /^§([^｜\n]{1,8})｜(.*)$/.exec(l);
    if (!m) return;
    // 全文里只出现一回的才当探子（同一截字别处也有的话，换了次序以后找到的是别处那一回，会报假的“换了页”）
    const p = m[2].split(PUNCT).filter((x) => x.length >= 4 && src.split(x).length === 2).sort((a, b) => b.length - a.length)[0];
    if (!p || seen.has(p)) return;
    seen.add(p);
    out.push({ line: i + 1, name: m[1], p, src: l });
  });
  return out;
}
// 一段字落在哪一页：装了 parse5 的照浏览器解析 HTML 的规矩认（最近的那一层页：某一页的 section、手札页、推演的折叠框）；
// 没装的照字符串位置认（前头最近的一个开页记号）——页被整个拖进别的页里时照位置认看不出来，所以最好装上：
//   在随便哪个目录 npm install parse5，跑的时候 NODE_PATH=<那个目录>/node_modules
let parse5 = null;
try { parse5 = createRequire(import.meta.url)('parse5'); } catch { console.log('（没找到 parse5，照字符串位置认页；页套页的情形查不出来）'); }
const PAGE = /<section class="sz-page sz-pane (p-[a-z]+)"|<div class="sz-page (sz-prose)"|<details class="(sz-hud)"|<div class="sz-tabs/g;
function pageOf(html, at) {
  let last = '页外';
  PAGE.lastIndex = 0;
  let m;
  while ((m = PAGE.exec(html)) && m.index < at) last = m[1] || m[2] || m[3] || '页签后';
  return last;
}
const cls = (n) => ((n.attrs || []).find((a) => a.name === 'class') || {}).value || '';
const pageId = (n) => { const c = ' ' + cls(n) + ' '; const m = / (p-[a-z]+) /.exec(c); return c.includes(' sz-pane ') && m ? m[1] : c.includes(' sz-prose ') ? 'sz-prose' : c.includes(' sz-hud ') ? 'sz-hud' : ''; };
// 返回 { at: {探子: 页}, nested: [套在别的页里的页], opts: 分支落在哪几页, chain: {页: 它外头一层一层是什么} }
// chain 拿来跟原来的次序比：页的先后换了不要紧（页是照页签切的），可哪一页外头的那几层变了，就是它被拖到了别处（12-07 千风原那一回：
//   帖子后头多一段话，记忆页整页被拖到正文后头，每一行都还在记忆页里、分支也还在手札页，照前两样看不出来）
function where(html, ps) {
  const at = Object.fromEntries(ps.map((x) => [x.p, '没了']));
  if (!parse5) { for (const x of ps) { const i = html.indexOf(x.p); if (i >= 0) at[x.p] = pageOf(html, i); } return { at, nested: [], opts: [], chain: {} }; }
  const left = new Set(ps.map((x) => x.p));
  const nested = [], opts = new Set(), chain = {};
  const walk = (n, page, path) => {
    let pg = page;
    if (n.tagName) {
      const id = pageId(n);
      if (id) { if (page !== '页外' && page !== 'sz-hud') nested.push(id + ' 套在 ' + page + ' 里'); pg = id; if (!(id in chain)) chain[id] = path; }
      if (n.tagName === 'li' && (n.attrs || []).some((a) => a.name === 'data-action')) opts.add(pg);
      for (const a of n.attrs || []) if (a.value && a.value.length >= 4) for (const p of left) if (a.value.includes(p)) { at[p] = pg; left.delete(p); }
    } else if (n.nodeName === '#text' && n.value.length >= 4) {
      for (const p of left) if (n.value.includes(p)) { at[p] = pg; left.delete(p); }
    }
    const sub = n.tagName ? path + '>' + n.tagName + (cls(n) ? '.' + cls(n).split(' ').slice(0, 2).join('.') : '') : path;
    for (const c of n.childNodes || []) walk(c, pg, sub);
    if (n.content) walk(n.content, pg, sub);
  };
  walk(parse5.parseFragment(html.replace(/<style[\s\S]*?<\/style>/g, '')), '页外', '');
  // 跨了几个标签的探子（照节点找不到的）退回照字符串位置认
  for (const p of left) { const i = html.indexOf(p); if (i >= 0) at[p] = pageOf(html, i) + '?'; }
  return { at, nested, opts: [...opts], chain };
}
const text = (h) => h.replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
const leak = (h) => (text(h).match(/§|｜/g) || []).length;

const html0 = applyRules(src, rules);
const P = probes(L0);
const W0 = where(html0, P);
const base = W0.at;
const leak0 = leak(html0);
const lost0 = P.filter((x) => base[x.p] === '没了');
console.log('原来的次序：探子', P.length, '个，页上找不到的', lost0.length, '（这些不比）；原样记号', leak0, '；分支在', W0.opts.join('、') || '—', W0.nested.length ? '；页套页 ' + W0.nested.join('；') : '');
const ONLY = opt.only ? new Set(opt.only.split(',').map(Number)) : null;
let bad = 0, ran = 0;
MOVES.forEach(([label, pick, wh, anchor, ins], k) => {
  if (ONLY && !ONLY.has(k + 1)) return;
  const lines = move(L0, pick, wh, anchor, ins);
  if (!lines) return;
  ran++;
  const h = applyRules(lines.join('\n'), rules);
  const W = where(h, P);
  const w = W.at;
  const gone = [], moved = [];
  for (const x of P) {
    if (base[x.p] === '没了') continue;
    if (w[x.p] === '没了') gone.push(x); else if (w[x.p] !== base[x.p]) moved.push(x);
  }
  const lk = leak(h) - leak0;
  // 挪的就是这几行自己：它们换了页不算毛病（比如模组的行本来就该挪走），只看别的行
  const self = (x) => (pick ? pick.test(x.src) : false);
  const goneO = gone.filter((x) => !self(x)), movedO = moved.filter((x) => !self(x)), goneS = gone.filter(self), movedS = moved.filter(self);
  // 分支不在手札页上了（落进别的页里，主页上看不见选项）单算一样
  const optBad = W0.opts.includes('sz-prose') && !W.opts.includes('sz-prose');
  // 哪一页外头的那几层跟原来不一样了（被拖到了别处）
  const dragged = Object.keys(W.chain).filter((id) => id in W0.chain && W.chain[id] !== W0.chain[id]);
  const ok = !goneO.length && !movedO.length && !goneS.length && lk <= 0 && !W.nested.length && !optBad && !dragged.length;
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + String(k + 1).padStart(2) + ' ' + label + (ok ? '' : '｜别的行：没了 ' + goneO.length + '、换了页 ' + movedO.length + '｜挪的这几行：没了 ' + goneS.length + '、换了页 ' + movedS.length + '｜原样记号 ' + (lk > 0 ? '+' + lk : lk)
    + (W.nested.length ? '｜★页套页：' + W.nested.slice(0, 3).join('；') : '') + (dragged.length ? '｜★页被拖到了别处：' + dragged.join('、') : '') + (optBad ? '｜★分支不在手札页上（在 ' + (W.opts.join('、') || '哪也不在') + '）' : '')) + (ok && movedS.length ? '（挪的这几行自己换了页 ' + movedS.length + '）' : ''));
  if (!ok || opt.show) {
    const pr = (tag, xs) => xs.slice(0, Number(opt.show) > 1 ? 40 : 4).forEach((x) => console.log('       ' + tag, x.src.slice(0, 46), '｜' + base[x.p] + ' → ' + w[x.p]));
    pr('没了', goneO); pr('换页', movedO); pr('自己没了', goneS); if (opt.show) pr('自己换页', movedS);
    if (opt.show) for (const id of dragged) console.log('       拖走', id, '｜' + W0.chain[id].slice(-90) + ' → ' + W.chain[id].slice(-90));
  }
});
console.log('试了', ran, '种挪法，坏的', bad);
