// 结算模组的升级、突破、经验几行写歪了会怎样（属性那一行另有 attr_probe.mjs）：换成各种写法，看认成了哪一种带子，还是落成朴素的一行。
// 12-12 玩家：“成神之后那两个升级就没美化了”。成神以后 LVL 停在 300，升的是神力。
// 用法：node tools/dryrun/js_row_probe.mjs <merge_mods.py 出的卡>
import path from 'node:path';
import { loadCard, applyRules, readText, ROOT } from './lib.mjs';
const rules = loadCard(process.argv[2]).assistantRegexReplace || [];
const base = readText(path.join(ROOT, '底稿', '结算', '样本_结算_战斗.txt'));
// [名目, 那一行的后半截, 该认成哪一种（lv 升级带、gh 神力带、bk 突破带、xp 经验条；空的是该落成朴素行）]
const V = [
  ['升级', 'LVL 41→42｜越阶击破', 'lv'], ['升级', '神力 5→6｜得一枚神域专长', 'gh'], ['升级', '神力 5级→6级', 'gh'], ['升级', '神力 5 档→6 档｜燃火', 'gh'],
  ['升级', 'GH 5→6', 'gh'], ['升级', 'LVL 300｜神力 5→6｜一处领域', 'gh'], ['升级', '神力五级→六级', 'gh'], ['升级', '神力 燃火·6→燃火·7', 'gh'], ['升级', '神力：5→神力 6', 'gh'],
  ['突破', '成躯→燃火｜点燃神火', 'bk'], ['突破', '神力 候火→成躯', 'bk'], ['经验', '+35800｜123456789/200000000｜下一级神力', 'xp'],
];
let bad = 0;
for (const [k, t, want] of V) {
  const re = new RegExp('^§MOD｜结算｜' + (k === '突破' ? '升级' : k) + '｜洛恩·维斯特｜[^\n]*$', 'm');
  const h = applyRules(base.replace(re, '§MOD｜结算｜' + k + '｜洛恩·维斯特｜' + t), rules);
  const i = h.indexOf('data-w="洛恩·维斯特"'); const card = h.slice(i, h.indexOf('<div class="js-p', i + 10) > 0 ? h.indexOf('<div class="js-p', i + 10) : i + 4000);
  const cls = want === 'gh' ? 'js-lv js-gh' : 'js-' + want;
  const m = new RegExp('<span class="js-r ' + cls + '"[^>]*>([\\s\\S]*?)</span></span>').exec(card);
  const got = m ? m[1].replace(/<\/b>/, '｜').replace(/<\/i>/g, ' ▸ ').replace(/<\/em>/, '｜').replace(/<[^>]+>/g, '').trim() : '';
  const ok = !!m && (want !== 'lv' || !card.includes('js-gh'));
  if (!ok) bad++;
  console.log((ok ? '好  ' : '坏  ') + k + '｜' + t + '  =>  ' + (got || '没认成 ' + want));
}
console.log('不对的', bad);
