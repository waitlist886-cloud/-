// 传讯板原型：本体正则套完，再套模组这几条，看 HTML 对不对
import fs from 'node:fs';
import { applyRules, loadCard, readText, CARD_BASE } from 'file:///E:/aldran_art/tools/dryrun/lib.mjs';
const card = loadCard(CARD_BASE);
const NAME = '传讯板';
export const MOD_RX = [
  // 一、扩展页里传讯板那几行拆成格：栏名是地方，内容是 发帖人｜标题｜正文｜回帖（本体把 ｜ 换成了 “ · ”）
  { enabled: true, applyMode: 'front-end', messageRole: 'assistant',
    regex: `/<div class="sz-nw sz-card" data-k="MOD" data-m="${NAME}"><b class="sz-nwt"><span class="sz-modn">${NAME} · <\\/span>([^<]{1,24})<\\/b><span class="sz-arct">([^<]*?) · ([^<]*?) · ([^<]*?)(?: · ([^<]*?)|)<\\/span><\\/div>/g`,
    replaceString: '<div class="sz-post"><b class="sp-where">$1</b><b class="sp-who">$2</b><b class="sp-t">$3</b><span class="sp-x">$4</span><i class="sp-re">$5</i></div>' },
  // 二、整块从扩展页挪到正文页的分支底下，收成一栏（头一帖的地方和标题写在收着的那一行上）
  { enabled: true, applyMode: 'front-end', messageRole: 'assistant',
    regex: `/(<div class="sz-choices"><ol>[\\s\\S]*?<\\/ol>)([\\s\\S]*?)<div class="sz-nw sz-mods" data-k="${NAME}"><b class="sz-nwt"><i class="sz-ic"><\\/i>${NAME}<\\/b>(?=<div class="sz-post"><b class="sp-where">([^<]*)<\\/b><b class="sp-who">[^<]*<\\/b><b class="sp-t">([^<]*))((?:<div class="sz-post">[\\s\\S]*?<\\/div>)+)<\\/div>/`,
    replaceString: '$1<details class="sz-net"><summary><b class="sn-n">传讯板</b><span class="sn-h"><i>$3</i>$4</span><small class="sn-o">展开</small></summary><div class="sn-b">$5</div></details>$2' },
];
const t = readText(process.argv[2]);
let h = applyRules(t, card.assistantRegexReplace);
const h2 = applyRules(h, MOD_RX.map((r) => ({ ...r, replaceString: r.replaceString })), 'front-end');
const i = h2.indexOf('sz-net');
console.log(i < 0 ? '没挪成' : h2.slice(i - 40, i + 900));
console.log('扩展页里还剩传讯板', h2.includes(`data-k="${NAME}"`));
fs.writeFileSync(process.argv[3] || 'out.html', h2);
