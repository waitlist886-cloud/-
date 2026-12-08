/* 更新日记（12-07）：牌桌上一枚小签点开，盖一层的整页。一条时间轴，最新在上，按日期分组，标签带颜色，顶上一排筛选。
   字在 common/data/changelog.json（底稿/门面/更新日记/build_log.py 从 日记.md 出），init 的时候就取（十来 KB），取到了把最新那一天写到入口上。
   最新一天默认摊开，更早的每天一行（日期、几条、头一条的字），点开看全；“全部摊开”一下摊开、再点收起。
   门面在日里的沙箱里没有本地存储：不记看没看过，不自动弹。老内核（安卓系统 WebView 七八十版）也要跑：不用 ?. 和 ??。
   用法：
     ChangeLog.init({ host, A, entry, onOpen, onClose })     entry 是外壳建的那一枚钮（取到数据以后往它里头写最新的日期）
     ChangeLog.open()；ChangeLog.close()；ChangeLog.isOpen()；ChangeLog.data()；ChangeLog.filter([标签｜'all'])；ChangeLog.toggle(日期)
     ChangeLog.entryHTML()     入口那一枚钮里头的东西（样子在 changelog.css 的 #clBtn） */
(function () {
  'use strict';
  var C = { host: null, A: null, entry: null, onOpen: function () {}, onClose: function () {} };
  var A = function (p) { return C.A ? C.A(p) : p; };
  var root = null, opened = false, closeT = 0, lastFocus = null;
  var D = null, ready = null, filt = 'all', openSet = {}, touched = false;
  var elMain, elList, elFilt, elAll;
  var TAG = { '本体': 'core', '模组': 'mod', '门面': 'front', '立绘': 'art', '修复': 'fix' };
  var WEEK = ['日', '一', '二', '三', '四', '五', '六'];
  var reduced = function () { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  /* 正文里的「」和【】稍稍提亮（模组名、口令） */
  var rich = function (s) { return esc(s).replace(/「([^」]{1,20})」/g, '<b class="cl-q">「$1」</b>').replace(/【([^】]{1,20})】/g, '<b class="cl-k">【$1】</b>'); };
  var parts = function (d) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(d || ''); return m ? [+m[1], +m[2], +m[3]] : null; };
  var dLong = function (d) { var p = parts(d); return p ? p[1] + '月' + p[2] + '日' : d; };
  var dShort = function (d) { var p = parts(d); return p ? (p[1] < 10 ? '0' : '') + p[1] + '·' + (p[2] < 10 ? '0' : '') + p[2] : d; };
  var dWeek = function (d) { var p = parts(d); if (!p) return ''; try { return '星期' + WEEK[new Date(p[0], p[1] - 1, p[2]).getDay()]; } catch (x) { return ''; } };

  function load() {
    if (ready) return ready;
    ready = fetch(A('common/data/changelog.json')).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { D = d && d.days ? d : null; syncEntry(); return D; })
      .catch(function () { ready = null; return null; });
    return ready;
  }
  function syncEntry() {
    var e = C.entry, em = e && e.querySelector('.qb-t em');
    if (!em || !D || !D.latest) return;
    em.textContent = '最新 ' + dShort(D.latest);
    try { e.setAttribute('aria-label', '更新日记：最新一回在 ' + dLong(D.latest)); } catch (x) { /* 不要紧 */ }
  }

  /* ---------- 画 ---------- */
  function itemsOf(day) { return filt === 'all' ? day.items : day.items.filter(function (it) { return it.t === filt; }); }
  function chip(t) { return '<span class="cl-tag t-' + (TAG[t] || 'core') + '">' + esc(t) + '</span>'; }
  function render() {
    if (!D) return;
    var html = '', shown = 0, latest = D.days.length ? D.days[0].d : '';
    D.days.forEach(function (day, i) {
      var its = itemsOf(day);
      if (!its.length) return;
      shown++;
      var on = !!openSet[day.d];
      html += '<section class="cl-day' + (on ? ' open' : '') + (day.d === latest ? ' new' : '') + '" data-d="' + esc(day.d) + '">'
        + '<button class="cl-dh" type="button" aria-expanded="' + on + '" aria-controls="cl-i' + i + '">'
        + '<i class="cl-node" aria-hidden="true"></i>'
        + '<span class="cl-dt"><b>' + dLong(day.d) + '</b><em>' + dWeek(day.d) + (day.d === latest ? '<u>最新</u>' : '') + '</em></span>'
        + '<span class="cl-n">' + its.length + ' 条</span>'
        + '<span class="cl-sum">' + chip(its[0].t) + '<span>' + esc(its[0].s) + '</span></span>'
        + '<svg class="cl-ar" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
        + '</button>'
        + '<ol class="cl-items" id="cl-i' + i + '">' + its.map(function (it) { return '<li>' + chip(it.t) + '<p>' + rich(it.s) + '</p></li>'; }).join('') + '</ol>'
        + '</section>';
    });
    if (!shown) html = '<p class="cl-none">这一类还没有更新。</p>';
    elList.innerHTML = html;
    [].forEach.call(elFilt.querySelectorAll('.cl-f'), function (b) { var on = b.getAttribute('data-f') === filt; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
    var allOpen = D.days.every(function (day) { return !itemsOf(day).length || openSet[day.d]; });
    elAll.textContent = allOpen ? '全部收起' : '全部摊开';
    elAll.setAttribute('data-all', allOpen ? '1' : '');
  }
  function counts() {
    var c = { all: 0 };
    D.days.forEach(function (day) { day.items.forEach(function (it) { c.all++; c[it.t] = (c[it.t] || 0) + 1; }); });
    return c;
  }
  function drawFilt() {
    var c = counts(), tags = (D.tags || ['本体', '模组', '门面', '立绘', '修复']);
    elFilt.innerHTML = '<button class="cl-f" type="button" data-f="all">全部<small>' + c.all + '</small></button>'
      + tags.map(function (t) { return '<button class="cl-f t-' + (TAG[t] || 'core') + '" type="button" data-f="' + esc(t) + '"><i aria-hidden="true"></i>' + esc(t) + '<small>' + (c[t] || 0) + '</small></button>'; }).join('');
  }
  function toggle(d, on) {
    var sec = elList.querySelector('.cl-day[data-d="' + d + '"]');
    openSet[d] = on == null ? !openSet[d] : !!on;
    touched = true;
    if (sec) {
      sec.classList.toggle('open', openSet[d]);
      var b = sec.querySelector('.cl-dh'); if (b) b.setAttribute('aria-expanded', openSet[d]);
    }
    var allOpen = D.days.every(function (day) { return !itemsOf(day).length || openSet[day.d]; });
    elAll.textContent = allOpen ? '全部收起' : '全部摊开';
    elAll.setAttribute('data-all', allOpen ? '1' : '');
  }
  function setFilt(f) {
    filt = f === 'all' || TAG[f] ? f : 'all';
    render();
    elMain.scrollTop = 0;
  }

  /* ---------- 建 ---------- */
  function build() {
    root = document.createElement('div');
    root.id = 'cl'; root.hidden = true;
    root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', '更新日记');
    root.innerHTML = '<div class="cl-wrap">'
      + '<div class="cl-top"><div class="cl-ti"><b>更新日记</b><span>自十一月二十八日公开以来，改了些什么</span></div>'
      + '<button class="cl-x" type="button" aria-label="合上更新日记"><i aria-hidden="true">×</i><span>合上</span></button></div>'
      + '<div class="cl-bar"><div class="cl-filt" role="toolbar" aria-label="按类别看"></div><button class="cl-all" type="button">全部摊开</button></div>'
      + '<div class="cl-main" tabindex="-1"><div class="cl-tl"><p class="cl-wait">正在翻开……</p></div><p class="cl-foot">往后每一回更新，都记在这里。</p></div>'
      + '</div>';
    (C.host || document.body).appendChild(root);
    elMain = root.querySelector('.cl-main'); elList = root.querySelector('.cl-tl'); elFilt = root.querySelector('.cl-filt'); elAll = root.querySelector('.cl-all');
    root.querySelector('.cl-x').addEventListener('click', function () { close(); });
    elFilt.addEventListener('click', function (e) { var b = e.target.closest ? e.target.closest('.cl-f') : null; if (b) setFilt(b.getAttribute('data-f')); });
    elList.addEventListener('click', function (e) { var b = e.target.closest ? e.target.closest('.cl-dh') : null; if (b) toggle(b.parentNode.getAttribute('data-d')); });
    elAll.addEventListener('click', function () {
      var on = !elAll.getAttribute('data-all');
      D && D.days.forEach(function (day) { if (itemsOf(day).length) openSet[day.d] = on; });
      touched = true; render();
    });
    /* 底下是牌桌：这一层上的指针、滚轮都不往下传 */
    ['pointerdown', 'pointerup', 'pointermove', 'wheel', 'touchstart', 'touchmove', 'touchend', 'click', 'keyup'].forEach(function (ev) { root.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
    window.addEventListener('keydown', onKey, true);
  }
  function onKey(e) {
    if (!opened) return;
    var k = e.key, used = true;
    if (k === 'Escape' || k === 'Esc') close();
    else if (k === 'Tab') {          /* 焦点留在这一层里 */
      var f = [].slice.call(root.querySelectorAll('button:not([disabled])')).filter(function (b) { return b.offsetParent !== null; });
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
    load();
    return api;
  }
  function open() {
    if (!root) build();
    clearTimeout(closeT);
    if (!opened) {
      opened = true; lastFocus = document.activeElement;
      root.hidden = false;
      try { C.onOpen(); } catch (x) { /* 外头的事 */ }
      void root.offsetWidth; root.classList.add('cl-on');
    }
    load().then(function (d) {
      if (!d) { elList.innerHTML = '<p class="cl-wait">日记一时没翻开，先合上再点开试试。</p>'; return; }
      if (!touched && d.days.length) openSet[d.days[0].d] = true;          /* 最新一天默认摊开 */
      drawFilt(); render();
    });
    try { root.querySelector('.cl-x').focus({ preventScroll: true }); } catch (x) { /* 老内核不认这个参数 */ }
  }
  function close() {
    if (!opened) return;
    opened = false; root.classList.remove('cl-on');
    closeT = setTimeout(function () { if (!opened) root.hidden = true; }, reduced() ? 0 : 320);
    try { C.onClose(); } catch (x) { /* 外头的事 */ }
    var f = lastFocus; lastFocus = null;
    if (f && f.focus && document.contains(f)) { try { f.focus({ preventScroll: true }); } catch (x) { /* 不要紧 */ } }
  }

  var api = {
    init: init, open: open, close: close,
    isOpen: function () { return opened; },
    data: function () { return D; },
    filter: function (f) { if (f == null) return filt; setFilt(f); return filt; },
    toggle: function (d, on) { toggle(d, on); },
    entryHTML: function () {
      return '<span class="cl-ic" aria-hidden="true"><svg viewBox="0 0 28 36"><path class="pg" d="M3.5 2.5h15l6 6v25h-21z"/><path class="fd" d="M18.5 2.5v6h6"/>'
        + '<path class="ln" d="M8 14h11M8 19h11M8 24h7"/><path class="dm" d="M8 8.6l1.8-1.8 1.8 1.8-1.8 1.8z"/></svg></span>'
        + '<span class="qb-t"><b>更新日记</b><em>看看都改了什么</em></span>';
    }
  };
  window.ChangeLog = api;
})();
