// 显示正则逐条计时：msgs.json 里前十条（十份不同样本）各套 20 遍，记每条规则花的时间
import fs from 'node:fs';
const texts = JSON.parse(fs.readFileSync('msgs.json', 'utf8')).slice(0, 10);
const rules = JSON.parse(fs.readFileSync('rules.json', 'utf8'));
const comp = rules.map((r, i) => { const m = r.regex.startsWith('/') ? r.regex.match(/^\/([\s\S]*)\/([^/]*)$/) : null; return { i, src: r.regex.slice(0, 90), re: m ? new RegExp(m[1], [...m[2]].filter((f) => 'imsg'.includes(f)).join('')) : null, s: m ? null : r.regex, rep: r.rep }; });
const t = new Float64Array(comp.length);
const REP = 20;
let total = 0;
for (let k = 0; k < REP; k++) for (const x of texts) {
  let s = x;
  const a0 = performance.now();
  for (const r of comp) { const a = performance.now(); s = r.re ? s.replace(r.re, r.rep) : s.split(r.s).join(r.rep); t[r.i] += performance.now() - a; }
  total += performance.now() - a0;
}
const per = total / REP / texts.length;
console.log('每条回复套全部正则（本机 1x）平均', per.toFixed(1), 'ms；规则', comp.length);
const top = [...comp].sort((a, b) => t[b.i] - t[a.i]).slice(0, 15);
let topSum = 0;
for (const r of top) { const ms = t[r.i] / REP / texts.length; topSum += ms; console.log(ms.toFixed(2) + 'ms', '#' + r.i, r.src); }
console.log('前十五条合计', topSum.toFixed(1), 'ms，占', (topSum / per * 100).toFixed(0) + '%');
