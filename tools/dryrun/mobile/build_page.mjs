// 拼测速页：日里聊天页的骨架（照 tools/dryrun/render.mjs）＋一个照平台做法的虚拟列表（只挂视口附近几行，滚远的卸掉）
// 每行挂上时在浏览器里现套显示正则（平台也是在前端套），回复末尾那一条正则插的 <link> 换成本地服务的地址。
// 用法：node build_page.mjs <样本1,样本2,…> [条数=30]
import fs from 'node:fs';
import path from 'node:path';
const ROOT = 'E:/aldran_art';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [list, nArg] = process.argv.slice(2);
const N = Number(nArg || 30);
const files = list.split(',');
const texts = files.map((f) => fs.readFileSync(f, 'utf8').replace(/^\uFEFF/, '').split('\r').join(''));
const msgs = [];
for (let i = 0; i < N; i++) msgs.push(texts[i % texts.length]);
fs.writeFileSync(path.join(here, 'msgs.json'), JSON.stringify(msgs));

// 平台外壳那几条样式（卡的 injectStyles）照平台的作用域改写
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
function splitSel(s) { const parts = []; let d = 0, cur = '', q = null; for (const c of s) { if (q) { if (c === q) q = null; cur += c; continue; } if (c === '"' || c === "'") q = c; if (c === '(' || c === '[') d++; if (c === ')' || c === ']') d--; if (c === ',' && !d) { parts.push(cur); cur = ''; } else cur += c; } parts.push(cur); return parts; }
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
const ownCss = scope(fs.readFileSync(process.env.INJ || path.join(here, 'inject.css'), 'utf8'));          // 12-05 INJ=另一份样式格、OUT=另一个页面文件名
const PREFLIGHT = `*,::after,::before,::backdrop,::file-selector-button{box-sizing:border-box;margin:0;padding:0;border:0 solid}
html{line-height:1.5;-webkit-text-size-adjust:100%;tab-size:4}body{line-height:inherit}h1,h2,h3,h4,h5,h6{font-size:inherit;font-weight:inherit}a{color:inherit;text-decoration:inherit}
ol,ul,menu{list-style:none}img,svg,video,canvas{display:block;vertical-align:middle}img,video{max-width:100%;height:auto}
button,input,select,textarea{font:inherit;color:inherit;background-color:transparent}[hidden]{display:none!important}`;
const shell = fs.readFileSync(path.join(ROOT, 'tools/rili_bench/shell.css'), 'utf8');
const page = `<!doctype html><html lang="zh" class="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>${PREFLIGHT}</style><style>${shell}</style></head><body><div id="root"><div class="sidebar-wrapper"><div class="flex-1"><nav class="sticky top-0 w-full z-50 backdrop-blur custom-styles"><header><div class="h-left">▣</div><div class="h-center"></div><div class="h-right">◔ ◑ ☾</div></header></nav><main><div class="w-full h-full relative bg-background custom-styles"><style>${ownCss.split('</style').join('<\\/style')}</style><div class="flex flex-col items-center"><div id="conversation"><div class="conv-inner"><div id="list" style="contain: size style; overflow-anchor: none; flex: 0 0 auto; position: relative; width: 100%"></div></div></div><div class="fake-input"><div class="fake-input-inner rounded-xl bg-background"><textarea id="chat-input"></textarea></div></div></div></div></main></div></div></div>
<script src="vlist.js"></script></body></html>`;
fs.writeFileSync(path.join(here, process.env.OUT || 'page.html'), page);
console.log('msgs', msgs.length, 'page', page.length);
