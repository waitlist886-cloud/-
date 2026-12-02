/* 规则之书（12-03）：牌桌左上角那一枚点开，盖一层的整页。左边目录（章、组），右边正文；手机上目录收成抽屉。
   七章加一张名词表：入门（世界观速览的八节并在这一章头上）、规则、深处、世界、纪元、器物、真相。
   字在 common/data/rule/（底稿/规则之书/build_book.py 出）：index.json 一开就取（章、组、条名、别名、一句话、名词表），
   c_<章>.json 翻到那一章才取，头一回搜东西的时候在后台取齐；c_truth.json 点了第二道开关、确认过才取。
   图在 common/assets/rule/（底稿/门面/第二轮/规则之书/tools/gen_rule.py 出）：章题图 ban_<章>.webp、组徽 meds.webp、扉页 hero.webp、入口 tome.webp、封印两枚。
   图没出齐、条目没写完都照样开：题图的位置垫一层底色，组徽的位置是一个圈，没写的条是一块“这一条还在写”。
   剧透两道开关：头一道跟五本书、图书馆是同一个（C.spoil／C.setSpoil）；第二道（真相）只在这一层里，要点两回。
   老内核（安卓系统 WebView 七八十版）也要跑：不用 ?. 和 ??。
   用法：
     RuleBook.init({ host, A, spoil, setSpoil, onOpen, onClose })
     RuleBook.open([章键｜条名])；RuleBook.close()；RuleBook.isOpen()；RuleBook.syncSpoil()
     RuleBook.entryHTML(A)     入口那一枚钮里头的东西（外壳 shell.js 建钮的时候用，样子在 rulebook.css 的 #qrBtn .qb-tome） */
