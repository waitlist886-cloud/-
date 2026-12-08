// node peek.mjs <卡> <回复> <截到第几个字|p0|p0+N> [from=规则下标 to=规则下标 印这一段规则前后的原文] [grep=正则 只印带这个的行] [raw=1 印截出来的原文末尾]
// 看一刀下去展开成什么：印顶层结构（每个顶层元素的标签、类、里头几个节点、头 60 个字）。
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const parse5 = require('parse5');
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const lib = await import('file:///' + ROOT + '/tools/dryrun/lib.mjs');
const [cardF, f, cutS, ...rest] = process.argv.slice(2);
const opt = Object.fromEntries(rest.map((x) => { const i = x.indexOf('='); return [x.slice(0, i), x.slice(i + 1)]; }));
const R = lib.loadCard(cardF).assistantRegexReplace;
const full = lib.readText(f.includes(':') ? f : ROOT + '/' + f);
const HEADRX = /\n§(?:战斗|敌情|战况|首领|史诗势|史诗况|史诗|面板)｜/g;
const mZ = full.match(/\n§正文｜[^\n]*\n/);
let p0 = -1; if (mZ) { HEADRX.lastIndex = mZ.index + mZ[0].length - 1; const m = HEADRX.exec(full); if (m) p0 = m.index; } else { const m = HEADRX.exec(full); if (m) p0 = m.index; }
const cut = /^p0/.test(cutS) ? p0 + 1 + Number(cutS.slice(2) || 0) : Number(cutS);
const part = full.slice(0, cut);
console.log('全文', full.length, '字，状态栏头一行在', p0, '，截到', cut);
if (opt.raw) console.log('原文末尾：', JSON.stringify(part.slice(-Number(opt.raw))));
const html = lib.applyRules(part, R).replace(/<link[^>]*>/g, '');
const d = parse5.parseFragment(html);
const cls = (n) => ((n.attrs || []).find((x) => x.name === 'class') || {}).value || '';
const count = (n) => (n.childNodes || []).reduce((a, c) => a + (c.tagName ? 1 + count(c) : 0), 0);
const text = (n) => n.nodeName === '#text' ? n.value : (n.childNodes || []).map(text).join('');
const show = (n, depth, max) => {
  for (const c of n.childNodes || []) {
    if (!c.tagName) { const t = c.value.trim(); if (t) console.log('  '.repeat(depth) + '#text ' + JSON.stringify(t.slice(0, 80))); continue; }
    const k = ((c.attrs || []).find((x) => x.name === 'data-k') || {}).value;
    console.log('  '.repeat(depth) + `<${c.tagName} class="${cls(c)}"${k ? ' data-k=' + k : ''}> 里头 ${count(c)} 个节点｜${text(c).replace(/\s+/g, ' ').slice(0, 60)}`);
    if (depth < max && /sz-prose|sz-pane-body|p-mod|sz-mods/.test(cls(c))) show(c, depth + 1, max);
  }
};
show(d, 0, Number(opt.depth || 1));
if (opt.grep) { const g = new RegExp(opt.grep); for (const l of html.split(/(?=<div|<section|<nav)/)) if (g.test(l)) console.log('>>', l.slice(0, 300)); }
