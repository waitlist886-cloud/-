// 备料：node build.mjs <卡.json> <样本1,样本2,…>（末一条是要流式的那一条）
// 出 rules.json（卡的显示正则，带名字）、css/（回复里 link 指到的样式，从 底稿/状态栏/外链样式/out/ 照文件名拷）、msgs.json、page.html、app.js
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const esbuild = require('esbuild');
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [cardF, list] = process.argv.slice(2);
const card = JSON.parse(fs.readFileSync(cardF, 'utf8'));
const all = card.assistantRegexReplace || [];
const rules = all.filter((r) => r.enabled !== false && (r.messageRole === 'all' || r.messageRole === 'assistant') && (r.applyMode === 'all' || r.applyMode === 'front-end'))
  .map((r) => ({ regex: r.regex, rep: r.replaceString, name: r.name || r.title || '' }));
fs.writeFileSync(path.join(here, 'rules.json'), JSON.stringify(rules));
const texts = list.split(',').map((f) => fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '').split('\r').join(''));
fs.writeFileSync(path.join(here, 'msgs.json'), JSON.stringify(texts));
fs.mkdirSync(path.join(here, 'css'), { recursive: true });
const OUT = path.join(ROOT, '底稿', '状态栏', '外链样式', 'out');
const seen = new Set();
for (const r of rules) for (const m of (r.rep || '').matchAll(/<link\b[^>]*href="([^"]+)"/g)) seen.add(m[1].split('/').pop());
let copied = 0, miss = [];
for (const b of seen) { const src = path.join(OUT, b); if (fs.existsSync(src)) { fs.copyFileSync(src, path.join(here, 'css', b)); copied++; } else miss.push(b); }
console.log('显示正则', rules.length, '条；样式文件', seen.size, '个，拷了', copied, miss.length ? '本地没有：' + miss.join(' ') : '');

function splitRules(css) {
  const out = []; let i = 0, start = 0, depth = 0, quote = null, paren = 0;
  while (i < css.length) {
    const c = css[i];
    if (quote) { if (c === '\\') i++; else if (c === quote) quote = null; }
    else if (c === '"' || c === "'") quote = c;
    else if (css.startsWith('/*', i)) { const e = css.indexOf('*/', i + 2); i = e < 0 ? css.length : e + 1; }
    else if (c === '(') paren++; else if (c === ')') paren--;
    else if (c === '{' && !paren) depth++;
    else if (c === '}' && !paren) { depth--; if (!depth) { out.push(css.slice(start, i + 1)); start = i + 1; } }
    else if (c === ';' && !depth && !paren) { out.push(css.slice(start, i + 1)); start = i + 1; }
    i++;
  }
  return out;
}
function splitSel(s) { const parts = []; let d = 0, cur = '', q = null; for (const c of s) { if (q) { if (c === q) q = null; cur += c; continue; } if (c === '"' || c === "'") q = c; if (c === '(' || c === '[') d++; if (c === ')' || c === ']') d--; if (c === ',' && !d) { parts.push(cur); cur = ''; } else cur += c; } if (cur.trim()) parts.push(cur); return parts; }
function scope(css, sc = '.custom-styles') {
  const KEEP = /^@(-webkit-)?keyframes|^@font-face/;
  return splitRules(css.replace(/\/\*[\s\S]*?\*\//g, '')).map((r) => {
    const t = r.trim(); if (!t) return '';
    const b = t.indexOf('{');
    if (t[0] === '@') { if (KEEP.test(t)) return t; if (/^@media/.test(t)) return t.slice(0, b + 1) + scope(t.slice(b + 1, t.lastIndexOf('}')), sc) + '}'; return ''; }
    if (b < 0) return '';
    return splitSel(t.slice(0, b)).map((s) => { s = s.trim(); return s.startsWith(':root') ? sc + s.slice(5) : sc + ' ' + s; }).join(',') + t.slice(b);
  }).join('\n');
}
const ownCss = scope(card.injectStyles || '');
const PREFLIGHT = `*,::after,::before,::backdrop,::file-selector-button{box-sizing:border-box;margin:0;padding:0;border:0 solid}
html{line-height:1.5;-webkit-text-size-adjust:100%;tab-size:4}body{line-height:inherit}h1,h2,h3,h4,h5,h6{font-size:inherit;font-weight:inherit}a{color:inherit;text-decoration:inherit}
ol,ul,menu{list-style:none}img,svg,video,canvas{display:block;vertical-align:middle}img,video{max-width:100%;height:auto}
button,input,select,textarea{font:inherit;color:inherit;background-color:transparent}[hidden]{display:none!important}`;
const shell = fs.readFileSync(path.join(ROOT, 'tools/rili_bench/shell.css'), 'utf8');
const page = `<!doctype html><html lang="zh" class="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>${PREFLIGHT}</style><style>${shell}</style></head><body><div id="root"><div class="sidebar-wrapper"><div class="flex-1"><nav class="sticky top-0 w-full z-50 backdrop-blur custom-styles"><header><div class="h-left">▣</div><div class="h-center"></div><div class="h-right">◔ ◑ ☾</div></header></nav><main><div class="w-full h-full relative bg-background custom-styles"><style>${ownCss.split('</style').join('<\\/style')}</style><div class="flex flex-col items-center"><div id="conversation"><div class="conv-inner"><div id="list" style="contain: size style; overflow-anchor: none; flex: 0 0 auto; position: relative; width: 100%"></div></div></div><div class="fake-input"><div class="fake-input-inner rounded-xl bg-background"><textarea id="chat-input"></textarea></div></div></div></div></main></div></div></div>
<script src="app.js"></script></body></html>`;
fs.writeFileSync(path.join(here, 'page.html'), page);
await esbuild.build({ entryPoints: [path.join(here, 'app.jsx')], bundle: true, outfile: path.join(here, 'app.js'), format: 'iife', minify: false, define: { 'process.env.NODE_ENV': '"production"' }, logLevel: 'warning', target: ['safari15'] });
console.log('page', page.length, 'app.js', fs.statSync(path.join(here, 'app.js')).size);
