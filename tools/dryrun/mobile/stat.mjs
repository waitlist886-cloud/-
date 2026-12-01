import fs from 'node:fs'; import { flat } from './cssparse.mjs';
const css = fs.readFileSync(process.argv[2], 'utf8'); const R = flat(css);
let nsel = 0, has = 0, hasRules = 0, bytes = {}, cnt = {};
const key = (s) => { const m = s.match(/\.(sz-[a-z0-9]+|jg-[a-z0-9]+|rt-[a-z0-9]+|wz-[a-z0-9]+|fm-[a-z0-9]+|[a-z]{2,4}-[a-z0-9]+)/); return m ? m[1].replace(/-.*$/, '-') + (m[1].match(/^sz-[a-z]+/)?.[0]||'') : 'other'; };
for (const r of R) { if (r.at) { const k='@'+r.sel.split(/[\s(]/)[0]; bytes[k]=(bytes[k]||0)+r.text.length; cnt[k]=(cnt[k]||0)+1; continue; }
  const sels = r.sel.split(',').length; nsel += sels; const h = (r.sel.match(/:has\(/g)||[]).length; has += h; if (h) hasRules++;
  const k = key(r.sel); bytes[k]=(bytes[k]||0)+r.text.length; cnt[k]=(cnt[k]||0)+1; }
console.log('rules', R.length, 'selectors', nsel, ':has occurrences', has, 'rules with :has', hasRules);
console.log(Object.entries(bytes).sort((a,b)=>b[1]-a[1]).slice(0,40).map(([k,v])=>`${k}\t${(v/1024).toFixed(0)}KB\t${cnt[k]}`).join('\n'));
