// 凭证逐字比（11-29 介绍页洗稿第一层）：同一组选法，在改后的页面和改前的对照页各出一份凭证，一个字一个字比，全部要一样。
//   node cred_all.mjs <存凭证的目录> [只跑前几组]
// 改后：本地服务 8774 的 小样_外壳/local.html；改前：headproxy.mjs 起的对照页（OLD_BASE，shell.js、shell.css 是 git 里改前那一版）。无头 Chrome 端口 CDP_PORT。
// 场面照 第二轮/建档/tools/credcmp_isk_1125.mjs 那一套铺开（四本书每一条主线、此刻十处起点、三纪自己报年份的几个年份，各配三种魂），
// 另添：翻前半生（挑牌、留白、自己写）、入局两种、开局档位、带血的那一家、自己写的命星、立绘两种、满溢开局。
// 每一份填好以后真的走到第六步和第十一步（页面自己校一遍、算六维、画确认页），再取凭证。
import { open, sleep } from './cdp.mjs';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const OUT = process.argv[2] || 'cred_out', LIMIT = +(process.argv[3] || 0);
const NEW_BASE = process.env.NEW_BASE || 'http://localhost:8774/' + encodeURIComponent('小样_外壳') + '/local.html';
const OLD_BASE = process.env.OLD_BASE || 'http://localhost:8847/' + encodeURIComponent('小样_外壳') + '/local.html';
const FRONT = 'E:/aldran_art/底稿/门面';
const J = (p) => JSON.parse(fs.readFileSync(path.join(FRONT, p), 'utf8'));
const BOOKS = [['moon', '月银纪', '小样_月银纪书'], ['strife', '纷争纪', '小样_纷争纪书'], ['bronze', '山铜纪', '小样_山铜纪书'], ['maze', '迷宫纪', '小样_迷宫纪书']];
const yOf = (s) => { const m = String(s == null ? '' : s).replace(/\s/g, '').match(/(\d{1,5})/); return m ? +m[1] : null; };
const SC = []; let n = 0;
const LINES = [];
for (const [b, era, dir] of BOOKS) {
  const D = J(dir + '/data/' + b + '.json');
  for (const e of D.eras) for (const l of e.lines || []) LINES.push({ book: b, m: { book: b, era, at: e.id, title: e.title, line: l.name, year: l.year || e.years, ti: l.ti || '' } });
}
const SITES = J('小样_此刻书/data/now.json').sites.map((s) => ({ book: 'maze', m: { book: 'maze', era: '迷宫纪', at: '1001', now: 1, title: '此刻', line: '迷宫纪1001年·' + s.n, site: s.n, ti: s.t, year: '1001' } }));
const FREE = { strife: [{ book: 'strife', era: '纷争纪', at: 'free', title: '第二十二张', line: '', year: '' }, [1, 150, 233, 1150, 4600, 10900, 11034]],
  bronze: [{ book: 'bronze', era: '山铜纪', at: 'free', title: '无字碑', line: '', year: '' }, [2, 29, 60, 700, 947]],
  maze: [{ book: 'maze', era: '迷宫纪', at: 'free', title: '空白委托', line: '', year: '' }, [2, 5, 19, 300, 419, 420, 852, 1000]] };
const SOULS = ['native', 'reborn', 'isekai'];
for (const L of LINES) for (const soul of SOULS) SC.push({ id: 'L' + (++n), what: `${L.m.era}｜${L.m.line}｜${soul}`, soul, i: n, ...L });
for (const L of SITES) for (const soul of SOULS) SC.push({ id: 'N' + (++n), what: `此刻｜${L.m.site}｜${soul}`, soul, i: n, ...L });
for (const b of Object.keys(FREE)) for (const y of FREE[b][1]) for (const soul of SOULS) SC.push({ id: 'F' + (++n), what: `${FREE[b][0].era}｜${FREE[b][0].title} ${y}年｜${soul}`, soul, i: n, book: b, m: FREE[b][0], year: y });
for (const L of LINES.filter((x) => x.book !== 'moon').filter((x, k) => k % 9 === 0)) SC.push({ id: 'S' + (++n), what: `${L.m.era}｜${L.m.line}｜身穿，切到自己报年份`, soul: 'isekai', i: n, sw: 1, year: yOf(L.m.year) || 500, ...L });
// 翻前半生：四本书各挑几条主线、此刻三处、自己报年份的几个年份，本地和胎穿；挑牌、留白、自己写轮着来
const lifeOf = (k) => ['pick', 'mix', 'own', 'blank'][k % 4];
let lk = 0;
for (const L of LINES.filter((x, k) => k % 5 === 2)) for (const soul of ['native', 'reborn']) SC.push({ id: 'P' + (++n), what: `${L.m.era}｜${L.m.line}｜${soul}｜翻前半生 ${lifeOf(lk)}`, soul, i: n, life: lifeOf(lk++), ...L });
for (const L of SITES.filter((x, k) => k % 3 === 0)) for (const soul of ['native', 'reborn']) SC.push({ id: 'P' + (++n), what: `此刻｜${L.m.site}｜${soul}｜翻前半生 ${lifeOf(lk)}`, soul, i: n, life: lifeOf(lk++), ...L });
for (const b of Object.keys(FREE)) for (const y of FREE[b][1].filter((x, k) => k % 2 === 1)) SC.push({ id: 'P' + (++n), what: `${FREE[b][0].era}｜${FREE[b][0].title} ${y}年｜native｜翻前半生 ${lifeOf(lk)}`, soul: 'native', i: n, book: b, m: FREE[b][0], year: y, life: lifeOf(lk++) });

