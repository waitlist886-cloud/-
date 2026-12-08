// node summ.mjs <out_*.json…>：一行一份，分“正文那一段”“状态栏那一段”两截看
import fs from 'node:fs';
const full = JSON.parse(fs.readFileSync(new URL('./msgs.json', import.meta.url), 'utf8')).pop();
const cut = (() => { const m = full.match(/\n§(?!底座|环境|骰|推演|正文|技|起手|咏唱|判|话|分支)[^\n]*/); return m ? m.index : full.length; })();
console.log('状态栏从第', cut, '字起，全文', full.length, '字');
console.log(['份', '段', '步', '正则', 'React', '排版', '一步均', '一步最慢', '合计秒', '增节点', '删节点', 'link重挂', '内存最高'].join('\t'));
for (const f of process.argv.slice(2)) {
  const d = JSON.parse(fs.readFileSync(f, 'utf8'));
  const parts = { 正文: d.rows.filter((r, i) => i > 0 && r.n <= cut), 状态栏: d.rows.filter((r) => r.n > cut) };
  for (const [k, r] of Object.entries(parts)) {
    if (!r.length) continue;
    const avg = (x) => (r.reduce((a, y) => a + y[x], 0) / r.length).toFixed(0);
    const sum = (x) => r.reduce((a, y) => a + y[x], 0);
    const mm = r.filter((x) => x.mem && x.mem.length).map((x) => Math.max(...x.mem));
    console.log([f.replace(/^out_|\.json$/g, ''), k, r.length, avg('rx'), avg('react'), avg('layout'), avg('frame'), Math.max(...r.map((x) => x.frame)).toFixed(0), (sum('frame') / 1000).toFixed(1), sum('add'), sum('rem'), sum('linkAdd'), mm.length ? Math.max(...mm) : '-'].join('\t'));
  }
}
