// 队友浮栏那三条（血、蓝、架势）取没取到数：过一遍卡的显示正则，印每一位的 data-hp 和三条的值、动作和增益减益。
// 12-04 玩家截图：路西艾拉的浮栏只剩名字和小标，三条没了（规则只认 “HP a/b MP a/b SP a/b 架势 a/b” 这一种写法，认不出就整排藏起来）。
// 用法：node tools/dryrun/pf_bars.mjs <回复.txt> [卡.json] [写歪.json]
//   写歪.json：{"换哪一位": "名字开头", "写法": {"标签": "§角色行｜状态｜……", …}}，把这一位的状态行换成各种写法逐个试；写法的值是 null 就是把那一行拿掉
import fs from 'node:fs';
import { CARD_FULL, loadCard, applyRules } from './lib.mjs';
const [fx, cardPath, varPath] = process.argv.slice(2);
const card = loadCard(cardPath || CARD_FULL);
const rules = card.assistantRegexReplace || [];
const src = fs.readFileSync(fx, 'utf8').replace(/\r/g, '');
function probe(text) {
  const out = applyRules(text, rules);
  const rows = [];
  for (const m of out.matchAll(/<label class="sz-pfc"[^>]*>[\s\S]*?(?=<label class="sz-pfc"|<\/div><\/div>)/g)) {
    const s = m[0];
    const name = (s.match(/<b class="sz-pfn">([^<]*)<\/b>/) || [])[1];
    const hp = (s.match(/class="sz-pfb" data-hp="([^"]*)"/) || [])[1];
    const bars = [...s.matchAll(/<i class="(hp|mp|st)" style="--v:([^;]*);--m:([^"]*)"/g)].map((b) => `${b[1]} ${b[2]}/${b[3]}`).join(' ');
    const act = (s.match(/<i class="a" data-v="([^"]*)"/) || [])[1];
    const ups = [...s.matchAll(/<i class="u" data-v="([^"]*)"/g)].map((b) => b[1]).join('、');
    const card2 = (s.match(/<span class="k-rs">([\s\S]*?)<\/span><\/span>/) || [])[1] || '';
    const nums = [...card2.matchAll(/<b>([^<]*)<\/b><em>([^<]*)<\/em>/g)].map((b) => b[1] + ' ' + b[2]).join('｜');
    rows.push(`${name}｜三条 ${hp === '' || hp == null ? '没有' : bars}｜动作 ${act || '—'}｜增益 ${ups || '—'}｜小卡里的数 ${nums || '没有'}`);
  }
  const left = (out.match(/§(?:浮|角色)[^\n<]{0,40}/g) || []).length;
  return { rows, left };
}
if (!varPath) {
  const r = probe(src);
  for (const x of r.rows) console.log(x);
  console.log('残留的 §浮／§角色 行', r.left);
} else {
  const v = JSON.parse(fs.readFileSync(varPath, 'utf8'));
  const who = v['换哪一位'];
  const lines = src.split('\n');
  const i0 = lines.findIndex((l) => l.startsWith('§角色｜' + who));
  let i1 = lines.findIndex((l, i) => i > i0 && l.startsWith('§角色行｜状态｜'));
  if (i0 < 0 || i1 < 0) { console.log('样本里找不到', who, '或者他的状态行'); process.exit(1); }
  console.log('原来的｜', lines[i1]);
  let bad = 0;
  for (const [tag, line] of Object.entries(v['写法'])) {
    const L = lines.slice();
    if (line === null) L.splice(i1, 1); else L[i1] = line;
    const r = probe(L.join('\n'));
    const row = r.rows.find((x) => x.startsWith(who)) || '浮栏里没有这一位';
    const ok = !/三条 没有/.test(row) && row !== '浮栏里没有这一位';
    const want = v['该没有的'] && v['该没有的'].includes(tag);
    if (ok === !!want) bad++;
    console.log(`${ok ? '出' : '没'}${want ? '（本来就该没有）' : ''}｜${tag}｜${row.slice(0, 200)}${r.left ? '｜残留 ' + r.left : ''}`);
  }
  console.log('跟预期不一样的', bad);
}