(function () {
  'use strict';
  var C = { host: null, A: null, spoil: function () { return false; }, setSpoil: function () {}, onOpen: function () {}, onClose: function () {} };
  var A = function (p) { return C.A ? C.A(p) : p; };
  var root = null, opened = false, closeT = 0, lastFocus = null;
  var IDX = null, ready = null, BODY = {}, FETCH = {}, truth = false, truthAsk = false;
  var view = { k: 'home' }, hist = [], qrCur = 0, searchT = 0, lastQ = '';
  var elToc, elMain, elSearch, elPop, elSpoil, elTruth, elBack;
  var TERM = null, TERM_RE = null;
  var reduced = function () { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var NUM = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十'];
  /* 界面上的字都在这张表里：底稿/规则之书/界面字/界面字.json，apply_ui.py apply 写进来。改字改那一份，别改这里。章的副题和介绍在 index.json 里。 */
  /*T<*/var TX = {
   "btn.sub": "开局引路，旅途备查",
   "top.slogan": "旅途有惑，随时翻看",
   "top.search": "搜规则、器物与名词……",
   "top.close": "合上",
   "top.back": "返回",
   "wait": "正在翻开书页……",
   "fail": "书页一时没翻开，先合上再点开试试。",
   "toc.home": "扉页",
   "gloss.sub": "查清陌生名词",
   "gloss.d": "路上碰见陌生的词，随时来这里查。每个词都有简短解释，点开还能去细讲它的条目。",
   "gloss.kicker": "附录",
   "gloss.lead": "共收了 {n} 个词，按拼音排列。点开就能跳去细讲它的条目。想直接找某个词，用顶上的搜索框更快。",
   "home.p1": "牌桌上的规则与奥尔德兰的风物，都收在这一册里。",
   "home.p2": "不必从头读完，路上碰见什么再翻也不迟。",
   "home.go": "初次落座，先从入门读起",
   "home.find": "直接搜一个词",
   "home.note": "全书共 {n} 条，现已写好 {m} 条，余下的书页还在陆续补齐。",
   "chap.kicker": "第{n}章",
   "gate.h": "留到旅途尽头，再推开这道门吧",
   "gate.p": "这里记着世界最深的底，讲太古的三纪发生了什么、十兆背后是什么、门的后面又是什么。先去路上走一遭，日后再翻开，滋味好得多。",
   "gate.open": "打开这一章",
   "gate.ask": "真要推门？谜底揭开就合不上了。",
   "gate.yes": "我想好了，打开",
   "gate.no": "先留着不看",
   "quick.h": "五分钟速览",
   "quick.hs": "共八节，读完就能开局",
   "quick.prev": "上一节",
   "quick.next": "下一节",
   "quick.more": "想细看各条，请往下翻",
   "group.n": "{n} 条",
   "group.fold": "，点名字展开",
   "group.up": "回到「{x}」",
   "e.alias": "别称：",
   "e.ex": "举个例子",
   "e.spoil": "剧透",
   "e.spoil.off": "这里收起了一段剧透。",
   "e.spoil.on": "打开剧透",
   "e.lock": "开启「{x}」后才能看这一条。",
   "e.lock.truth": "去「真相」那一章",
   "e.todo": "这一页还在续写中。",
   "e.loading": "正在翻到这一页……",
   "e.ext": "需装扩展：",
   "e.rel": "相关",
   "e.era": "年代",
   "e.can": "做得到什么",
   "e.origin": "来历",
   "pop.self": "细看这一条",
   "pop.from": "出自「{x}」",
   "s.h": "搜「{x}」",
   "s.count": "条目 {n} 条，名词 {m} 个",
   "s.none": "没找到相关内容。换个叫法试试吧，比如“护甲”“PV”“防御”是同一条。",
   "s.locked": "需先开启「{x}」。",
   "s.more": "还有 {n} 条，把词写细些吧。",
   "s.from": "出自 {x}"
  };/*>T*/
  var F = function (k, a) { var t = TX[k] == null ? '' : String(TX[k]); if (a) for (var x in a) if (Object.prototype.hasOwnProperty.call(a, x)) t = t.split('{' + x + '}').join(a[x]); return esc(t); };
  var IC = {
    search: '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.4 5.4"/>',
    menu: '<path d="M4 6.5h16M4 12h16M4 17.5h16"/>',
    back: '<path d="M14.5 5l-7 7 7 7"/>',
    lock: '<rect x="5.5" y="10.5" width="13" height="9.5" rx="1.6"/><path d="M8.4 10.5V8a3.6 3.6 0 0 1 7.2 0v2.5"/>',
    star: '<path d="M12 2.5l2 7.5 7.5 2-7.5 2-2 7.5-2-7.5-7.5-2 7.5-2z"/>',
    pen: '<path d="M4 20l1.2-4.6L16.4 4.2a1.7 1.7 0 0 1 2.4 0l1 1a1.7 1.7 0 0 1 0 2.4L8.6 18.8z"/><path d="M14.6 6l3.4 3.4"/>',
    ext: '<path d="M5 4.5h10a2 2 0 0 1 2 2V20l-3-2-3 2V6.5"/><path d="M5 4.5v13h6"/>',
    go: '<path d="M9.5 5l7 7-7 7"/>'
  };
  var ic = function (k, cls) { return '<svg class="rb-ic' + (cls ? ' ' + cls : '') + '" viewBox="0 0 24 24" aria-hidden="true">' + IC[k] + '</svg>'; };

  /* ---------- 取数据 ---------- */
  function getJSON(p) { return fetch(A(p)).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function load() {
    if (!ready) ready = getJSON('common/data/rule/index.json').then(function (d) { IDX = d; buildTerms(); return d; }).catch(function () { IDX = null; ready = null; return null; });
    return ready;
  }
  function chapKey(ci) { return IDX.chaps[ci].id; }
  function loadChap(ci) {
    var id = chapKey(ci);
    if (id === 'truth' && !truth) return Promise.resolve(null);
    if (BODY[id]) return Promise.resolve(BODY[id]);
    if (!FETCH[id]) {
      FETCH[id] = getJSON('common/data/rule/c_' + id + '.json').then(function (d) {
        BODY[id] = d.e || {};
        if (d.gloss && d.gloss.length) { IDX.gloss = IDX.gloss.concat(d.gloss); buildTerms(); }
        return BODY[id];
      }).catch(function () { FETCH[id] = null; return null; });
    }
    return FETCH[id];
  }
  function loadAll() { return Promise.all(IDX.chaps.map(function (c, i) { return loadChap(i); })); }
  function body(n) { var e = IDX.ents[n], b = BODY[chapKey(e.c)]; return b ? b[n] : null; }
  function locked(e) { return (e.t === 2 && !truth) || (e.t === 1 && !C.spoil()); }

  /* ---------- 名词：正文里头一回出现的带下划线，点一下出解释 ---------- */
  function buildTerms() {
    TERM = {};
    IDX.gloss.forEach(function (g) { if (g[0].length >= 2 && !TERM[g[0]]) TERM[g[0]] = { d: g[1], e: g[2] }; });
    IDX.ents.forEach(function (e, n) {
      if (e.n.length >= 2 && e.n.length <= 10 && !TERM[e.n]) TERM[e.n] = { e: n, self: 1 };
    });
    var keys = Object.keys(TERM).sort(function (a, b) { return b.length - a.length; });
    TERM_RE = keys.length ? new RegExp(keys.map(function (k) { return k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|'), 'g') : null;
  }
  function markTerms(box, own) {
    if (!TERM_RE || !box) return;
    var seen = {}, tw = document.createTreeWalker(box, NodeFilter.SHOW_TEXT, null, false), nodes = [], nd;
    while ((nd = tw.nextNode())) { if (!nd.parentNode.closest('u,th,h3,h4,button,a')) nodes.push(nd); }
    nodes.forEach(function (t) {
      var s = t.nodeValue, m, last = 0, frag = null;
      TERM_RE.lastIndex = 0;
      while ((m = TERM_RE.exec(s))) {
        var k = m[0], T = TERM[k];
        if (seen[k] || (T.self && T.e === own) || (T.self && locked(IDX.ents[T.e]))) continue;
        seen[k] = 1;
        if (!frag) frag = document.createDocumentFragment();
        if (m.index > last) frag.appendChild(document.createTextNode(s.slice(last, m.index)));
        var u = document.createElement('u'); u.className = 'rb-term'; u.setAttribute('data-term', k); u.tabIndex = 0; u.textContent = k;
        frag.appendChild(u); last = m.index + k.length;
      }
      if (frag) { if (last < s.length) frag.appendChild(document.createTextNode(s.slice(last))); t.parentNode.replaceChild(frag, t); }
    });
  }
  function showPop(u) {
    var k = u.getAttribute('data-term'), T = TERM[k];
    if (!T) return;
    var e = IDX.ents[T.e], txt = T.d || (e && e.s) || '';
    elPop.innerHTML = '<b>' + esc(k) + '</b><p>' + esc(txt) + '</p>'
      + (e && !locked(e) && e.w ? '<button type="button" data-go="' + T.e + '">' + (T.self ? F('pop.self') : F('pop.from', { x: e.n })) + ic('go') + '</button>' : '');
    elPop.hidden = false;
    var r = u.getBoundingClientRect(), R = root.getBoundingClientRect(), w = Math.min(340, R.width - 24);
    elPop.style.width = w + 'px';
    var x = Math.max(12, Math.min(R.width - w - 12, r.left - R.left + r.width / 2 - w / 2));
    var ph = elPop.offsetHeight, y = r.bottom - R.top + 8;
    if (y + ph > R.height - 10) y = Math.max(10, r.top - R.top - ph - 8);
    elPop.style.left = x + 'px'; elPop.style.top = y + 'px';
  }
  function hidePop() { if (elPop && !elPop.hidden) elPop.hidden = true; }

  /* ---------- 小件 ---------- */
  function med(cell, ch) {
    if (cell == null || !IDX.art.meds) return '<i class="rb-med rb-med0" aria-hidden="true">' + esc(ch || '') + '</i>';
    return '<i class="rb-med" aria-hidden="true" style="--mx:' + (cell % 8) + ';--my:' + Math.floor(cell / 8) + ';background-image:url(' + A('common/assets/rule/meds.webp') + ')"></i>';
  }
  function banner(c, cls) {
    var has = c.id === 'gloss' ? IDX.art.ban_gloss : c.ban;
    return '<div class="rb-ban ' + (cls || '') + (has ? '' : ' rb-ban0') + '">' + (has ? '<img alt="" src="' + A('common/assets/rule/ban_' + c.id + '.webp') + '">' : '') + '</div>';
  }
  function countW(ids) { var w = 0; ids.forEach(function (n) { w += IDX.ents[n].w; }); return w; }
  function chapIds(c) { var a = []; c.g.forEach(function (g) { a = a.concat(g.e); }); return a; }
  var GLOSS = { id: 'gloss', n: '名词表', sub: TX['gloss.sub'] || '' };

  /* ---------- 目录 ---------- */
  function renderToc() {
    var h = '<button type="button" class="rb-tc rb-home' + (view.k === 'home' ? ' on' : '') + '" data-v="home"><b>' + F('toc.home') + '</b></button>';
    IDX.chaps.forEach(function (c, ci) {
      var on = (view.k === 'chap' || view.k === 'group') && view.c === ci, tr = c.id === 'truth';
      if (tr) h += glossRow();
      h += '<div class="rb-tcw' + (on ? ' open' : '') + (tr ? ' rb-tr' : '') + '">'
        + '<button type="button" class="rb-tc' + (on && view.k === 'chap' ? ' on' : '') + '" data-v="chap" data-c="' + ci + '"><i>' + NUM[ci] + '</i><b>' + esc(c.n) + '</b><em>' + esc(c.sub) + '</em>' + (tr && !truth ? ic('lock', 'lk') : '') + '</button>';
      if (on && !(tr && !truth)) {
        h += '<div class="rb-tg">' + c.g.map(function (g, gi) {
          return '<button type="button" class="rb-tgi' + (view.k === 'group' && view.g === gi ? ' on' : '') + '" data-v="group" data-c="' + ci + '" data-g="' + gi + '"><span>' + esc(g.n) + '</span><small>' + g.e.length + '</small></button>';
        }).join('') + '</div>';
      }
      h += '</div>';
    });
    elToc.querySelector('.rb-tocin').innerHTML = h;
    function glossRow() { return '<button type="button" class="rb-tc' + (view.k === 'gloss' ? ' on' : '') + '" data-v="gloss"><i>词</i><b>名词表</b><em>' + esc(GLOSS.sub) + '</em></button>'; }
  }

  /* ---------- 扉页 ---------- */
  function renderHome() {
    var total = IDX.ents.length, w = countW(IDX.ents.map(function (e, i) { return i; }));
    var h = '<div class="rb-hero' + (IDX.art.hero ? '' : ' rb-hero0') + '">' + (IDX.art.hero ? '<img alt="" src="' + A('common/assets/rule/hero.webp') + '">' : '')
      + '<div class="rb-herot"><h1>规则之书</h1><p>' + F('home.p1') + '</p><p>' + F('home.p2') + '</p>'
      + '<div class="rb-heroa"><button type="button" class="rb-btn go" data-v="chap" data-c="0">' + F('home.go') + ic('go') + '</button><button type="button" class="rb-btn" data-a="focus">' + ic('search') + F('home.find') + '</button></div></div></div>';
    h += '<div class="rb-cards">';
    IDX.chaps.forEach(function (c, ci) {
      var ids = chapIds(c), tr = c.id === 'truth';
      if (tr) h += card(GLOSS, 'gloss', IDX.gloss.length + ' 个词', TX['gloss.d'] || '', '词');
      h += card(c, 'chap" data-c="' + ci, F('group.n', { n: ids.length }), c.d, NUM[ci], tr && !truth);
    });
    h += '</div>';
    if (w < total) h += '<p class="rb-note">' + ic('pen') + F('home.note', { n: total, m: w }) + '</p>';
    return h;
    function card(c, v, cnt, d, no, lk) {
      return '<button type="button" class="rb-card' + (lk ? ' lk' : '') + '" data-v="' + v + '">' + banner(c, 'sm') + '<span class="rb-cardt"><i>' + no + '</i><b>' + esc(c.n) + '</b><em>' + esc(c.sub) + '</em><small>' + cnt + '</small></span><span class="rb-cardd">' + esc(d) + '</span>' + (lk ? ic('lock', 'lk') : '') + '</button>';
    }
  }

  /* ---------- 一章 ---------- */
  function chapHead(c, ci, extra) {
    return '<header class="rb-ch">' + banner(c) + '<div class="rb-cht"><small>' + F('chap.kicker', { n: NUM[ci] }) + '</small><h1>' + esc(c.n) + '<em>' + esc(c.sub) + '</em></h1></div></header>' + (extra || '');
  }
  function renderChap(ci) {
    var c = IDX.chaps[ci];
    if (c.id === 'truth' && !truth) return chapHead(c, ci) + truthGate();
    var h = chapHead(c, ci, '<p class="rb-lead">' + esc(c.d) + '</p>');
    if (c.id === 'intro') h += quickHTML();
    h += '<div class="rb-gl">' + c.g.map(function (g, gi) {
      return '<section class="rb-g"><button type="button" class="rb-gh" data-v="group" data-c="' + ci + '" data-g="' + gi + '">' + med(g.m, g.n.charAt(0)) + '<b>' + esc(g.n) + '</b><small>' + F('group.n', { n: g.e.length }) + '</small>' + ic('go') + '</button><div class="rb-chips">'
        + g.e.map(function (n) { return chip(n, ci, gi); }).join('') + '</div></section>';
    }).join('') + '</div>';
    return h;
  }
  function chip(n, ci, gi) {
    var e = IDX.ents[n], lk = locked(e);
    return '<button type="button" class="rb-chip' + (e.w ? '' : ' todo') + (lk ? ' lk' : '') + '" data-v="group" data-c="' + ci + '" data-g="' + gi + '" data-e="' + n + '">' + (lk ? ic('lock') : '') + esc(e.n) + '</button>';
  }
  function truthGate() {
    return '<div class="rb-gate">' + (IDX.art.seal_truth ? '<img alt="" src="' + A('common/assets/rule/seal_truth.webp') + '">' : ic('lock', 'big'))
      + '<h2>' + F('gate.h') + '</h2><p>' + F('gate.p') + '</p>'
      + (truthAsk ? '<p class="rb-ask">' + F('gate.ask') + '</p><div class="rb-heroa"><button type="button" class="rb-btn go" data-a="truth-yes">' + F('gate.yes') + '</button><button type="button" class="rb-btn" data-a="truth-no">' + F('gate.no') + '</button></div>'
        : '<div class="rb-heroa"><button type="button" class="rb-btn" data-a="truth-ask">' + ic('lock') + F('gate.open') + '</button></div>') + '</div>';
  }
  /* 世界观速览的八节并在入门这一章头上（quickref.js 的 SECS，样子照它自己的 quickref.css） */
  function quickHTML() {
    var Q = window.QuickRef && window.QuickRef.secs;
    if (!Q || !Q.length) return '';
    return '<section class="rb-qr"><h2 class="rb-h2">' + ic('star') + F('quick.h') + '<small>' + F('quick.hs') + '</small></h2><div class="rb-qtabs" role="tablist">'
      + Q.map(function (s, i) { return '<button type="button" role="tab" class="rb-qtab' + (i === qrCur ? ' on' : '') + '" data-q="' + i + '"><i>' + NUM[i] + '</i>' + esc(s.t) + '</button>'; }).join('')
      + '</div><div id="qr" class="qr-embed"><div class="qr-main"><section class="qr-sec"><h2><i aria-hidden="true"></i>' + esc(Q[qrCur].t) + (Q[qrCur].sub ? '<small>' + esc(Q[qrCur].sub) + '</small>' : '') + '</h2>' + Q[qrCur].html() + '</section></div></div>'
      + '<div class="rb-qft"><button type="button" class="rb-btn" data-q="' + (qrCur - 1) + '"' + (qrCur ? '' : ' disabled') + '>' + ic('back') + F('quick.prev') + '</button><span>' + (qrCur + 1) + ' / ' + Q.length + '</span><button type="button" class="rb-btn' + (qrCur < Q.length - 1 ? ' go' : '') + '" data-q="' + (qrCur + 1) + '"' + (qrCur < Q.length - 1 ? '' : ' disabled') + '>' + F('quick.next') + ic('go') + '</button></div></section>'
      + '<h2 class="rb-h2">' + ic('pen') + F('quick.more') + '</h2>';
  }

  /* ---------- 一组：这一组的条一条一条排下去；器物多，先收着，点开才展开 ---------- */
  function renderGroup(ci, gi) {
    var c = IDX.chaps[ci], g = c.g[gi], fold = c.id === 'relic';
    var h = '<nav class="rb-crumb"><button type="button" data-v="chap" data-c="' + ci + '">' + esc(c.n) + '</button><span>›</span><b>' + esc(g.n) + '</b></nav>'
      + '<header class="rb-ghd">' + med(g.m, g.n.charAt(0)) + '<div><h1>' + esc(g.n) + '</h1><p>' + esc(c.n) + ' · ' + F('group.n', { n: g.e.length }) + (fold ? F('group.fold') : '') + '</p></div></header>';
    if (!fold && g.e.length > 3) h += '<div class="rb-chips idx">' + g.e.map(function (n) { var e = IDX.ents[n]; return '<button type="button" class="rb-chip' + (e.w ? '' : ' todo') + '" data-j="' + n + '">' + esc(e.n) + '</button>'; }).join('') + '</div>';
    h += '<div class="rb-es' + (fold ? ' fold' : '') + '">' + g.e.map(function (n) { return entryHTML(n, fold); }).join('') + '</div>';
    h += pager(ci, gi);
    return h;
  }
  function pager(ci, gi) {
    var c = IDX.chaps[ci], p = c.g[gi - 1], n = c.g[gi + 1];
    return '<div class="rb-pg">' + (p ? '<button type="button" class="rb-btn" data-v="group" data-c="' + ci + '" data-g="' + (gi - 1) + '">' + ic('back') + esc(p.n) + '</button>' : '<span></span>')
      + (n ? '<button type="button" class="rb-btn go" data-v="group" data-c="' + ci + '" data-g="' + (gi + 1) + '">' + esc(n.n) + ic('go') + '</button>' : '<button type="button" class="rb-btn" data-v="chap" data-c="' + ci + '">' + F('group.up', { x: c.n }) + '</button>') + '</div>';
  }
  function entryHTML(n, fold) {
    var e = IDX.ents[n], b = body(n), lk = locked(e);
    var head = '<h3>' + (fold ? '<button type="button" class="rb-eh" data-x="' + n + '" aria-expanded="false">' : '') + '<span>' + esc(e.n) + '</span>'
      + (e.k ? '<em class="rk rk-' + esc(String(e.k).toLowerCase().replace(/[^a-z]/g, '')) + '">' + esc(e.k) + '</em>' : '')
      + (e.t === 1 ? '<em class="tg sp">剧透</em>' : e.t === 2 ? '<em class="tg tr">真相</em>' : '')
      + (fold ? '<small>' + esc(lk ? '' : (e.s || (b && b.s) || '')) + '</small>' + ic('go', 'ar') + '</button>' : '') + '</h3>';
    var art = '<article class="rb-e' + (fold ? ' fold' : '') + '" id="rb-e' + n + '" data-n="' + n + '">' + head;
    if (lk) return art + '<div class="rb-eb"><div class="rb-lock">' + ic('lock') + '<span>' + F('e.lock', { x: e.t === 2 ? '真相' : '剧透' }) + '</span><button type="button" class="rb-btn" data-a="' + (e.t === 2 ? 'truth-go' : 'spoil-on') + '">' + (e.t === 2 ? F('e.lock.truth') : F('e.spoil.on')) + '</button></div></div></article>';
    if (!e.w || !b) return art + '<div class="rb-eb"><div class="rb-todo">' + ic('pen') + '<span>' + (e.w ? F('e.loading') : F('e.todo')) + '</span></div></div></article>';
    var s = e.s || b.s || '';
    var h = '<div class="rb-eb">';
    if (e.a && e.a.length) h += '<p class="rb-al">' + F('e.alias') + e.a.map(esc).join('、') + '</p>';
    if (s && !fold) h += '<p class="rb-one">' + esc(s) + '</p>';
    if (e.k) {
      if (b.era) h += '<p class="rb-era"><b>' + F('e.era') + '</b>' + esc(b.era) + '</p>';
      h += '<div class="rb-body"><h4>' + F('e.can') + '</h4>' + (b.b || '') + (b.o ? '<h4>' + F('e.origin') + '</h4>' + b.o : '') + '</div>';
    } else {
      h += '<div class="rb-body">' + (b.b || '') + '</div>';
      if (b.e) h += '<div class="rb-ex"><b>' + F('e.ex') + '</b>' + b.e + '</div>';
    }
    if (b.sp) h += C.spoil() ? '<div class="rb-sp"><b>' + F('e.spoil') + '</b>' + b.sp + '</div>' : '<div class="rb-sp off">' + ic('lock') + '<span>' + F('e.spoil.off') + '</span><button type="button" class="rb-btn" data-a="spoil-on">' + F('e.spoil.on') + '</button></div>';
    if (e.x) h += '<p class="rb-ext">' + ic('ext') + F('e.ext') + esc(e.x) + '</p>';
    if (b.r && b.r.length) h += '<div class="rb-rel"><b>' + F('e.rel') + '</b>' + b.r.map(function (j) { var r = IDX.ents[j]; return '<button type="button" class="rb-chip" data-go="' + j + '">' + (locked(r) ? ic('lock') : '') + esc(r.n) + '</button>'; }).join('') + '</div>';
    return art + h + '</div></article>';
  }

  /* ---------- 名词表 ---------- */
  var AZ = 'ABCDEFGHJKLMNOPQRSTWXYZ', AZC = '阿芭擦搭蛾发噶哈击喀垃妈拿哦啪期然撒塌挖昔压匝';
  function initial(s) {
    var ch = s.charAt(0);
    if (/[A-Za-z]/.test(ch)) return ch.toUpperCase();
    if (/[0-9]/.test(ch)) return '#';
    try {
      for (var i = AZ.length - 1; i >= 0; i--) if (ch.localeCompare(AZC.charAt(i), 'zh-Hans-CN') >= 0) return AZ.charAt(i);
    } catch (x) { /* 老内核不认 */ }
    return '#';
  }
  function renderGloss() {
    var list = IDX.gloss.slice().sort(function (a, b) { try { return a[0].localeCompare(b[0], 'zh-Hans-CN'); } catch (x) { return a[0] < b[0] ? -1 : 1; } });
    var by = {}, keys = [];
    list.forEach(function (g) { var k = initial(g[0]); if (!by[k]) { by[k] = []; keys.push(k); } by[k].push(g); });
    keys.sort();
    var h = '<header class="rb-ch">' + banner(GLOSS) + '<div class="rb-cht"><small>' + F('gloss.kicker') + '</small><h1>名词表<em>' + esc(GLOSS.sub) + '</em></h1></div></header>'
      + '<p class="rb-lead">' + F('gloss.lead', { n: list.length }) + '</p>'
      + '<div class="rb-az">' + keys.map(function (k) { return '<button type="button" data-az="' + k + '">' + k + '</button>'; }).join('') + '</div>';
    keys.forEach(function (k) {
      h += '<section class="rb-gs" id="rb-az-' + (k === '#' ? '0' : k) + '"><h2>' + k + '</h2><dl>' + by[k].map(function (g) {
        var e = IDX.ents[g[2]];
        return '<div><dt>' + esc(g[0]) + '</dt><dd>' + esc(g[1]) + (e && !locked(e) ? '<button type="button" data-go="' + g[2] + '">' + esc(e.n) + ic('go') + '</button>' : '') + '</dd></div>';
      }).join('') + '</dl></section>';
    });
    return h;
  }

  /* ---------- 检索：标题、别名、一句话、正文、名词 ---------- */
  var PLAIN = {};
  function plain(n) {
    if (PLAIN[n] != null) return PLAIN[n];
    var b = body(n);
    if (!b) return '';
    var d = document.createElement('div');
    d.innerHTML = (b.b || '') + (b.o || '') + (b.e || '');
    return (PLAIN[n] = d.textContent || '');
  }
  function hl(s, q) {
    var i = s.toLowerCase().indexOf(q);
    if (i < 0) return esc(s);
    return esc(s.slice(0, i)) + '<mark>' + esc(s.slice(i, i + q.length)) + '</mark>' + esc(s.slice(i + q.length));
  }
  function snip(s, q) {
    var i = s.toLowerCase().indexOf(q);
    if (i < 0) return '';
    var a = Math.max(0, i - 18), b = Math.min(s.length, i + q.length + 42);
    return (a ? '…' : '') + hl(s.slice(a, b), q) + (b < s.length ? '…' : '');
  }
  function search(q0) {
    var q = q0.trim().toLowerCase(), res = [], gl = [];
    if (!q) return null;
    IDX.ents.forEach(function (e, n) {
      var sc = 0, why = '', nm = e.n.toLowerCase(), lk = locked(e);
      if (nm === q) sc = 100; else if (nm.indexOf(q) === 0) sc = 80; else if (nm.indexOf(q) >= 0) sc = 60;
      if (!sc && e.a) { for (var i = 0; i < e.a.length; i++) if (e.a[i].toLowerCase().indexOf(q) >= 0) { sc = e.a[i].toLowerCase() === q ? 75 : 50; why = '又叫 ' + hl(e.a[i], q); break; } }
      if (!sc && !lk && e.s && e.s.toLowerCase().indexOf(q) >= 0) { sc = 30; why = snip(e.s, q); }
      if (!sc && !lk && e.w) { var p = plain(n); if (p && p.toLowerCase().indexOf(q) >= 0) { sc = 10; why = snip(p, q); } }
      if (sc) res.push({ n: n, sc: sc + (e.w ? 0 : -5), why: why });
    });
    IDX.gloss.forEach(function (g) {
      var k = g[0].toLowerCase(), sc = k === q ? 100 : k.indexOf(q) === 0 ? 80 : k.indexOf(q) >= 0 ? 60 : g[1].toLowerCase().indexOf(q) >= 0 ? 15 : 0;
      if (sc) gl.push({ g: g, sc: sc });
    });
    res.sort(function (a, b) { return b.sc - a.sc || a.n - b.n; });
    gl.sort(function (a, b) { return b.sc - a.sc; });
    return { q: q, ents: res, gloss: gl };
  }
  function renderSearch(q0) {
    var R = search(q0);
    if (!R) return renderHome();
    var h = '<header class="rb-sh"><h1>' + ic('search') + F('s.h', { x: q0.trim() }) + '</h1><p>' + (R.ents.length + R.gloss.length ? F('s.count', { n: R.ents.length, m: R.gloss.length }) : F('s.none')) + '</p></header>';
    var groups = [['规则', [0, 1, 2, 3]], ['纪元', [4]], ['器物', [5]], ['真相', [6]]];
    groups.forEach(function (G) {
      var rows = R.ents.filter(function (r) { return G[1].indexOf(IDX.ents[r.n].c) >= 0; });
      if (!rows.length) return;
      h += '<section class="rb-sr"><h2>' + G[0] + '<small>' + rows.length + '</small></h2>' + rows.slice(0, 40).map(function (r) {
        var e = IDX.ents[r.n], c = IDX.chaps[e.c], lk = locked(e);
        return '<button type="button" class="rb-sri' + (e.w ? '' : ' todo') + '" data-go="' + r.n + '"><b>' + (lk ? ic('lock') : '') + hl(e.n, R.q) + '</b><em>' + esc(c.n) + ' · ' + esc(c.g[e.g].n) + '</em><span>'
          + (lk ? F('s.locked', { x: e.t === 2 ? '真相' : '剧透' }) : !e.w ? F('e.todo') : (r.why || esc(e.s || ''))) + '</span></button>';
      }).join('') + (rows.length > 40 ? '<p class="rb-more">' + F('s.more', { n: rows.length - 40 }) + '</p>' : '') + '</section>';
    });
    if (R.gloss.length) {
      h += '<section class="rb-sr"><h2>名词<small>' + R.gloss.length + '</small></h2>' + R.gloss.slice(0, 40).map(function (r) {
        var e = IDX.ents[r.g[2]];
        return '<button type="button" class="rb-sri gl" data-go="' + r.g[2] + '"><b>' + hl(r.g[0], R.q) + '</b><em>' + (e ? F('s.from', { x: e.n }) : '') + '</em><span>' + hl(r.g[1], R.q) + '</span></button>';
      }).join('') + '</section>';
    }
    return h;
  }

  /* ---------- 换页 ---------- */
  function same(a, b) { return a.k === b.k && a.c === b.c && a.g === b.g && a.q === b.q; }
  function show(v, opt) {
    opt = opt || {};
    if (!IDX) return;
    hidePop();
    if (!opt.back && !opt.keep && (!same(view, v) || opt.e != null) && view.k !== 'search') { hist.push({ v: view, y: elMain.scrollTop }); if (hist.length > 40) hist.shift(); }
    view = v;
    root.classList.remove('rb-drawer');
    elBack.disabled = !hist.length;
    var need = v.k === 'group' || v.k === 'chap' ? loadChap(v.c) : v.k === 'search' ? loadAll() : Promise.resolve();
    paint(opt);
    need.then(function () { if (same(view, v) && (v.k === 'group' || v.k === 'search')) paint({ keep: 1, e: opt.e, y: opt.y, again: 1 }); });
  }
  function paint(opt) {
    var v = view, h = v.k === 'home' ? renderHome() : v.k === 'chap' ? renderChap(v.c) : v.k === 'group' ? renderGroup(v.c, v.g) : v.k === 'gloss' ? renderGloss() : renderSearch(v.q);
    var keepY = opt.again ? elMain.scrollTop : 0;
    elMain.innerHTML = '<div class="rb-page rb-v-' + v.k + (opt.again || reduced() ? '' : ' rb-in') + '">' + h + '</div>';
    renderToc();
    if (v.k === 'group') {
      [].forEach.call(elMain.querySelectorAll('.rb-e:not(.fold)'), function (a) { markTerms(a.querySelector('.rb-body'), +a.getAttribute('data-n')); });
      if (opt.e != null) { var t = elMain.querySelector('#rb-e' + opt.e); if (t) { if (t.classList.contains('fold')) unfold(t, true); elMain.scrollTop = Math.max(0, t.offsetTop - 12); t.classList.add('hit'); return; } }
    }
    elMain.scrollTop = opt.y != null ? opt.y : keepY;
  }
  function unfold(a, on) {
    var btn = a.querySelector('.rb-eh'), open = on == null ? !a.classList.contains('open') : on;
    a.classList.toggle('open', open);
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open && !a.getAttribute('data-ok')) { a.setAttribute('data-ok', '1'); markTerms(a.querySelector('.rb-body'), +a.getAttribute('data-n')); }
  }
  function goEntry(n) {
    var e = IDX.ents[n];
    if (!e) return;
    if (e.t === 2 && !truth) { show({ k: 'chap', c: e.c }); return; }
    elSearch.value = ''; lastQ = '';
    show({ k: 'group', c: e.c, g: e.g }, { e: n });
  }
  function back() {
    var p = hist.pop();
    if (!p) return;
    if (p.v.k === 'chap' && IDX.chaps[p.v.c].id === 'truth' && !truth) truthAsk = false;
    elSearch.value = p.v.k === 'search' ? p.v.q : '';
    show(p.v, { back: 1, y: p.y });
  }
  function setSpoil(on) {
    try { C.setSpoil(!!on); } catch (x) { /* 外头的事 */ }
    syncSpoil();
  }
  function syncSpoil() {
    if (!root) return;
    var on = !!C.spoil();
    elSpoil.setAttribute('aria-pressed', on ? 'true' : 'false'); elSpoil.classList.toggle('on', on);
    elTruth.setAttribute('aria-pressed', truth ? 'true' : 'false'); elTruth.classList.toggle('on', truth);
    PLAIN = {};
    if (IDX && opened) paint({ again: 1 });
  }
  function setTruth(on) {
    truth = !!on; truthAsk = false;
    if (truth) loadChap(IDX.chaps.length - 1).then(function () { syncSpoil(); });
    else {
      if ((view.k === 'group' || view.k === 'chap') && IDX.chaps[view.c].id === 'truth') view = { k: 'chap', c: view.c };
      syncSpoil();
    }
  }

  /* ---------- 搭架子 ---------- */
  function build() {
    root = document.createElement('div');
    root.id = 'rb'; root.hidden = true;
    root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', '规则之书');
    root.innerHTML = '<div class="rb-wrap">'
      + '<div class="rb-top"><button type="button" class="rb-tb rb-menu" data-a="drawer" aria-label="目录">' + ic('menu') + '</button>'
      + '<button type="button" class="rb-tb rb-bk" data-a="back" aria-label="回上一页" disabled>' + ic('back') + '<span>' + F('top.back') + '</span></button>'
      + '<div class="rb-ti"><b>规则之书</b><span>' + F('top.slogan') + '</span></div>'
      + '<label class="rb-search">' + ic('search') + '<input type="search" placeholder="' + F('top.search') + '" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="搜规则之书"><button type="button" class="rb-sx" data-a="clear" aria-label="清掉" hidden>×</button></label>'
      + '<div class="rb-sw"><button type="button" class="rb-tog" data-a="spoil" aria-pressed="false"><i></i><span>剧透</span></button><button type="button" class="rb-tog tr" data-a="truth" aria-pressed="false"><i></i><span>真相</span></button></div>'
      + '<button type="button" class="rb-x" data-a="close" aria-label="合上规则之书"><i aria-hidden="true">×</i><span>' + F('top.close') + '</span></button></div>'
      + '<nav class="rb-toc" aria-label="目录"><div class="rb-tocin"></div></nav>'
      + '<div class="rb-shade" data-a="drawer-off"></div>'
      + '<main class="rb-main" tabindex="-1"><div class="rb-page"><p class="rb-wait">' + F('wait') + '</p></div></main>'
      + '<div class="rb-pop" hidden></div>'
      + '</div>';
    (C.host || document.body).appendChild(root);
    elToc = root.querySelector('.rb-toc'); elMain = root.querySelector('.rb-main'); elSearch = root.querySelector('.rb-search input');
    elPop = root.querySelector('.rb-pop'); elBack = root.querySelector('.rb-bk');
    elSpoil = root.querySelector('.rb-tog:not(.tr)'); elTruth = root.querySelector('.rb-tog.tr');
    var sx = root.querySelector('.rb-sx');

    root.addEventListener('click', function (e) {
      var t0 = e.target, t = t0 && t0.closest ? t0.closest('[data-a],[data-v],[data-go],[data-j],[data-x],[data-q],[data-az],u.rb-term') : null;
      if (!t || !IDX && !(t.getAttribute('data-a') === 'close')) { if (!t0.closest || !t0.closest('.rb-pop')) hidePop(); return; }
      if (t.classList.contains('rb-term')) { showPop(t); return; }
      if (!t.closest('.rb-pop')) hidePop();
      var a = t.getAttribute('data-a'), v = t.getAttribute('data-v');
      if (t.disabled) return;
      if (a === 'close') close();
      else if (a === 'back') back();
      else if (a === 'drawer') root.classList.toggle('rb-drawer');
      else if (a === 'drawer-off') root.classList.remove('rb-drawer');
      else if (a === 'focus') { try { elSearch.focus(); } catch (x) { /* 不要紧 */ } }
      else if (a === 'clear') { elSearch.value = ''; sx.hidden = true; onSearch(true); try { elSearch.focus(); } catch (x) { /* 不要紧 */ } }
      else if (a === 'spoil') setSpoil(!C.spoil());
      else if (a === 'spoil-on') setSpoil(true);
      else if (a === 'truth') { if (truth) setTruth(false); else { truthAsk = true; show({ k: 'chap', c: IDX.chaps.length - 1 }); } }
      else if (a === 'truth-go') { truthAsk = false; show({ k: 'chap', c: IDX.chaps.length - 1 }); }
      else if (a === 'truth-ask') { truthAsk = true; paint({ again: 1 }); }
      else if (a === 'truth-no') { truthAsk = false; paint({ again: 1 }); }
      else if (a === 'truth-yes') setTruth(true);
      else if (v) {
        elSearch.value = ''; sx.hidden = true; lastQ = '';
        if (v === 'home') show({ k: 'home' });
        else if (v === 'gloss') show({ k: 'gloss' });
        else if (v === 'chap') { if (IDX.chaps[+t.getAttribute('data-c')].id === 'truth' && !truth) truthAsk = false; show({ k: 'chap', c: +t.getAttribute('data-c') }); }
        else if (v === 'group') show({ k: 'group', c: +t.getAttribute('data-c'), g: +t.getAttribute('data-g') }, t.getAttribute('data-e') != null ? { e: +t.getAttribute('data-e') } : null);
      }
      else if (t.getAttribute('data-go') != null) goEntry(+t.getAttribute('data-go'));
      else if (t.getAttribute('data-j') != null) { var j = elMain.querySelector('#rb-e' + t.getAttribute('data-j')); if (j) scrollToEl(j); }
      else if (t.getAttribute('data-x') != null) unfold(t.closest('.rb-e'));
      else if (t.getAttribute('data-q') != null) { var Q = window.QuickRef.secs; qrCur = Math.max(0, Math.min(Q.length - 1, +t.getAttribute('data-q'))); var y = elMain.scrollTop; paint({ again: 1 }); elMain.scrollTop = y; }
      else if (t.getAttribute('data-az') != null) { var z = t.getAttribute('data-az'), s = elMain.querySelector('#rb-az-' + (z === '#' ? '0' : z)); if (s) scrollToEl(s); }
    });
    function scrollToEl(el) {
      var y = Math.max(0, el.offsetTop - 12);
      try { elMain.scrollTo({ top: y, behavior: reduced() ? 'auto' : 'smooth' }); } catch (x) { elMain.scrollTop = y; }
      el.classList.remove('hit'); void el.offsetWidth; el.classList.add('hit');
    }
    function onSearch(now) {
      clearTimeout(searchT);
      searchT = setTimeout(function () {
        if (!IDX) return;
        var q = elSearch.value;
        sx.hidden = !q;
        if (q.trim() === lastQ) return;
        lastQ = q.trim();
        if (!lastQ) { if (view.k === 'search') { var p = hist.pop(); show(p ? p.v : { k: 'home' }, { back: 1, y: p ? p.y : 0 }); } return; }
        if (view.k !== 'search') { hist.push({ v: view, y: elMain.scrollTop }); }
        show({ k: 'search', q: lastQ }, { keep: 1 });
      }, now ? 0 : 110);
    }
    elSearch.addEventListener('input', function () { onSearch(); });
    elSearch.addEventListener('focus', function () { if (IDX) loadAll(); });
    elMain.addEventListener('scroll', hidePop, { passive: true });
    root.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target && e.target.classList && e.target.classList.contains('rb-term')) { e.preventDefault(); showPop(e.target); } });
    /* 底下是牌桌：这一层上的指针、滚轮都不往下传 */
    ['pointerdown', 'pointerup', 'pointermove', 'wheel', 'touchstart', 'touchmove', 'touchend', 'click', 'keyup'].forEach(function (ev) { root.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
    window.addEventListener('keydown', onKey, true);
  }
  function onKey(e) {
    if (!opened) return;
    var k = e.key, inField = e.target === elSearch, used = true;
    if (k === 'Escape' || k === 'Esc') {
      if (!elPop.hidden) hidePop();
      else if (root.classList.contains('rb-drawer')) root.classList.remove('rb-drawer');
      else if (elSearch.value) { elSearch.value = ''; elSearch.dispatchEvent(new Event('input')); }
      else close();
    } else if (k === '/' && !inField) { try { elSearch.focus(); } catch (x) { /* 不要紧 */ } }
    else if (k === 'Tab') {          /* 焦点留在这一层里 */
      var f = [].slice.call(root.querySelectorAll('button:not([disabled]),input,u.rb-term')).filter(function (b) { return b.offsetParent !== null; });
      if (f.length) {
        var a = document.activeElement, at = f.indexOf(a);
        if (e.shiftKey && at <= 0) f[f.length - 1].focus();
        else if (!e.shiftKey && (at < 0 || at === f.length - 1)) f[0].focus();
        else used = false;
      }
    } else { used = false; e.stopPropagation(); }
    if (used) { e.preventDefault(); e.stopPropagation(); }
  }

  function init(cfg) {
    if (cfg) for (var k in cfg) if (Object.prototype.hasOwnProperty.call(cfg, k)) C[k] = cfg[k];
    if (!root) build();
    return api;
  }
  function open(target) {
    if (!root) build();
    clearTimeout(closeT);
    if (!opened) {
      opened = true; lastFocus = document.activeElement;
      root.hidden = false;
      try { C.onOpen(); } catch (x) { /* 外头的事 */ }
      void root.offsetWidth; root.classList.add('rb-on');
    }
    load().then(function (d) {
      if (!d) { elMain.innerHTML = '<div class="rb-page"><p class="rb-wait">' + F('fail') + '</p></div>'; return; }
      syncSpoil();
      if (target != null) {
        var ci = -1;
        d.chaps.forEach(function (c, i) { if (c.id === target) ci = i; });
        if (ci >= 0) { show({ k: 'chap', c: ci }); return; }
        for (var n = 0; n < d.ents.length; n++) if (d.ents[n].n === target) { goEntry(n); return; }
      }
      show(view, { keep: 1 });
    });
    try { root.querySelector('.rb-x').focus({ preventScroll: true }); } catch (x) { /* 老内核不认这个参数 */ }
  }
  function close() {
    if (!opened) return;
    opened = false; root.classList.remove('rb-on', 'rb-drawer'); hidePop();
    closeT = setTimeout(function () { if (!opened) root.hidden = true; }, reduced() ? 0 : 320);
    try { C.onClose(); } catch (x) { /* 外头的事 */ }
    var f = lastFocus; lastFocus = null;
    if (f && f.focus && document.contains(f)) { try { f.focus({ preventScroll: true }); } catch (x) { /* 不要紧 */ } }
  }

  var api = {
    init: init, open: open, close: close, syncSpoil: syncSpoil,
    isOpen: function () { return opened; },
    view: function () { return view; },
    data: function () { return IDX; },
    entryHTML: function (Afn) {
      var src = (Afn || A)('common/assets/rule/tome.webp');
      return '<span class="qb-tome" aria-hidden="true"><img alt="" src="' + src + '" onerror="this.parentNode.className=\'qb-tome qb-tome0\';this.remove()"></span><span class="qb-t"><b>规则之书</b><em>' + F('btn.sub') + '</em></span>';
    }
  };
  window.RuleBook = api;
})();
