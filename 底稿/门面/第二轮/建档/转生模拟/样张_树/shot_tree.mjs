// 一棵树样张的截图和走查（12-04）。
//   CDP_PORT=9371 node 底稿/门面/第二轮/建档/转生模拟/样张_树/shot_tree.mjs <宽> <高> <截图前缀>
// 本地服务 8774（根是 底稿/门面/）要开着。走一棵手挑的树（人类·晨曦·苇棚区），每一层截一张要紧的，末了截十八岁那页（整页）。
// 再交给命运二百回，数漏层、留白、报错、立住命路的有几成。
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/t';
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector(".op")');
await sleep(600);
const shot = async (name) => { await P.ev('window.scrollTo(0,0); return 1'); await sleep(250); await P.shot(`${OUT}_${name}.jpg`); };
await shot('1_种族');
const pick = (f) => P.ev(`const T=window.__tree,i=T.cur,L=T.options(i).list,n=L.find(${f})||L[0]; T.choose(i,n.id,'a'); return T.LAYERS[i].k+'='+n.t`);
const log = [];
log.push(await pick("n=>n.t==='人类'"));
await shot('2_支系');
log.push(await pick("n=>n.t==='晨曦'"));
await shot('3_生在哪');
log.push(await pick("n=>n.t.includes('苇棚')"));
for (const f of ["n=>n.t==='寻常的魂'", "n=>n.t==='金血'", "n=>n.t==='长曦月'"]) log.push(await pick(f));
await shot('4_谁把你养大');
log.push(await pick("n=>n.t.includes('施汤棚')"));
await shot('5_兆头');
log.push(await pick('()=>true'));
log.push(await pick("n=>n.t.includes('涨水')"));
await shot('6_露出来');
await P.ev('document.querySelector(".op.path").click(); return 1'); await sleep(250);
await shot('7_两面');
await P.ev('document.querySelector(".op.path [data-face=a]").click(); return 1'); await sleep(250);
log.push(await pick("n=>n.kind==='yin'"));
log.push(await pick("n=>n.kind==='xue'"));
log.push(await pick("n=>n.t.includes('拉架')"));
log.push(await pick("n=>n.t.includes('审判')||n.t.includes('打零工')"));
await shot('8_立道');
await P.ev('document.querySelector("#d-mine").value="墙是为了让后头的人回家。"; document.querySelector("[data-a=daook]").click(); return 1'); await sleep(400);
const h = await P.ev('return document.documentElement.scrollHeight');
await P.send('Emulation.setDeviceMetricsOverride', { width: W, height: Math.min(h, 6000), deviceScaleFactor: 1, mobile: W < 980 });
await sleep(400); await P.shot(`${OUT}_9_十八岁那天.jpg`);
await P.send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: W < 980 });
const cred = await P.ev('return window.__tree.cred');
// 交给命运二百回
const stat = await P.ev(`const T=window.__tree; let dao=0, blank=0, miss=0, noend=0; for (let k=0;k<200;k++){ document.querySelector('[data-a=fate]').click(); const p=T.picks(); for (const L of T.LAYERS){ if(!p[L.k]) miss++; else if (L.slot!=null && p[L.k].id==='-') blank++; } if (p.dao&&p.dao.path) dao++; if(!document.querySelector('#end.on')) noend++; } return {dao, blank, miss, noend}`);
// 回头换一枝：走完一棵，回到“生在哪”换一处，数落下来几片
const swap = await P.ev(`const T=window.__tree; document.querySelector('[data-a=reset]').click(); const pk=(f)=>{const i=T.cur,L=T.options(i).list,n=L.find(f)||L[0];T.choose(i,n.id,'a');}; pk(n=>n.t==='人类');pk(n=>n.t==='井口长大的');pk(n=>n.t.includes('下城灰巷'));for(let k=0;k<12;k++){ if (T.LAYERS[T.cur].k==='dao') break; document.querySelector('[data-a=her]').click(); } const before=Object.values(T.picks()).filter(x=>x.id!=='-').length; const i=T.LAYERS.findIndex(L=>L.k==='place'); const other=T.options(i).list.find(n=>n.t.includes('外环棚区')); T.choose(i,other.id,'a'); return {before, after:Object.values(T.picks()).filter(x=>x.id!=='-').length, toast:document.querySelector('#toast').textContent, cur:T.LAYERS[T.cur]?T.LAYERS[T.cur].k:'end'}`);
console.log(log.join('｜'));
console.log('交给命运二百回', JSON.stringify(stat));
console.log('换枝', JSON.stringify(swap));
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
console.log('---- 凭证 ----\n' + cred);
await P.close();
process.exit(0);
