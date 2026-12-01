// 汇总：node summ.mjs r5.json [r6.json…]；同一 label 取各次的中位数
import fs from 'node:fs';
const all = process.argv.slice(2).flatMap((f) => JSON.parse(fs.readFileSync(f, 'utf8')));
const by = {};
for (const r of all) (by[r.label] ||= []).push(r);
const med = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.floor((s.length - 1) / 2)] : null; };
const rows = [];
for (const [k, rs] of Object.entries(by)) {
  if (k === 'warm') continue;
  const tab = (r) => r.tabSw ? r.tabSw.filter((t) => t.k !== 'map' && t.k !== 'prose') : [];
  const avg = (a) => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
  rows.push({
    label: k,
    ready: med(rs.map((r) => r.T.ready)),
    loadStyle: med(rs.map((r) => r.load.style)),
    loadLayout: med(rs.map((r) => r.load.layout)),
    loadScript: med(rs.map((r) => r.load.script)),
    rx: med(rs.map((r) => r.rxMs)),
    nodes: rs[0].nodes, mounted: rs[0].mounted,
    tabMs: med(rs.map((r) => avg(tab(r).map((t) => t.ms)))),
    tabStyle: med(rs.map((r) => avg(tab(r).map((t) => t.style)))),
    mapMs: med(rs.map((r) => (r.tabSw || []).find((t) => t.k === 'map')?.ms)),
    mountMs: med(rs.map((r) => r.scroll?.mountAvg)),
    scrollStyle: med(rs.map((r) => r.scroll?.style)),
    scrollMax: med(rs.map((r) => r.scroll?.max)),
    fps: med(rs.map((r) => r.scroll?.fps)),
    over50: med(rs.map((r) => r.scroll?.over50)),
  });
}
const cols = Object.keys(rows[0]);
console.log(cols.join('\t'));
for (const r of rows) console.log(cols.map((c) => (typeof r[c] === 'number' ? Math.round(r[c] * 10) / 10 : r[c])).join('\t'));
