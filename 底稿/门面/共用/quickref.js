/* 世界观速览（11-29）：牌桌上的一枚入口点开，盖一层的整页，八节（三句话、怎么开始、世界、人怎么变强、一件事成不成、人与人、冒险者的日子、手边的按钮）。
   字照 底稿/门面/速览/内容.md，一句没添；要改字先改那一份，再改这里。图都是这里拿 SVG 和样式画的，不取图、不取数据。
   门面在日里的沙箱里没有本地存储：不记“看过没有”，不自动弹；这一回打开里记得上回停在第几节。
   老内核（安卓系统 WebView 七八十版）也要跑：不用 ?. 和 ??（查法见 载入页/tools/scan_syntax.mjs）。
   用法：
     QuickRef.init({ host, onOpen, onClose });      host 不写就是 body
     QuickRef.open([第几节，从 0 数])；QuickRef.close()；QuickRef.isOpen()；QuickRef.go(i)；QuickRef.cur()
     QuickRef.entryHTML      入口那一枚钮里头的东西（外壳 shell.js 建钮的时候用，样子在 quickref.css 的 #qrBtn） */
(function () {
  'use strict';
  var C = { host: null, onOpen: function () {}, onClose: function () {} };
  var root = null, opened = false, cur = 0, lastFocus = null, navEl, mainEl, pgEl, prevBtn, nextBtn, secs = [], tabs = [], closeT = 0;
  var NUM = ['一', '二', '三', '四', '五', '六', '七', '八'];
  var reduced = function () { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };

  /* ---------- 小图（24×24 的线描，颜色跟着字走） ---------- */
  var IC = {
    who: '<rect x="5" y="2.5" width="14" height="19" rx="2"/><circle cx="12" cy="9" r="2.6"/><path d="M7.6 17.6c.8-2.6 2.4-3.8 4.4-3.8s3.6 1.2 4.4 3.8"/>',
    dice: '<rect x="3.5" y="3.5" width="17" height="17" rx="3.5"/><circle class="f" cx="8.3" cy="8.3" r="1.25"/><circle class="f" cx="15.7" cy="8.3" r="1.25"/><circle class="f" cx="12" cy="12" r="1.25"/><circle class="f" cx="8.3" cy="15.7" r="1.25"/><circle class="f" cx="15.7" cy="15.7" r="1.25"/>',
    sword: '<path d="M20 4h-3.4l-8.4 8.4 3.4 3.4L20 7.4z"/><path d="M6.4 10.6l7 7"/><path d="M8.6 15.4L4 20"/>',
    shield: '<path d="M12 3l7 2.6v5.6c0 4.4-2.8 7.8-7 9.8-4.2-2-7-5.4-7-9.8V5.6z"/><path d="M12 7.5v8.5"/>',
    feather: '<path d="M4 20c1.6-8.4 7-14.4 16-16-.8 8.8-5.6 14-13.4 15.2"/><path d="M4 20l8.6-8.6"/><path d="M10 14h4.4"/>',
    sprout: '<path d="M12 21v-9"/><path d="M12 13.4c-3.6 0-5.8-2.2-5.8-5.6 3.6 0 5.8 2.2 5.8 5.6z"/><path d="M12 11c0-3.2 2-5.2 5.4-5.2 0 3.2-2 5.2-5.4 5.2z"/>',
    flame: '<path d="M12 21c-3.6 0-6-2.4-6-5.6 0-2.6 1.6-4.2 3-6 .9-1.2 1.6-2.6 1.6-4.4 2.6 1.4 4.2 3.6 4.4 6 .6-.5 1-1.2 1.2-2 1.2 1.6 1.8 3.4 1.8 5.4 0 3.8-2.4 6.6-6 6.6z"/>',
    wind: '<path d="M3 9h10.2a2.6 2.6 0 1 0-2.6-2.6"/><path d="M3 13h14.6a2.6 2.6 0 1 1-2.6 2.6"/><path d="M3 17h6.4"/>',
    laurel: '<path d="M8.4 20C4.6 17.4 3.4 12.6 5.2 7"/><path d="M15.6 20c3.8-2.6 5-7.4 3.2-13"/><path d="M4.6 10.6c1.8-.4 3 .2 3.6 1.6M5 14.4c1.7-.7 3-.3 3.9.8M5.4 7.2c1.6.1 2.6.9 3 2.2"/><path d="M19.4 10.6c-1.8-.4-3 .2-3.6 1.6M19 14.4c-1.7-.7-3-.3-3.9.8M18.6 7.2c-1.6.1-2.6.9-3 2.2"/>',
    key: '<circle cx="8" cy="8" r="3.6"/><path d="M10.6 10.6L20 20"/><path d="M15.6 15.6l2.4-2.4"/><path d="M18.2 18.2l2-2"/>',
    chart: '<path d="M12 3l1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7z"/><circle class="f" cx="19" cy="18.6" r="1"/><circle class="f" cx="5" cy="19" r="1"/><path d="M5 19l7-2 7 1.6"/>',
    hymn: '<path d="M9.2 17.6V6l9.8-2.2v11.6"/><ellipse cx="6.9" cy="17.8" rx="2.4" ry="1.9"/><ellipse cx="16.7" cy="15.6" rx="2.4" ry="1.9"/>',
    star: '<path d="M12 2.5l2 7.5 7.5 2-7.5 2-2 7.5-2-7.5-7.5-2 7.5-2z"/>'
  };
  var ic = function (k, cls) { return '<svg class="qr-ic' + (cls ? ' ' + cls : '') + '" viewBox="0 0 24 24" aria-hidden="true">' + IC[k] + '</svg>'; };
  /* 一颗骰子（点数 1 到 6） */
  var PIP = { 1: [[12, 12]], 2: [[8, 8], [16, 16]], 3: [[7.6, 7.6], [12, 12], [16.4, 16.4]], 4: [[8, 8], [16, 8], [8, 16], [16, 16]], 5: [[7.6, 7.6], [16.4, 7.6], [12, 12], [7.6, 16.4], [16.4, 16.4]], 6: [[8, 7], [16, 7], [8, 12], [16, 12], [8, 17], [16, 17]] };
  var die = function (n) { return '<svg class="qr-die" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="4"/>' + PIP[n].map(function (p) { return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="1.5"/>'; }).join('') + '</svg>'; };
  var dice6 = function () { return '<span class="qr-dice" aria-hidden="true">' + [5, 2, 6, 1, 4, 3].map(die).join('') + '</span>'; };

  /* ---------- 八节 ---------- */
  var SECS = [
    { t: '三句话', html: function () {
      return '<ol class="qr-three">'
        + '<li><span class="qr-no">1</span><span class="qr-pic">' + ic('who') + '</span><p>这是一场<b>日式奇幻的冒险</b>。你捏一个角色，落进奥尔德兰，剩下的人、城、怪物和天气都由 AI 来演。</p></li>'
        + '<li><span class="qr-no">2</span><span class="qr-pic">' + dice6() + '</span><p>你写你想做什么。做不做得成，看你的本事、手里的东西，和每一轮掷出来的<b>六颗骰子</b>。</p></li>'
        + '<li><span class="qr-no">3</span><span class="qr-pic">' + ic('sword') + ic('shield') + '</span><p>它像一局<b>有人主持的 JRPG</b>：有等级和装备，有同伴和好感，有委托和主线，也有打不过就得跑的时候。</p></li>'
        + '</ol>';
    } },
    { t: '怎么开始', html: function () {
      return '<div class="qr-ways">'
        + '<div class="qr-way"><h3><em>想快</em></h3><ol class="qr-steps"><li>点输入框旁边的菜单</li><li>选一个“开局·某某纪”</li><li>发出去</li></ol><p>角色由 AI 替你补全，直接开场。</p></div>'
        + '<div class="qr-way"><h3><em>想自己捏人</em></h3><ol class="qr-steps"><li>在牌桌上翻开一个时代的书</li><li>挑一条路点“从这里进”</li><li>照着走完建档</li><li>最后一步会把一份凭证填进输入框，点发送就行</li></ol></div>'
        + '</div>'
        + '<div class="qr-tip">' + ic('star') + '<p>第一次来，建议从<b>“迷宫纪此刻”</b>进：有公会、迷宫和委托，玩法最全。</p></div>'
        + '<p class="qr-note">书、图鉴、大图书馆是给想深挖的人预备的，一页不看也能玩。</p>';
    } },
    { t: '世界', html: function () {
      var map = '<div class="qr-map" aria-hidden="true"><svg viewBox="0 0 640 190" preserveAspectRatio="xMidYMid meet">'
        + '<path class="w" d="M26 60C52 24 112 14 164 30c44-8 84 16 90 50 10 26-2 58-34 76-36 20-98 22-134 8C46 152 16 122 20 92c-2-12 0-22 6-32z"/>'
        + '<path class="e" d="M612 64C590 26 530 12 478 30c-46-10-84 14-92 50-8 28 6 58 36 74 36 22 96 24 132 10 38-12 68-44 64-72 2-12 0-20-6-28z"/>'
        + '<circle class="city" cx="320" cy="92" r="60"/><circle class="pit p1" cx="320" cy="92" r="46"/><circle class="pit p2" cx="320" cy="92" r="34"/><circle class="pit p3" cx="320" cy="92" r="22"/><circle class="pit p4" cx="320" cy="92" r="11"/><circle class="glow" cx="320" cy="92" r="5"/>'
        + '<circle class="dot dw" cx="140" cy="124" r="4"/><circle class="dot de" cx="500" cy="124" r="4"/>'
        + '</svg><b class="lw"><i>西</i>黑耀帝国</b><b class="lc"><i>中</i>阿卡迪亚</b><b class="le"><i>东</i>诸国联邦</b><span class="cw">烬灭之都</span><span class="ce">金鸢城</span></div>';
      var lands = '<ul class="qr-lands">'
        + '<li class="w"><h4>西边｜黑耀帝国</h4><p>魔族的帝国，魔王巴尔缇娜统治，帝都叫烬灭之都。列车、工厂、科学院。</p></li>'
        + '<li class="c"><h4>中间｜阿卡迪亚</h4><p>一口通到地底深处的大迷宫，和围着它长出来的迷宫都市。冒险者公会的总部在这里，哪一国的人都来。</p></li>'
        + '<li class="e"><h4>东边｜诸国联邦</h4><p>晨曦帝国（都城金鸢城）、三大王国、星冠圣堂、精灵王庭、矮人王国，各占一方。</p></li>'
        + '</ul><p class="qr-note">世界比地球大得多，走完一块大陆是一辈子做一回的事。</p>';
      var folk = '<div class="qr-blk"><h3>住在这里的</h3><p class="qr-chips">' + ['人类', '精灵', '矮人', '半身人', '兽耳族', '龙裔', '魔族'].map(function (x) { return '<span>' + x + '</span>'; }).join('') + '<span class="more">还有更少见的几支</span></p><p>建档时挑一族，寿命、长相和出身的地方跟着走。</p></div>';
      var gods = '<div class="qr-blk"><h3>神</h3><div class="qr-pillars" aria-hidden="true">' + new Array(8).join('<i></i>') + '</div><ul class="qr-list">'
        + '<li><b>七位柱神</b>撑着世界，各管一大块（风与远行、山与大地、时间与记录这一类）。</li>'
        + '<li>柱神底下各有一群正神，另一边是同样多的魔神。</li>'
        + '<li>神会死。前两个时代里死了大半，后两个时代的人间主要是人自己的事。</li></ul></div>';
      var ERAS = [['月银纪', '约一万年', '最早的年月。人围着火活下来，英雄斩兽，诸国立起来，浮在天上的帝国一夜倒掉。'],
        ['纷争纪', '约一万一千年', '一道长墙横在两块大陆中间，人和魔族隔着墙打了一万年，神一位一位死在这场仗里。'],
        ['山铜纪', '约九百五十年', '仗打完了。两位女王各自收拾河山，佣兵、行会和城邦的年月。'],
        ['迷宫纪前传', '一千年', '大地中间开了一口井。公会立起来，第一批人下井，繁荣，然后是黑潮。'],
        ['迷宫纪此刻', '1001 年', '今天。灯海、列车、空艇，公会的委托板，和又一次躁动起来的大迷宫。']];
      var eras = '<div class="qr-blk qr-erablk"><h3>五个时代<small>哪一个都能当开局，不用先玩前头的</small></h3><div class="qr-eraline" aria-hidden="true"><span>月银纪</span><span>纷争纪</span><span>山铜纪</span><span>迷宫纪<br>前传</span><span class="now">迷宫纪<br>此刻</span></div><ol class="qr-eras">' + ERAS.map(function (e, i) {
        return '<li' + (i === 4 ? ' class="now"' : '') + '><i></i><h4>' + e[0] + '</h4><em>' + e[1] + '</em><p>' + e[2] + '</p></li>';
      }).join('') + '</ol></div>';
      return '<div class="qr-world"><div class="qr-blk qr-landblk"><h3>大地</h3>' + map + lands + '</div><div class="qr-side">' + folk + gods + '</div></div>' + eras;
    } },
    { t: '人怎么变强', html: function () {
      var RANK = [['启源', '1–20', '刚上路的新人'], ['共鸣', '21–40', '干得了活的冒险者'], ['灵格', '41–80', '一支队伍的主心骨'], ['极境', '81–120', '一方镇将，凡人的顶尖'],
        ['英雄', '121–200', '一个人改得了一场会战'], ['传奇', '201–300', '交手一回，山平河断'], ['凡极', '300', '凡人走到头了，再往上是神的领域']];
      var stair = '<div class="qr-blk"><h3>位阶<small>七级，从下往上</small></h3><ol class="qr-stair" reversed>' + RANK.map(function (r, i) {
        return '<li style="--i:' + i + '"><b>' + r[0] + '</b><span>' + r[1] + '</span><em>' + r[2] + '</em></li>';
      }).reverse().join('') + '</ol><p class="qr-note">经验靠做事涨，升一级身子骨跟着长，委托和赶路的阅历得回歇脚处睡一觉才算进去。跨位阶不是光攒够数就行，迈过那道坎是生命层次的跃升。</p></div>';
      var six = '<div class="qr-blk"><h3>六维</h3><ul class="qr-six">' + [['STR', '力气'], ['DEX', '手脚'], ['MANA', '魔力'], ['MIND', '心智'], ['VGR', '体魄'], ['FTH', '信念']].map(function (s) { return '<li><b>' + s[0] + '</b><span>' + s[1] + '</span></li>'; }).join('') + '</ul><p>练哪一样就涨哪一样，吃得好长得快，位阶越高每一点分量越重。</p></div>';
      var stars = '<div class="qr-blk"><h3>命星<small>生下来就带着的天赋</small></h3><ul class="qr-stars">'
        + '<li><b>Special</b><span>一颗与众不同的天赋。</span></li>'
        + '<li><b>Passive</b><span>身子骨上的本钱，一直生效。</span></li>'
        + '<li><b>Art</b><span>一门技艺，能修一辈子，会跟着你往上长。</span></li>'
        + '<li><b>Active</b><span>要自己施展出来的招式、法术和祷告。</span></li></ul>'
        + '<div class="qr-rare"><span class="r1">Normal</span><span class="r2">Rare</span><span class="r3">Epic</span><span class="r4">Legend</span><span class="r5">Unique</span></div>'
        + '<p>稀有度五档。越往后越少见，Unique 同一时刻世上只有一个人有。</p></div>';
      var path = '<div class="qr-blk"><h3>命路</h3><p>二十三条，像职业的大方向：举盾守在前头的<b>渊垒</b>、冲阵的<b>摧锋</b>、弓手的<b>惊弦</b>，也有不上阵线的路，管后勤、锻造、医药和学问。建档时挑一条，往后能转。</p></div>';
      return '<div class="qr-grow"><div class="qr-col">' + stair + '</div><div class="qr-col">' + six + stars + path + '</div></div>';
    } },
    { t: '一件事成不成', html: function () {
      var flow = '<ol class="qr-flow">'
        + '<li><h4>你写的是“试着去做”</h4><p>想法和台词照你写的来，结果由世界判。</p></li>'
        + '<li><h4>先看做不做得了</h4><p>会不会这一手，有没有这样东西，体力和魔力够不够。</p></li>'
        + '<li><h4>做得了，再看把握大小</h4><p>然后骰子把结果往好里或者往坏里挪一格。</p>'
        + '<div class="qr-nudge" aria-hidden="true"><span class="lab">往坏里</span><span class="track"><i></i><i class="a">‹</i><i class="on"></i><i class="a">›</i><i></i></span><span class="lab">往好里</span>' + dice6() + '</div></li>'
        + '</ol>'
        + '<div class="qr-tip warn">' + ic('feather') + '<p>打不过的对手，不会因为你写了“我一剑斩了他”就倒下。<b>打不过可以跑，跑也是本事。</b></p></div>';
      var bars = '<div class="qr-blk"><h3>身上四条</h3><ul class="qr-bars">'
        + '<li class="hp"><b>HP</b><span>生命</span><i></i></li><li class="mp"><b>MP</b><span>魔力</span><i></i></li><li class="sp"><b>SP</b><span>体力</span><i></i></li>'
        + '<li class="po"><b>架势</b><span>挨打的时候稳不稳，打空了就露破绽</span><i></i></li></ul></div>';
      var nums = '<div class="qr-blk"><h3>攻防三个数</h3><ul class="qr-nums">'
        + '<li>' + ic('sword') + '<b>ATK</b><span>打得多重</span></li><li>' + ic('shield') + '<b>PV</b><span>扛得住多少</span></li><li>' + ic('feather') + '<b>DV</b><span>躲得开多少</span></li></ul></div>';
      return '<div class="qr-judge"><div class="qr-col">' + flow + '</div><div class="qr-col">' + bars + nums + '</div></div>';
    } },
    { t: '人与人', html: function () {
      var pips = '';
      for (var i = 0; i < 15; i++) pips += '<i style="--k:' + i + '"></i>';
      return '<div class="qr-bond"><div class="qr-meter"><div class="pips" aria-hidden="true">' + pips + '</div><div class="ends"><span>初次见面</span><b>十五级</b><span>唯一的命运</span></div></div>'
        + '<p class="qr-lead">好感十五级，从“初次见面”到“唯一的命运”。靠相处和你做的事一点一点攒，也会掉。</p>'
        + '<ul class="qr-cards3">'
        + '<li><p>好感高了，同伴会把后背交给你，讲自己的过去，打起来不用开口也配合得上。</p></li>'
        + '<li><p>同伴各有各的性子和底线，不会因为好感高就变了一个人。</p></li>'
        + '<li><p>你管得了的只有你自己的角色。同伴肯不肯、路人信不信，是他们自己的事。</p></li>'
        + '</ul></div>';
    } },
    { t: '冒险者的日子', sub: '迷宫纪', html: function () {
      var SEAL = [['见习', 'sprout'], ['营火', 'flame'], ['风路', 'wind'], ['月桂', 'laurel'], ['界钥', 'key'], ['星图', 'chart'], ['圣歌', 'hymn']];
      var seals = '<div class="qr-blk"><h3>旅印<small>公会发的身份，七阶</small></h3><ol class="qr-seals">' + SEAL.map(function (s, i) { return '<li style="--i:' + i + '"><span>' + ic(s[1]) + '</span><b>' + s[0] + '</b></li>'; }).join('') + '</ol><p>阶越高，接得了的委托越大，下得了的迷宫越深。</p></div>';
      var quest = '<div class="qr-blk"><h3>委托</h3><div class="qr-grade"><b>E</b><i></i><b>S</b></div><div class="qr-gradeends"><span>跑腿、清老鼠</span><span>讨伐和远征</span></div><p>公会的委托板。不知道干什么的时候，去接一张。</p></div>';
      var coin = function (cls, n, name, use) { return '<li class="' + cls + '"><span class="coin" aria-hidden="true">' + ic('star') + '</span><b>' + n + '</b><em>' + name + '</em><small>' + use + '</small></li>'; };
      var money = '<div class="qr-blk"><h3>钱</h3><ul class="qr-coins">' + coin('g', '1', '赤金巴尔', '大买卖用的') + '<li class="eq" aria-hidden="true">=</li>' + coin('s', '100', '月银索恩', '买装备') + '<li class="eq" aria-hidden="true">=</li>' + coin('c', '10000', '山铜便士', '日常花') + '</ul></div>';
      return '<div class="qr-days">' + seals + '<div class="qr-two">' + quest + money + '</div><p class="qr-note">别的时代没有公会和旅印，各有各的规矩，进了那个时代自然会知道。</p></div>';
    } },
    { t: '手边的按钮', html: function () {
      var TAB = [['面板', '属性和装备'], ['伟业', '会的本事'], ['背包', ''], ['同行', '队友'], ['见闻', '委托和线索'], ['地图', ''], ['记忆', '']];
      var mock = '<div class="qr-mock" aria-hidden="true"><div class="txt"><i></i><i></i><i></i></div>'
        + '<div class="opts"><em class="n">1</em><span>选项</span><span>选项</span><span>选项</span></div>'
        + '<div class="tabs"><em class="n">2</em>' + TAB.map(function (t) { return '<span>' + t[0] + '</span>'; }).join('') + '</div>'
        + '<div class="inp"><em class="n">3</em><span class="menu"><i></i><i></i><i></i></span><span class="box">输入框</span></div></div>';
      var notes = '<ol class="qr-keys">'
        + '<li><em class="n">1</em><div><h4>三个选项</h4><p>每一轮正文底下有三个选项，点一个就是你的行动。不想选就自己打字。</p></div></li>'
        + '<li><em class="n">2</em><div><h4>一排页签</h4><p>每条回复底下那一排页签是你的家当：</p><p class="qr-tabs7">' + TAB.map(function (t) { return '<span><b>' + t[0] + '</b>' + (t[1] ? '<i>' + t[1] + '</i>' : '') + '</span>'; }).join('') + '</p></div></li>'
        + '<li><em class="n">3</em><div><h4>输入框菜单</h4><p>菜单里的开关：<span class="qr-sw">难度</span><span class="qr-sw">节奏</span><span class="qr-sw">调子</span><span class="qr-sw">防抢话</span></p><p>画面乱了点<b>“格式刷新”</b>。</p><p>玩久了回复变慢：点<b>“核心归纳”</b>把旧记忆压一压。</p></div></li>'
        + '</ol>';
      return '<div class="qr-hand"><div class="qr-col">' + mock + '</div><div class="qr-col">' + notes + '</div></div>';
    } }
  ];

  /* ---------- 搭架子 ---------- */
  function build() {
    root = document.createElement('div');
    root.id = 'qr'; root.hidden = true;
    root.setAttribute('role', 'dialog'); root.setAttribute('aria-modal', 'true'); root.setAttribute('aria-label', '世界观速览');
    var nav = SECS.map(function (s, i) { return '<button type="button" role="tab" class="qr-tab" id="qr-t' + i + '" aria-controls="qr-s' + i + '" data-i="' + i + '"><i>' + NUM[i] + '</i><span>' + s.t + '</span></button>'; }).join('');
    var body = SECS.map(function (s, i) { return '<section class="qr-sec" id="qr-s' + i + '" role="tabpanel" aria-labelledby="qr-t' + i + '" data-i="' + i + '" hidden><h2><i aria-hidden="true"></i>' + s.t + (s.sub ? '<small>' + s.sub + '</small>' : '') + '</h2></section>'; }).join('');
    root.innerHTML = '<div class="qr-wrap">'
      + '<div class="qr-top"><div class="qr-ti"><b>世界观速览</b><span>第一次来，先看这里</span></div><button type="button" class="qr-x" data-a="close" aria-label="关上速览"><i aria-hidden="true">×</i><span>关上</span></button></div>'
      + '<div class="qr-nav" role="tablist" aria-label="八节">' + nav + '</div>'
      + '<div class="qr-main" tabindex="-1">' + body + '</div>'
      + '<div class="qr-ft"><button type="button" class="qr-pv" data-a="prev"><i aria-hidden="true">‹</i><span>上一节</span></button><span class="qr-pg" aria-live="polite"></span><button type="button" class="qr-nx" data-a="next"><span>下一节</span><i aria-hidden="true">›</i></button></div>'
      + '</div>';
    (C.host || document.body).appendChild(root);
    navEl = root.querySelector('.qr-nav'); mainEl = root.querySelector('.qr-main'); pgEl = root.querySelector('.qr-pg');
    prevBtn = root.querySelector('.qr-pv'); nextBtn = root.querySelector('.qr-nx');
    secs = [].slice.call(root.querySelectorAll('.qr-sec')); tabs = [].slice.call(root.querySelectorAll('.qr-tab'));
    root.addEventListener('click', function (e) {
      var t = e.target && e.target.closest ? e.target.closest('[data-a],[data-i].qr-tab') : null;
      if (!t) return;
      var a = t.getAttribute('data-a');
      if (a === 'close') close();
      else if (a === 'prev') go(cur - 1);
      else if (a === 'next') { if (cur >= SECS.length - 1) close(); else go(cur + 1); }
      else go(+t.getAttribute('data-i'));
    });
    /* 底下是牌桌：这一层上的指针、滚轮都不往下传 */
    ['pointerdown', 'pointerup', 'pointermove', 'wheel', 'touchstart', 'touchmove', 'touchend', 'click', 'keyup'].forEach(function (ev) { root.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
    /* 手机上横着划换节（竖着划是读这一节；页签那一条自己横着滚，不算） */
    var sw = null;
    mainEl.addEventListener('touchstart', function (e) { var p = e.touches && e.touches[0]; sw = p && e.touches.length === 1 ? { x: p.clientX, y: p.clientY, t: Date.now() } : null; }, { passive: true });
    mainEl.addEventListener('touchend', function (e) {
      var p = e.changedTouches && e.changedTouches[0];
      if (!sw || !p) return;
      var dx = p.clientX - sw.x, dy = p.clientY - sw.y, dt = Date.now() - sw.t; sw = null;
      if (Math.abs(dx) < 64 || Math.abs(dx) < Math.abs(dy) * 2.2 || dt > 700) return;
      go(cur + (dx < 0 ? 1 : -1));
    }, { passive: true });
    window.addEventListener('keydown', onKey, true);
  }
  function fill(i) { var s = secs[i]; if (!s || s.getAttribute('data-ok')) return; s.insertAdjacentHTML('beforeend', SECS[i].html()); s.setAttribute('data-ok', '1'); }
  function go(i, quiet) {
    if (!root) return;
    i = Math.max(0, Math.min(SECS.length - 1, i | 0));
    cur = i; fill(i);
    secs.forEach(function (s, k) { s.hidden = k !== i; s.classList.remove('qr-in'); });
    tabs.forEach(function (t, k) { var on = k === i; t.classList.toggle('on', on); t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; });
    if (!reduced()) { void secs[i].offsetWidth; secs[i].classList.add('qr-in'); }
    mainEl.scrollTop = 0;
    pgEl.textContent = (i + 1) + ' / ' + SECS.length;
    prevBtn.disabled = i === 0;
    nextBtn.querySelector('span').textContent = i === SECS.length - 1 ? '看完了，关上' : '下一节';
    nextBtn.classList.toggle('end', i === SECS.length - 1);
    /* 页签那一条横着滚的时候，把这一枚挪到看得见的地方（只滚这一条，不带着整页走） */
    var t = tabs[i];
    if (navEl.scrollWidth > navEl.clientWidth + 2) {
      var to = t.offsetLeft - (navEl.clientWidth - t.offsetWidth) / 2;
      try { navEl.scrollTo({ left: to, behavior: quiet || reduced() ? 'auto' : 'smooth' }); } catch (e) { navEl.scrollLeft = to; }
    }
  }
  function onKey(e) {
    if (!opened) return;
    var k = e.key, used = true;
    if (k === 'Escape' || k === 'Esc') close();
    else if (k === 'ArrowRight' || k === 'PageDown') go(cur + 1);
    else if (k === 'ArrowLeft' || k === 'PageUp') go(cur - 1);
    else if (k === 'Home') go(0);
    else if (k === 'End') go(SECS.length - 1);
    else if (k === 'Tab') {          /* 焦点留在这一层里 */
      var f = [].slice.call(root.querySelectorAll('button:not([disabled]):not([tabindex="-1"])')).filter(function (b) { return b.offsetParent !== null; });
      if (!f.length) { used = true; }
      else {
        var a = document.activeElement, at = f.indexOf(a);
        if (e.shiftKey && (at <= 0)) f[f.length - 1].focus();
        else if (!e.shiftKey && (at < 0 || at === f.length - 1)) f[0].focus();
        else used = false;
      }
    } else used = false;
    if (used) { e.preventDefault(); e.stopPropagation(); }
  }

  function init(cfg) {
    if (cfg) for (var k in cfg) if (Object.prototype.hasOwnProperty.call(cfg, k)) C[k] = cfg[k];
    if (!root) build();
    return api;
  }
  function open(i) {
    if (!root) build();
    clearTimeout(closeT);
    if (!opened) {
      opened = true; lastFocus = document.activeElement;
      root.hidden = false;
      try { C.onOpen(); } catch (e) { /* 外头的事 */ }
      void root.offsetWidth; root.classList.add('qr-on');
    }
    go(i == null ? cur : i, true);
    try { root.querySelector('.qr-x').focus({ preventScroll: true }); } catch (e) { /* 老内核不认这个参数 */ }
  }
  function close() {
    if (!opened) return;
    opened = false; root.classList.remove('qr-on');
    closeT = setTimeout(function () { if (!opened) root.hidden = true; }, reduced() ? 0 : 320);
    try { C.onClose(); } catch (e) { /* 外头的事 */ }
    var f = lastFocus; lastFocus = null;
    if (f && f.focus && document.contains(f)) { try { f.focus({ preventScroll: true }); } catch (e) { /* 不要紧 */ } }
  }

  var api = {
    init: init, open: open, close: close, go: go,
    isOpen: function () { return opened; },
    cur: function () { return cur; },
    count: SECS.length,
    secs: SECS,          /* 12-03：规则之书把这八节并进入门那一章（rulebook.js 的 quickHTML），那时候这一层自己不建 */
    entryHTML: '<span class="qb-card" aria-hidden="true"><i></i>' + ic('star') + '</span><span class="qb-t"><b>世界观速览</b><em>第一次来，先看这里</em></span>'
  };
  window.QuickRef = api;
})();
