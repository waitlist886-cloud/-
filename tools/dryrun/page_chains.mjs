// 照浏览器解析 HTML 的规矩印出每一页、分支、各模组的块外头一层一层是什么（哪一页被拖进了别的页、分支落在哪一页，一眼看得出）。
// 用法：NODE_PATH=<装了 parse5 的目录>/node_modules node tools/dryrun/page_chains.mjs <卡> <回复> <模组,…|-> [插在 MOD 行后头的一行]；设 OUT=文件 另存展开以后的 HTML
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { loadCard, applyRules, readText } from './lib.mjs';
const parse5 = createRequire(import.meta.url)('parse5');
const [cardF, f, mods, ins] = process.argv.slice(2);
let rules = loadCard(cardF).assistantRegexReplace;
if (mods && mods !== '-') for (const m of mods.split(',')) rules = rules.concat(JSON.parse(fs.readFileSync(m, 'utf8')).assistantRegexReplace);
let lines = readText(f).replace(/\r\n/g, '\n').split('\n');
if (ins) {
  const hit = lines.map((l, i) => (/^§MOD[｜ ]/.test(l) ? i : -1)).filter((i) => i >= 0);
  const at = hit[hit.length - 1] + 1;
  lines = lines.slice(0, at).concat([ins], lines.slice(at));
}
const h = applyRules(lines.join('\n'), rules);
if (process.env.OUT) fs.writeFileSync(process.env.OUT, h);
const cls = (n) => ((n.attrs || []).find((a) => a.name === 'class') || {}).value || '';
const walk = (n, path) => {
  const c = n.tagName ? cls(n) : '';
  const me = n.tagName ? n.tagName + (c ? '.' + c.split(' ').slice(0, 3).join('.') : '') : '';
  if (n.tagName && (/\bsz-pane\b/.test(c) || /\bsz-prose\b/.test(c) || /\bsz-hud\b/.test(c) || /\bsz-net\b/.test(c) || /\bsz-choices\b/.test(c) || /\b(js|yc|sk)-box\b/.test(c) || /\bjd-book\b/.test(c) || /\bsz-mods\b/.test(c)))
    console.log(me.padEnd(34), '←', path.split('>').slice(-5).join(' > '));
  const sub = n.tagName ? path + '>' + me : path;
  for (const ch of n.childNodes || []) walk(ch, sub);
  if (n.content) walk(n.content, sub);
};
walk(parse5.parseFragment(h.replace(/<style[\s\S]*?<\/style>/g, '')), '');
