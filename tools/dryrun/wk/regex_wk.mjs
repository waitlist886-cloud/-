// 照风月聊天页的做法（RegExp(式子, 'g')，编不过的悄悄跳过；先套存库的、再套只渲染的）把一张卡的显示正则在 WebKit 和本机 V8 上各跑一遍，
// 比编不过的条目、每一步以后的文字、耗时。iPhone 上的浏览器都是 WebKit 内核。
// 用法：node wk_regex.mjs <卡或外壳.json> <出结果的目录> <样本.txt…>      环境变量 ENGINE=webkit|chromium（默认 webkit）
import fs from 'node:fs';
import path from 'node:path';
import { webkit, chromium } from 'playwright';

const [cardFile, outDir, ...samples] = process.argv.slice(2);
const card = JSON.parse(fs.readFileSync(cardFile, 'utf8'));
const rules = (card.regex_rp || card.regex_replaces).map((r) => ({ t: r.title, p: r.match_regex, r: r.replace_text == null ? '' : String(r.replace_text), o: r.is_only_render === true, e: r.is_enable !== false && r.scope !== 2 }));
const texts = samples.map((f) => fs.readFileSync(f, 'utf8').split('\r').join(''));

function work({ rules, texts }) {
  const strip = (s) => (s.length >= 2 && s.startsWith('`') && s.endsWith('`') ? s.slice(1, -1) : s);
  const hash = (s) => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return h + ':' + s.length; };
  const out = { bad: [], res: [] };
  const comp = rules.map((r) => { if (!r.e) return null; try { return RegExp(strip(r.p), 'g'); } catch (e) { out.bad.push([r.t, String(e)]); return null; } });
  for (const t0 of texts) {
    let t = t0;
    const steps = [], slow = [];
    const a0 = performance.now();
    for (const pass of [false, true]) {
      for (let i = 0; i < rules.length; i++) {
        if (!comp[i] || rules[i].o !== pass) continue;
        const a = performance.now();
        let nt = t;
        try { comp[i].lastIndex = 0; nt = t.replace(comp[i], rules[i].r); } catch (e) { out.bad.push([rules[i].t, '跑的时候 ' + String(e)]); }
        const d = performance.now() - a;
        if (d > 30) slow.push([rules[i].t, Math.round(d)]);
        if (nt !== t) steps.push([i, hash(nt)]);
        t = nt;
      }
    }
    out.res.push({ ms: Math.round(performance.now() - a0), steps, slow, text: t });
  }
  return out;
}

const engine = process.env.ENGINE || 'webkit';
const br = await (engine === 'chromium' ? chromium : webkit).launch();
const page = await br.newPage();
await page.goto('about:blank');
const ua = await page.evaluate(() => navigator.userAgent);
const there = await page.evaluate(work, { rules, texts });
await br.close();
const here = work({ rules, texts });
console.log(engine, ua);
console.log('规则 %d 条。编不过：%s %d 条，V8 %d 条', rules.length, engine, there.bad.length, here.bad.length);
for (const b of there.bad.slice(0, 40)) console.log('  ', b[0], '|', b[1].slice(0, 160));
fs.mkdirSync(outDir, { recursive: true });
let diff = 0;
samples.forEach((f, k) => {
  const a = there.res[k], b = here.res[k];
  const name = path.basename(f);
  const same = a.text === b.text;
  if (!same) diff++;
  let first = '';
  if (!same) {
    const ma = new Map(a.steps), mb = new Map(b.steps);
    const idx = [...new Set([...ma.keys(), ...mb.keys()])].sort((x, y) => (rules[x].o - rules[y].o) || (x - y));
    for (const i of idx) if (ma.get(i) !== mb.get(i)) { first = `头一处不一样在第 ${i} 条「${rules[i].t}」（${engine} ${ma.get(i) || '没动'}，V8 ${mb.get(i) || '没动'}）`; break; }
  }
  const left = (a.text.match(/^§[^\n｜]{1,8}｜/gm) || []).length;
  console.log(`${same ? '一样' : '不一样'} ${name}：${engine} ${a.ms} 毫秒，V8 ${b.ms} 毫秒；${engine} 动了 ${a.steps.length} 步，V8 ${b.steps.length} 步；${engine} 剩 § 开头的行 ${left}；${first}`);
  if (a.slow.length) console.log('   慢的：', a.slow.sort((x, y) => y[1] - x[1]).slice(0, 8).map((x) => x.join(' ')).join('；'));
  fs.writeFileSync(path.join(outDir, name + '.' + engine + '.html'), a.text);
  fs.writeFileSync(path.join(outDir, name + '.v8.html'), b.text);
});
console.log('样本 %d 份，不一样的 %d 份', samples.length, diff);