const TL = ['启源·初识', '启源·凝华', '启源·临界', '共鸣·寻音', '共鸣·织理', '共鸣·破障', '灵格·塑形', '灵格·极诣', '灵格·辉耀', '极境·绝地', '极境·峙岳', '极境·凡巅', '英雄·破格', '英雄·铸史', '英雄·冠名', '传奇·撼世', '传奇·天灾', '传奇·圣座'];
const RUN = (list) => `
  const out = [], zz = (ms) => new Promise((r) => setTimeout(r, ms));
  const idle = async () => { await zz(20); for (let k = 0; k < 400 && __bd.busy; k++) await zz(25); await zz(20); };
  const BUILD = await (await fetch(A('data/build.json'))).json(), TL = ${JSON.stringify(TL)};
  __bd.deal(false);
  for (const s of ${JSON.stringify(list)}) {
    try {
      { const F0 = __bd.F; for (const k of Object.keys(F0)) delete F0[k]; }          // 上一份留下的全清掉，连走到哪一步、前半生翻到哪也清
      await Shell.startBuild(s.m); await idle();
      const F = __bd.F;
      if (s.sw) { F.free = true; await Shell.startBuild(s.m); await idle(); }
      const E = BUILD.eras[s.m.book], i = s.i;
      if (s.year != null) F.year = String(s.year);
      const y = s.year != null ? s.year : (String(s.m.year).replace(/\\s/g, '').match(/\\d+/) || [1])[0] * 1;
      const Ps = E.periods || [], per = (__bd.free ? null : Ps.find((p) => (p.eras || []).includes(s.m.at))) || Ps.find((p) => p.id !== '1001' && p.from <= y && y <= p.to) || Ps[0];
      const SK = (per.skills || []).map((x) => (typeof x === 'string' ? x : x.s));
      F.soul = s.soul; F.name = '试' + i; F.sex = ['女', '男', '自定义', '无性'][i % 4]; if (i % 4 === 2) F.sexOther = '不说'; if (i % 4) F.age = i % 8 === 3 ? '二十' : String(16 + i % 30); if (i % 5) F.height = (150 + i % 40) + 'cm'; if (i % 2) F.look = '银发，左眼角一颗痣';
      if (i % 2) F.world = '原来是城里的护士';
      const rid = (per.races || ['human'])[i % (per.races || ['human']).length]; F.race = rid; const R = (E.races || {})[rid];
      if (R && R.subs && R.subs.length && i % 2) { const S0 = R.subs[i % R.subs.length]; F.sub = S0.name; if (S0.kin && S0.kin.length && i % 3 === 0) F.kin = S0.kin[i % S0.kin.length].name; }
      if (i % 9 === 0) F.race2 = '半血，母亲是河边人';
      if (i % 23 === 5) { F.race = 'custom'; F.sub = ''; F.kin = ''; F.race2 = '石像鬼的远亲'; }
      F.tier = TL[i % TL.length]; F.statMode = i % 8 === 5 ? 'cap' : i % 3 ? 'even' : 'later';
      if (s.m.book === 'moon') { F.weapon = E.weapons[i % E.weapons.length].n; if (i % 2) F.style = '蓄斩'; F.marts = E.arts[i % E.arts.length].n; F.school = E.schools[i % E.schools.length].n; if (i % 4 === 1) { const ar = E.weapons.filter((w) => w.k === '甲'); if (ar.length) F.armor = ar[i % ar.length].n; } }
      else { if (i % 7) F.path = i % 11 === 0 ? '*' : BUILD.paths[i % BUILD.paths.length].name; if (F.path === '*') F.pathCustom = '剑与诗'; if (i % 2) F.weapon = '长戟'; if (i % 5 === 0) F.style = '游击'; }
      if (s.soul !== 'isekai') { const gs = __bd.gods().filter((g) => !g.off); F.goldN = i % 3 === 0 ? '-' : i % 3 === 1 && gs.length ? gs[i % gs.length].n : '*'; F.goldKnow = i % 2; }
      else { const G = __bd.giftPool(); if (i % 3) F.giftN = G.length ? G[i % G.length].n : ''; else if (i % 6 === 0) F.giftN = '-'; }
      ['S', 'P', 'A'].forEach((k, j) => { const p = __bd.pool(k); if (p.length && (i + j) % 4) F['star' + k] = p[(i * 7 + j) % p.length].id; });
      if (i % 13 === 0) { F.starS = '*'; F.scSn = '账页过目'; F.scSr = 'Epic'; F.scSd = '看过的账一页不忘，一天三回'; }
      if (i % 17 === 0) { F.starA = '*'; F.scAn = '压秤'; F.scAt = 'Active'; F.scAr = 'Legend'; F.scAd = '一句话压住价，冷却一天'; }
      if (i % 19 === 0) { F.starP = '*'; F.scPn = ''; F.scPd = ''; }
      if (i % 4) F.skills = [SK[i % SK.length], SK[(i + 3) % SK.length]].filter((x, k2, a) => x && a.indexOf(x) === k2); if (i % 5 === 0) F.skill2 = '想学会读术式';
      if (i % 3) F.oath = ['守序善良', '混乱中立', '中立邪恶'][i % 3]; if (i % 2) F.wishPick = '找回去的路'; else if (i % 3 === 0) F.wish = '活下去'; if (i % 6 === 0) F.extra = '想要一只狗';
      if (i % 2) F.wall = '北段'; if (i % 2) F.team = '灰鸦团'; F.grade = ['', '低档', '中档'][i % 3]; F.rank = ['', '风路', '月桂'][i % 3];
      F.sheet = { 姓或家: i % 2 ? '铁砧家' : '', 谁担保: i % 3 === 1 ? '书记' : '', 哪一家: i % 2 ? '城门边' : '', 从哪里来: i % 3 ? '雨城' : '', 户名: i % 2 ? '北街户' : '' };
      if (s.year != null && i % 2) F.place = '白碑下的酒馆';
      if (i % 7 === 3) { F.pcMode = 'preset'; if (i % 2) F.build = '修长紧实'; }
      if (i % 7 === 4) { F.pcMode = 'url'; F.art = 'https://example.com/a.png'; if (i % 2) F.face = 'https://example.com/f.png'; }
      if (i % 6 === 1 && !F.build) F.build = '结实敦厚';
      if (i % 4 === 1) F.entry = 'open'; else if (i % 4 === 3) F.entry = 'life';
      if (i % 5 === 2) F.opt = { diff: '困难', guard: '关闭', len: '小说', pace: '快速', tone: '史诗' }; else if (i % 5 === 4) F.opt = { len: '长', pace: '大纲', tone: '荒诞' };
      F._route = 'direct'; F._max = 11;
      if (s.life && s.soul !== 'isekai') {          // 翻前半生：五章各挑一样（有的留白、有的自己写），翻完照选的替后面几步先填，落到金血或者起点那一步
        F.lifeOn = true; const pk = {};
        const ks = ['birth', 'home', 'child', 'youth', 'depart'];
        ks.forEach((k, j) => { pk[k] = (i + j) % 3; });
        if (s.life === 'mix') { pk.child = null; pk.home = 'own'; }
        if (s.life === 'own') { pk.birth = 'own'; pk.youth = 'own'; pk.depart = 'own'; }
        if (s.life === 'blank') { pk.birth = null; pk.home = null; pk.child = null; pk.youth = null; pk.depart = null; }
        F._life = { i: 0, max: 4, picks: pk };
        F.lifeOwn = { home: { e: '家里开面包店，母亲一个人把我带大｜隔壁住着一个退下来的老兵', g: '偏力量、体魄 · 会：' + (SK[1] || SK[0] || '认路') + ' · 得了：一把旧面包刀' }, birth: { e: '生在河湾边上，那一年发过一场大水', g: '' }, youth: { e: '', g: '偏敏捷 · 会：' + (SK[0] || '认路') }, depart: { e: '替人送了一封信，走到路口没有回头', g: '从共鸣·寻音起步 · 得了：一枚旧铜扣' } };
        __bd.finish(); await idle();
      }
      await __bd.go(6); await idle(); await __bd.go(11); await idle();
      out.push({ id: s.id, cred: __bd.cred(), free: !!__bd.free, step: __bd.step, mode: __bd.mode });
    } catch (e) { out.push({ id: s.id, err: String(e && e.stack || e) }); }
  }
  return out;`;

