// Midjourney 自动出图（12-02 起，用户自己定了照做，知道条款不许自动化、有封号风险）。
// 这一段贴进 midjourney.com/imagine 那一页的控制台（主会话用 Claude in Chrome 的 javascript_tool 注入）。
// 页面一刷新、Chrome 一关，这段就没了，要重新注入；进度记在页面的 localStorage，接着发：
//   ald_i    下一条的下标（队列是 [编号, 名字, 档, 整段提示词]）
//   ald_pend 上一条发出去了、还没核（下一拍看输入框空了没有：空了算发成，往后挪一条；没空算被拒，清掉重发）
//   ald_log  最近三百条的记录 [下标, 编号或 rejected/busy/err, 时刻]
// 队列在图床 aldran-img 的 mj_queue 分支（提交 ca8718ab2c），本地同一份是 地图原画补档/_队列.json。
// 一拍 55 到 85 秒（后台标签页的定时器一分钟才醒一回，实际一分多钟到两分钟一条）。MJ 同时至多跑 30 张，别调快。
// 暂停：clearTimeout(window.__to)；接着跑：window.__to = setTimeout(window.__loop, 3000)。
// 看进度：JSON.stringify({i: localStorage.ald_i, pend: localStorage.ald_pend, n: (window.__Q||[]).length, loop: typeof window.__loop})
window.__mj = (t) => { const ta = document.querySelector('#desktop_input_bar'); ta.focus(); const set = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set; set.call(ta, t); ta.dispatchEvent(new Event('input', { bubbles: true })); ta.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true })); return ta.value.length; };
window.__Q = await fetch('https://cdn.jsdelivr.net/gh/waitlist886-cloud/aldran-img@ca8718ab2ce6103fc120df2bceffaeebc0d10054/q.json').then((r) => r.json());
clearTimeout(window.__to); clearInterval(window.__timer);
window.__lg = (i, what) => { const L = JSON.parse(localStorage.getItem('ald_log') || '[]'); L.push([i, what, Date.now()]); localStorage.setItem('ald_log', JSON.stringify(L.slice(-300))); };
window.__tick = () => {
  const Q = window.__Q; const ta = document.querySelector('#desktop_input_bar'); if (!ta || !Q) return;
  let i = +localStorage.getItem('ald_i');
  if (localStorage.getItem('ald_pend') !== null) {
    if (!ta.value.trim()) { window.__lg(i, Q[i][0]); i += 1; localStorage.setItem('ald_i', String(i)); }
    else { window.__lg(i, 'rejected'); Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, ''); ta.dispatchEvent(new Event('input', { bubbles: true })); }
    localStorage.removeItem('ald_pend');
  }
  if (i >= Q.length) return;
  if (ta.value.trim()) { window.__lg(i, 'busy'); return; }
  const t = Q[i][3]; window.__mj(/--(relax|fast|turbo)/.test(t) ? t : t + (window.__sfx || '')); localStorage.setItem('ald_pend', '1');
};
window.__sfx = ' --relax';   // 12-03 fast 时长用完，用户说改 relax 接着跑：每条提示词末尾添 --relax；要回 fast 把它设成空串
window.__loop = () => { try { window.__tick(); } catch (e) { window.__lg(-1, 'err ' + e.message); } window.__to = setTimeout(window.__loop, 100000 + Math.random() * 50000); };   // relax 出得慢，一拍 100 到 150 秒（fast 时是 55 到 85 秒）
window.__to = setTimeout(window.__loop, 20000);
