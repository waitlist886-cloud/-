// 12-04 立绘表按纪拆开以后的核对：把一页里所有带立绘的元素（对话框、同行卡、浮栏、检定头像、史诗战）算出来的那几样变量印成一份清单，
// 改前改后各出一份拿 diff 比。  CDP_PORT=9371 node tools/dryrun/por_dump.mjs <render.mjs 出的 页面.html> <输出.txt> [宽] [高]
import { open, sleep } from '../../底稿/门面/第二轮/建档/tools/cdp.mjs';
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
const [file, out, W = '1920', H = '1080'] = process.argv.slice(2);
const P = await open(+W, +H, { mobile: +W < 640, url: pathToFileURL(file).href });
await sleep(6000);
const rows = await P.ev(`const V = ['--por','--face','--art','--init','--ot','--pw','--p0','--pk','--hw','--hk','--oc','--fsz','--artsw','--bart','--bf'];
  const out = []; const ms = [...document.querySelectorAll('.rili-markdown-renderer')];
  ms.forEach((m, mi) => { const era = (m.querySelector('.sz-era') || {}).className || '无'; let k = 0;
    for (const e of m.querySelectorAll('.sz-npc, .sz-say, .sz-pfc, .jg-w, .sz-boss')) { const cs = getComputedStyle(e);
      const tail = (v) => { v = v.trim(); const u = v.match(/([^\/"]+\.webp)/); return u ? u[1] : v; };
      out.push([mi, era.replace('sz-era ', ''), k++, e.className.split(' ')[0], e.dataset.portrait || e.dataset.n || '', e.dataset.o || '', V.map((p) => tail(cs.getPropertyValue(p))).join('|')].join('\t')); } });
  return out;`);
fs.writeFileSync(out, rows.join('\n') + '\n');
const withPor = rows.filter((r) => /por_|\.webp/.test(r.split('\t')[6])).length;
console.log('带立绘的元素', rows.length, '个，其中认到图的', withPor, '个 →', out);
await P.close(); process.exit(0);
