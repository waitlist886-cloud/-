// 看流到某一处时展开以后的结构：node outline.mjs <卡> <回复> <截到第几个字,…|记录名,…> [depth=3]
// 用 parse5（rehype-raw 也是它）把过完正则的结果解析成树，印头几层的 标签.类 和子节点个数。
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const parse5 = require('parse5');
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const lib = await import('file:///' + ROOT + '/tools/dryrun/lib.mjs');
const [cardF, fx, cuts, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const DEPTH = Number(opt.depth || 3);
const card = lib.loadCard(cardF);
const full = lib.readText(fx);
const count = (n) => (n.childNodes || []).reduce((a, c) => a + (c.tagName ? 1 + count(c) : 0), 0);
const cls = (n) => { const a = (n.attrs || []).find((x) => x.name === 'class'); return a ? '.' + a.value.split(/\s+/).slice(0, 3).join('.') : ''; };
function show(n, d, pre) {
  const kids = (n.childNodes || []).filter((c) => c.tagName);
  kids.forEach((c, i) => {
    console.log(pre + `[${i}] ${c.tagName}${cls(c)}  (${count(c)})`);
    if (d < DEPTH) show(c, d + 1, pre + '    ');
  });
}
for (const c of cuts.split(',')) {
  let n = Number(c);
  if (!Number.isFinite(n)) { const i = full.indexOf('\n§' + c); n = i < 0 ? full.length : i + Number(opt.plus || 40); }
  const part = full.slice(0, n);
  const h = lib.applyRules(part, card.assistantRegexReplace || []);
  const doc = parse5.parseFragment(h);
  console.log(`\n=== 截到 ${n}（${c}），展开后 ${h.length} 字，元素 ${count(doc)} 个；末 60 字：${JSON.stringify(part.slice(-60))}`);
  show(doc, 1, '  ');
  if (opt.dump) fs.writeFileSync(path.join(opt.dump, `cut_${c}.html`), h);
}
