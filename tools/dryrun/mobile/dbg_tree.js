(() => {
  const ms = [...document.querySelectorAll('.rili-markdown-renderer')];
  const m = ms[ms.length - 1];
  const walk = (e, d) => [...e.children].map((c) => {
    const n = c.getElementsByTagName('*').length + 1;
    const s = getComputedStyle(c);
    const head = '  '.repeat(d) + c.tagName.toLowerCase() + '.' + [...c.classList].join('.') + ' n=' + n + ' disp=' + s.display + ' h=' + Math.round(c.getBoundingClientRect().height);
    return d < 2 && n > 40 ? head + '\n' + walk(c, d + 1).join('\n') : head;
  });
  const per = ms.map((mm) => { const all = [...mm.getElementsByTagName('*')]; let vis = 0; for (const e of all) if (e.getClientRects().length) vis++; return [all.length, vis]; });
  const imgs = new Set();
  for (const e of m.getElementsByTagName('*')) { const b = getComputedStyle(e).backgroundImage; (b.match(/url\("?[^")]+/g) || []).forEach((u) => imgs.add(u)); }
  return 'per msg [total, rendered]=' + JSON.stringify(per) + ' imgs(last)=' + imgs.size + '\n' + walk(m, 0).join('\n');
})()
