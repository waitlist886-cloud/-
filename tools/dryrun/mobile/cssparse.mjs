// 拆样式：顶层规则、@media 里的规则；给每条规则一个 {sel, body, media, text}
export function splitRules(css) {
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
export function flat(css) {
  const res = [];
  for (const r of splitRules(css)) {
    const t = r.trim(); if (!t) continue;
    const b = t.indexOf('{');
    if (/^@media/.test(t)) {
      const media = t.slice(0, b).trim();
      for (const x of splitRules(t.slice(b + 1, t.lastIndexOf('}')))) { const u = x.trim(); if (!u) continue; const bb = u.indexOf('{'); res.push({ sel: u.slice(0, bb), body: u.slice(bb), media, text: u }); }
    } else if (t[0] === '@') res.push({ at: true, sel: t.slice(0, b), body: t.slice(b), text: t });
    else res.push({ sel: t.slice(0, b), body: t.slice(b), text: t });
  }
  return res;
}
export function join(rules) {
  let out = '', cur = null, buf = [];
  const flush = () => { if (!buf.length) return; if (cur) out += cur + '{' + buf.join('\n') + '}\n'; else out += buf.join('\n') + '\n'; buf = []; };
  for (const r of rules) { const m = r.media || null; if (m !== cur) { flush(); cur = m; } buf.push(r.text); }
  flush(); return out;
}
// 选择器按逗号拆（括号里的逗号不拆）
export function splitSel(s) {
  const parts = []; let d = 0, cur = '', q = null;
  for (const c of s) {
    if (q) { if (c === q) q = null; cur += c; continue; }
    if (c === '"' || c === "'") q = c;
    if (c === '(' || c === '[') d++;
    if (c === ')' || c === ']') d--;
    if (c === ',' && !d) { parts.push(cur); cur = ''; } else cur += c;
  }
  parts.push(cur); return parts;
}
