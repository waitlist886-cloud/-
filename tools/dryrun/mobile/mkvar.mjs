// 从 base.css 出几份拿掉某一类东西的样式，写进 css/<名>.css；打印每份多大、几条规则
import fs from 'node:fs';
import { flat, join } from './cssparse.mjs';
const base = fs.readFileSync('base.css', 'utf8');
const R = flat(base);
const ALLOFF = '.custom-styles *,.custom-styles *::before,.custom-styles *::after,.custom-styles::before,.custom-styles::after{animation:none!important;transition:none!important}';
const stripDecl = (rules, re) => rules.map((r) => (r.at ? r : { ...r, text: r.sel + r.body.replace(re, ''), body: r.body.replace(re, '') }));
const fxRe = /(?<=[{;])\s*(-webkit-)?(box-shadow|text-shadow|filter|backdrop-filter|mask[a-z-]*|clip-path|mix-blend-mode)\s*:[^;{}]*(;|(?=}))/g;
const V = {
  noanim: () => join(R) + '\n' + ALLOFF,
  noinf: () => join(R.map((r) => ({ ...r, text: r.text.replace(/\binfinite\b/g, '1') }))),
  nopor: () => join(R.filter((r) => !/\[data-portrait[*^]?=/.test(r.sel))),
  noboss: () => join(R.filter((r) => !/\.sz-boss\[data-n/.test(r.sel))),
  nomap: () => join(R.filter((r) => !(/\.sz-map/.test(r.sel) && /\[data-[a-z]+[*^]?="/.test(r.sel)))),
  nofx: () => join(stripDecl(R, fxRe)),
  nohas: () => join(R.map((r) => ({ ...r, text: r.text.split('.rili-markdown-renderer.rili-markdown-renderer:has(.sz-hud):not(span):not(p)').join('.rili-markdown-renderer').split('.rili-markdown-renderer:has(.sz-hud)').join('.rili-markdown-renderer') }))),
  // 数据表那一大块（立绘、楼层主、地图地点、战技起手的逐名规则）全拿掉，看剩下的骨架多贵
  nodata: () => join(R.filter((r) => !/\[data-(portrait|n|l|y|k|m|w|v|p|t)[*^~|$]?="/.test(r.sel) || r.sel.length < 120)),
};
const want = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(V);
for (const k of want) {
  if (!V[k]) continue;
  const css = V[k]();
  fs.writeFileSync('css/' + k + '.css', css);
  console.log(k, (css.length / 1024).toFixed(0) + 'KB', flat(css).length + ' rules');
}
// 组合：手机轻量（数据表、:has 守门、动画、滤镜一起拿掉）
const lite = (rules) => stripDecl(rules.filter((r) => !/\[data-(portrait|n|l|y|k|m|w|v|p|t)[*^~|$]?="/.test(r.sel) || r.sel.length < 120).map((r) => { const f = (x) => x.split('.rili-markdown-renderer.rili-markdown-renderer:has(.sz-hud):not(span):not(p)').join('.rili-markdown-renderer').split('.rili-markdown-renderer:has(.sz-hud)').join('.rili-markdown-renderer'); return r.at ? r : { ...r, sel: f(r.sel), text: f(r.text) }; }), fxRe);
if (process.argv.includes('lite')) {
  const l = lite(R).map((r) => (r.at ? r : { ...r, text: r.sel + r.body }));
  // 再把 body 改过的规则 text 跟 sel 对齐（stripDecl 已经改了 text）
  const css = join(lite(R)) + '\n' + ALLOFF;
  fs.writeFileSync('css/lite.css', css); console.log('lite', (css.length / 1024).toFixed(0) + 'KB', flat(css).length + ' rules');
  // 旧回复藏页头、页签、浮栏（照 history_far 去掉的 O_SEL 那一路认旧回复）
  const O = '.custom-styles div[style*="contain: layout"]:has(.sz-hud):has(~ div .sz-hud)';
  const H = `${O} :is(details.sz-hud,nav.sz-tabs,.sz-pf,section.sz-pane){display:none!important}`;
  fs.writeFileSync('css/histlite.css', join(R) + '\n' + H);
  fs.writeFileSync('css/lite_hist.css', css + '\n' + H);
  console.log('histlite, lite_hist written');
}
