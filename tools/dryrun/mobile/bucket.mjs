// 粗算 Blink 把每个选择器放进哪个桶：看最右那一节（去掉 :has()、:not()、:is()、:where() 和伪类、伪元素以后）有没有 id、类、属性、标签
import fs from 'node:fs';
import { flat, splitSel } from './cssparse.mjs';
const R = flat(fs.readFileSync(process.argv[2] || 'base.css', 'utf8'));
function strip(s) {
  // 去掉括号里的东西（嵌套）
  let out = '', d = 0;
  for (let i = 0; i < s.length; i++) { const c = s[i]; if (c === '(') { d++; continue; } if (c === ')') { d--; continue; } if (!d) out += c; }
  return out;
}
function rightmost(sel) {
  // 按组合符拆，取最后一节（括号外）
  let d = 0, b = 0, last = 0;
  for (let i = 0; i < sel.length; i++) { const c = sel[i]; if (c === '(' || c === '[') d++; else if (c === ')' || c === ']') d--; else if (!d && /[\s>+~]/.test(c)) last = i + 1; }
  return sel.slice(last).trim();
}
const cnt = { id: 0, cls: 0, attr: 0, tag: 0, isOne: 0, universal: 0 };
const uni = [];
let total = 0;
for (const r of R) {
  if (r.at) continue;
  for (let s of splitSel(r.sel)) {
    s = s.trim(); if (!s) continue; total++;
    let rm = rightmost(s);
    const isArgs = rm.match(/:is\(([^()]*)\)/);
    let core = strip(rm).replace(/::?[a-z-]+/g, '');
    if (/#[\w-]/.test(core)) cnt.id++;
    else if (/\.[\w-]/.test(core)) cnt.cls++;
    else if (/\[/.test(core)) cnt.attr++;
    else if (/^[a-z][a-z0-9]*/.test(core)) cnt.tag++;
    else if (isArgs && !isArgs[1].includes(',')) cnt.isOne++;
    else { cnt.universal++; if (uni.length < 25) uni.push(s.slice(-160)); }
  }
}
console.log('selectors', total, JSON.stringify(cnt));
console.log(uni.join('\n'));
