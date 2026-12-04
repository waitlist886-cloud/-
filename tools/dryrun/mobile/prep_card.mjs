// 12-05：照现行卡备测速台的料。rules.json（卡的显示正则，前端那几条）、inject.css（卡的样式格），
// 回复里 link 指到的样式照文件名从 底稿/状态栏/外链样式/out/ 拷进 css/（vlist 的 asis=1 照文件名认本地那一份，media 照留）。
// 用法：node prep_card.mjs [卡.json] [样本1,样本2,…]
import fs from 'node:fs';
import path from 'node:path';
import { CARD_BASE, ROOT, loadCard, readText, applyRules } from '../lib.mjs';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [cardF, list] = process.argv.slice(2);
const card = loadCard(cardF || CARD_BASE);
const rules = (card.assistantRegexReplace || []).filter((r) => r.enabled !== false && (r.messageRole === 'all' || r.messageRole === 'assistant') && (r.applyMode === 'all' || r.applyMode === 'front-end'))
  .map((r) => ({ regex: r.regex, rep: r.replaceString }));
fs.writeFileSync(path.join(here, 'rules.json'), JSON.stringify(rules));
fs.writeFileSync(path.join(here, 'inject.css'), card.injectStyles || '');
fs.mkdirSync(path.join(here, 'css'), { recursive: true });
const OUT = path.join(ROOT, '底稿', '状态栏', '外链样式', 'out');
const seen = new Set();
for (const f of (list || '').split(',').filter(Boolean)) {
  const h = applyRules(readText(f), card.assistantRegexReplace || []);
  for (const m of h.matchAll(/<link\b[^>]*href="([^"]+)"/g)) seen.add(m[1].split('/').pop());
}
for (const b of seen) {
  const src = path.join(OUT, b);
  if (fs.existsSync(src)) fs.copyFileSync(src, path.join(here, 'css', b));
  console.log(fs.existsSync(src) ? '拷了' : '本地没有', b, fs.existsSync(src) ? Math.round(fs.statSync(src).size / 1024) + ' KB' : '');
}
console.log('显示正则', rules.length, '条');
