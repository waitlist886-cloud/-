// 一棵树样张的截图和走查（12-04 第二回：天赋、接着长的叶子、学处挑技艺、果实页自己定；12-04 夜：小毛病和天赋两层换成一层命星，照正式建档翻牌，牌上带痕和苗）。
//   CDP_PORT=9371 node 底稿/门面/第二轮/建档/转生模拟/样张_树/shot_tree.mjs <宽> <高> <截图前缀>
// 本地服务 8774（根是 底稿/门面/）要开着。手挑一棵树（人类·晨曦·苇棚区），要紧的几层各截一张，十八岁那页截整页和“自己定”那一块。
// 再交给命运三百回，数漏层、留白、报错、立住命路、学到技艺、天赋各阶、起步等级、接着上一片长的叶子占几成。
const { open, sleep } = await import('file:///E:/aldran_art/底稿/门面/第二轮/建档/tools/cdp.mjs');
const [W, H] = [+(process.argv[2] || 1920), +(process.argv[3] || 945)]; const OUT = process.argv[4] || 'shots/t';
const url = 'http://localhost:8774/' + ['第二轮', '建档', '转生模拟', '样张_树', 'tree.html'].map(encodeURIComponent).join('/');
const P = await open(W, H, { mobile: W < 980, url });
await P.until('window.__tree && document.querySelector(".op")');
await sleep(600);
const shot = async (name, sel) => { await P.ev(sel ? `document.querySelector(${JSON.stringify(sel)}).scrollIntoView(); return 1` : 'window.scrollTo(0,0); return 1'); await sleep(250); await P.shot(`${OUT}_${name}.jpg`); };
const pick = (f, face) => P.ev(`const T=window.__tree,i=T.cur,L=T.options(i).list,n=L.find(${f})||L[0]; const fc=${face ? JSON.stringify(face) : 'null'} || (n.two&&n.two[0].face) || 'a'; T.choose(i,n.id,fc); return T.LAYERS[i].k+'='+n.t+(fc!=='a'?'('+fc+')':'')`);
const log = [];
// 12-05 起的次序：种子（魂）→ 种在哪里（出生地）→ 根（种族）→ 根须（支系）→ 树液（血）→ 年轮（生月）→ 树干（谁把你养大）
for (const f of ["n=>n.t==='寻常的魂'", "n=>n.t.includes('苇棚')", "n=>n.t==='人类'", "n=>n.t==='晨曦'", "n=>n.t==='金血'", "n=>n.t==='长曦月'", "n=>n.t.includes('施汤棚')"]) { log.push(await pick(f)); await sleep(700); }
// 命星（12-04 夜起照正式建档的翻牌，两叠：Special、Passive；Passive 头一手先摆这一处的小毛病）。发牌、一张一张翻完再截
const SL = '#skbox .bx-slots .bx-star';
await sleep(2600);
await shot('1_命星_天赋');
const sk = await P.ev(`const c=[...document.querySelectorAll('${SL}')]; return {cards:c.length, up:c.filter(e=>e.classList.contains('up')).length, hen:c.filter(e=>e.querySelector('.hm')).length, miao:c.filter(e=>e.querySelector('.mi')).length}`);
await P.ev(`document.querySelectorAll('${SL}')[2].click(); return 1`); await sleep(700);
await shot('2_命星_翻开一张');
await P.ev(`document.querySelectorAll('${SL}')[2].click(); return 1`); await sleep(900);
await P.ev(`document.querySelector('#skbox [data-sk=tab][data-kk=P]').click(); return 1`); await sleep(2600);
await shot('3_命星_体质头一手');
const om = await P.ev(`const T=window.__tree, h=T.star.hand('L','P'); return {om:h.filter(x=>x.om).length, local:h.filter(x=>x.local).length, names:h.slice(0,6).map(x=>x.n+(x.om?'(小毛病)':'')).join('、')}`);
// 放一颗进候星，再抽一手：没留的进落星，候星不动
await P.ev(`document.querySelectorAll('${SL}')[3].click(); return 1`); await sleep(500);
await P.ev(`document.querySelector('#skbox .sk-det [data-sk=hold]').click(); return 1`); await sleep(400);
await P.ev(`document.querySelector('#skbox [data-sk=draw]').click(); return 1`); await sleep(3200);
const zone = await P.ev(`const D=window.__tree.star.store().L.P; return {hand:D.ids.length, hold:D.hold.length, gone:D.gone.length, n:D.n}`);
// 留下候星里那一颗（从候星里留），截图
await P.ev(`document.querySelector('#skbox .bx-tray .hc .tk, #skbox .bx-tray .sum').click(); return 1`); await sleep(500);
await P.ev(`const b=document.querySelector('#skbox .sk-det [data-sk=keep]'); if (b) b.click(); return 1`); await sleep(1000);
await shot('4_命星_两颗都留了');
const side1 = await P.ev(`return {ring:[...document.querySelectorAll('#ring span')].filter(s=>+s.dataset.m>0).map(s=>s.title).join('，'), six:document.querySelector('#six').textContent.match(/命星：[^阅]*/)[0]}`);
log.push('star=' + (await P.ev('const p=window.__tree.picks().star; return p.S+"|"+p.P+(p.part?"(只留了一叠)":"")')));
await P.ev(`document.querySelector('[data-a=starok]').click(); return 1`); await sleep(300);
console.log('命星那一层', JSON.stringify(sk), JSON.stringify(om), '再抽以后', JSON.stringify(zone), '侧栏', JSON.stringify(side1));
log.push(await pick("n=>n.t.includes('涨水')"));
await shot('3_接着长');
log.push(await pick("n=>n.kind==='xian'"));
log.push(await pick("n=>n.kind==='yin'"));
await P.ev('document.querySelector(".op.path").click(); return 1'); await sleep(250);
await shot('4_学处挑技艺');
log.push(await pick("n=>n.kind==='xue'"));
log.push(await pick("n=>!n.kind"), await pick("n=>!n.kind"));
await P.ev('document.querySelector("#d-mine").value="墙是为了让后头的人回家。"; document.querySelector("[data-a=daook]").click(); return 1'); await sleep(400);
await shot('5_果', '.fr');
await P.ev('document.querySelector("[data-a=edit]").click(); return 1'); await sleep(300);
// 命星三叠翻牌（跟树里那一层同一套）：Special 那一叠点开第三张、再点留下；换到手艺那一叠，点开一张看说明；再抽十二手看保底
const SF = '#skboxF .bx-slots .bx-star';
await P.ev('document.querySelector("[data-pp=\'悲悯\']").click(); return 1'); await sleep(2600);
await P.ev(`document.querySelectorAll('${SF}')[2].click(); return 1`); await sleep(500);
await P.ev(`document.querySelectorAll('${SF}')[2].click(); return 1`); await sleep(400);
await P.ev('document.querySelector("#skboxF [data-sk=tab][data-kk=A]").click(); return 1'); await sleep(2600);
await P.ev(`document.querySelectorAll('${SF}')[0].click(); return 1`); await sleep(700);
await shot('6_翻牌', '#skboxF');
const artHen = await P.ev(`const c=[...document.querySelectorAll('${SF}:not(.cus)')]; return c.filter(e=>e.querySelector('.hm')).length+'/'+c.length`);
const deal = await P.ev(`const T=window.__tree; let gapL=0, gapU=0, maxL=0, maxU=0, hands=[]; for (let k=0;k<12;k++){ T.star.draw('F','S'); const h=T.star.hand('F','S').map(x=>x.t); hands.push(h.filter(t=>t!=='Rare'&&t!=='Epic').join('')||'-'); gapL = h.some(t=>t==='Legend'||t==='Unique') ? 0 : gapL+1; gapU = h.includes('Unique') ? 0 : gapU+1; maxL=Math.max(maxL,gapL); maxU=Math.max(maxU,gapU); } document.querySelector('#skboxF [data-sk=tab][data-kk=S]').click(); return {Legend连空至多:maxL, Unique连空至多:maxU, pity: document.querySelector('#skboxF .b2-pity').textContent.slice(0,40)}`);
console.log('再抽十二手以后', JSON.stringify(deal), '手艺牌带痕', artHen);
await sleep(300);
await P.ev(`document.querySelectorAll('${SF}')[1].click(); return 1`); await sleep(200);
await P.ev(`document.querySelectorAll('${SF}')[1].click(); return 1`); await sleep(300);
await P.ev('document.querySelector("[data-st=STR][data-d=\'-1\']").click(); document.querySelector("[data-st=FTH][data-d=\'1\']").click(); document.querySelector("[data-oath=\'中立善良\']").click(); return 1'); await sleep(300);
await shot('6_自己定', '.fr');
await P.ev('document.querySelector("[data-a=edok]").click(); return 1'); await sleep(300);
const h = await P.ev('return document.documentElement.scrollHeight');
await P.send('Emulation.setDeviceMetricsOverride', { width: W, height: Math.min(h, 7000), deviceScaleFactor: 1, mobile: W < 980 });
await sleep(400); await P.ev('window.scrollTo(0,0); return 1'); await P.shot(`${OUT}_7_十八岁那天.jpg`);
await P.send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: W < 980 });
const cred = await P.ev('return window.__tree.cred');
// 走完再长两棵：一棵老传奇捡回去（兽耳·狐耳·铃尾，挑希尔妲），一棵传奇血亲（人类·风铃，母亲是那一位）
const grow = `let g=0; while (T.cur < T.LAYERS.length && g++<30) { if (T.LAYERS[T.cur].k==='dao') { let b=document.querySelector('[data-a=daook]'); if(!b){const t=document.querySelector('[data-tie]'); if(t)t.click(); b=document.querySelector('[data-a=daook]');} b.click(); } else document.querySelector('[data-a=her]').click(); }`;
const adopt = await P.ev(`const T=window.__tree; document.querySelector('[data-a=reset]').click(); const pk=(f)=>{const i=T.cur,L=T.options(i).list,n=L.find(f)||L[0];T.choose(i,n.id,'a');}; pk(n=>n.t==='兽耳');pk(n=>n.t==='狐耳');pk(n=>n.t.includes('铃尾'));pk(n=>true);pk(n=>true);pk(n=>true); const org=T.options(T.cur).list.find(n=>n.id==='o_legend_pupil'); const faces=org.two.map(f=>f.t); T.choose(T.cur,'o_legend_pupil','ad_hilda'); ${grow} return {faces: faces.length+'位：'+faces.join('、'), book: T.book, lines: T.cred.split('\\n').filter(l=>/养|认得/.test(l)).join(' / ')}`);
console.log('老传奇捡回去', JSON.stringify(adopt));
const blood = await P.ev(`const T=window.__tree; document.querySelector('[data-a=reset]').click(); const pk=(f)=>{const i=T.cur,L=T.options(i).list,n=L.find(f)||L[0];T.choose(i,n.id,'a');}; pk(n=>n.t==='人类');pk(n=>n.t==='风铃');pk(n=>true);pk(n=>true);pk(n=>true);pk(n=>true); T.choose(T.cur,'o_legend','mo'); ${grow} return {book: T.book, lines: T.cred.split('\\n').filter(l=>/血亲|认得/.test(l)).join(' / ')}`);
console.log('传奇血亲', JSON.stringify(blood));
const stat = await P.ev(`const T=window.__tree; const o={n:0,dao:0,art:0,miss:0,blank:0,noend:0,tiers:{},pas:{},lv:{},chain:0,leaf:0,omen:0,star2:0};
for (let k=0;k<300;k++){ document.querySelector('[data-a=fate]').click(); o.n++; const p=T.picks(), c=T.ctx(T.LAYERS.length), F=T.fruit(c);
  for (const L of T.LAYERS){ if(!p[L.k] || p[L.k].part) o.miss++; else if (L.slot!=null && p[L.k].id==='-') o.blank++; }
  if (p.star && p.star.S && p.star.P) o.star2++; if (F.pas && F.pas.om) o.omen++;
  if (F.path) o.dao++; if (F.art) o.art++; if (F.spec) o.tiers[F.spec.t]=(o.tiers[F.spec.t]||0)+1; if (F.pas) o.pas[F.pas.t]=(o.pas[F.pas.t]||0)+1; o.lv[F.lv]=(o.lv[F.lv]||0)+1;
  T.LAYERS.forEach((L,i)=>{ if (L.slot==null||L.slot===0) return; const id=p[L.k].id; if (/^p/.test(id)||id==='-') return; const n=T.options(0) && null; o.leaf++; const prev=p[T.LAYERS[i-1].k].id; const fr=(window.__NODEFR||{})[id]; });
  if(!document.querySelector('#end.on')) o.noend++; }
return o`);
// 接着长的占几成：在页面里照数据算
const chain = await P.ev(`const T=window.__tree; let leaf=0, kid=0; for (let k=0;k<200;k++){ document.querySelector('[data-a=fate]').click(); const p=T.picks(); T.LAYERS.forEach((L,i)=>{ if (L.slot==null||L.slot===0) return; const id=p[L.k].id; if (/^p/.test(id)||id==='-') return; leaf++; const prev=p[T.LAYERS[i-1].k].id; const n=NODES.find(x=>x.id===id); if (n && n.fr && n.fr.includes(prev)) kid++; }); } return {leaf, kid, rate: Math.round(100*kid/leaf)+'%'}`);
console.log(log.join('｜'));
console.log('交给命运三百回', JSON.stringify(stat));
console.log('接着上一片长的', JSON.stringify(chain));
console.log('报错', P.errs.length ? P.errs.join('\n') : 0);
console.log('---- 凭证 ----\n' + cred);
await P.close();
process.exit(0);