async function runAll(url, tag) {
  const P = await open(1280, 800, { reduce: true, url: url + '?nogate=1&t=' + Date.now() });
  await P.until(`window.__tb && window.Shell && !document.getElementById('gate')`, 30000); await sleep(2500); await P.ev('__tb.skip(); return 1'); await sleep(900);
  await P.send('Page.bringToFront');
  const res = {}, list = LIMIT ? SC.slice(0, LIMIT) : SC;
  for (let k = 0; k < list.length; k += 25) {
    const part = await P.ev(RUN(list.slice(k, k + 25)));
    if (!part) { console.log(tag, '第', k, '批没跑完', P.errs.slice(-2)); continue; }
    for (const r of part) res[r.id] = r;
    process.stdout.write(`\r${tag} ${Math.min(k + 25, list.length)}/${list.length}`);
  }
  const src = await P.ev(`const sc = [...document.scripts].map((x) => x.src).find((u) => /shell\\.js/.test(u)); const t = sc ? await (await fetch(sc, { cache: 'no-store' })).text() : ''; return { src: sc || '', len: t.length, text: t }`);
  const errs = P.errs.filter((e) => !/favicon|Failed to load resource/.test(e));
  await P.close();
  process.stdout.write('\n');
  return { res, errs, sha: src ? crypto.createHash('sha1').update(src.text).digest('hex') : '', src: src ? src.src : '', len: src ? src.len : 0, list };
}
fs.mkdirSync(OUT, { recursive: true });
const NEW = await runAll(NEW_BASE, '改后');
const OLD = await runAll(OLD_BASE, '改前');
const sha = (s) => crypto.createHash('sha1').update(s).digest('hex').slice(0, 12);
let bad = 0, ok = 0, lifeN = 0, lifeLines = 0; const rows = [], groups = {};
for (const s of NEW.list) {
  const a = NEW.res[s.id], b = OLD.res[s.id], g = s.id[0];
  groups[g] = groups[g] || { n: 0, bad: 0 }; groups[g].n++;
  if (!a || !b || a.err || b.err) { bad++; groups[g].bad++; console.log(s.id, s.what, '✗ 没跑完', (a && a.err) || (b && b.err) || ''); rows.push([s.id, s.what, '没跑完', '', '']); continue; }
  const same = a.cred === b.cred;
  if (s.life) { lifeN++; if (/\n前半生·降生：/.test(a.cred)) lifeLines++; }
  if (!same) { bad++; groups[g].bad++; console.log(s.id, s.what, '✗ 不一样'); fs.writeFileSync(`${OUT}/${s.id}_改后.txt`, a.cred); fs.writeFileSync(`${OUT}/${s.id}_改前.txt`, b.cred); } else ok++;
  rows.push([s.id, s.what, same ? '一样' : '不一样', a.cred.length, sha(b.cred), sha(a.cred)]);
}
fs.writeFileSync(`${OUT}/对比表.tsv`, '编号\t场面\t结果\t字数\t改前sha1\t改后sha1\n' + rows.map((r) => r.join('\t')).join('\n') + '\n');
fs.writeFileSync(`${OUT}/改前凭证_全部.json`, JSON.stringify(NEW.list.map((s) => ({ id: s.id, what: s.what, cred: (OLD.res[s.id] || {}).cred || '' })), null, 1));
fs.writeFileSync(`${OUT}/改后凭证_全部.json`, JSON.stringify(NEW.list.map((s) => ({ id: s.id, what: s.what, cred: (NEW.res[s.id] || {}).cred || '' })), null, 1));
const GN = { L: '四本书每一条主线×三种魂', N: '此刻十处起点×三种魂', F: '自己报年份（三纪几个年份）×三种魂', S: '身穿从主线切到自己报年份', P: '翻前半生（挑牌、留白、自己写）' };
console.log(`\n一共 ${NEW.list.length} 份，一样 ${ok} 份，不一样或没跑完 ${bad} 份。`);
for (const g of Object.keys(groups)) console.log(`  ${GN[g] || g}：${groups[g].n} 份，不一样 ${groups[g].bad} 份`);
console.log(`  翻前半生那一组里凭证带着“前半生·降生：”那一节的 ${lifeLines}/${lifeN} 份`);
console.log(`改后的外壳 ${NEW.src} sha1 ${NEW.sha.slice(0, 12)}（${NEW.len} 字）；改前的对照 ${OLD.src} sha1 ${OLD.sha.slice(0, 12)}（${OLD.len} 字）；${NEW.sha === OLD.sha ? '两边是同一份外壳（还没改，或者对照页起错了）' : '两边是两份不同的外壳'}`);
const errs = NEW.errs.map((e) => '改后 ' + e).concat(OLD.errs.map((e) => '改前 ' + e));
console.log('控制台报错', errs.length, '条'); for (const e of errs.slice(0, 8)) console.log('  ', e);
await sleep(200); process.exitCode = bad || errs.length ? 1 : 0;
