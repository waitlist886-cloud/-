// 用 safe-regex 过一遍模组 json 里的显示正则：哪几条它当成危险（量词套量词）
// 12-05 千风原在平台上一条没接上，探针三回查出来：日里给模组的正则套了一道 safe-regex 那样的检查，判成危险的整条不用
// （本体卡里的正则不受这个限）。往后出模组先跑这个，危险要是 0。
//   先在随便一个临时目录 npm install safe-regex@2.1.1，再 NODE_PATH=<那个目录>/node_modules node tools/dryrun/safe_regex_check.cjs <模组.json…>
const fs = require('fs');
const safe = require('safe-regex');
for (const f of process.argv.slice(2)) {
  const d = JSON.parse(fs.readFileSync(f, 'utf8'));
  const rx = d.assistantRegexReplace || [];
  let bad = 0;
  rx.forEach((r, i) => {
    const m = r.regex.match(/^\/([\s\S]*)\/([a-z]*)$/);
    let re;
    try { re = new RegExp(m[1], m[2]); } catch (e) { console.log(f.split(/[\\/]/).pop(), i, '编不过', e.message); bad++; return; }
    const ok = safe(re);
    if (!ok) { bad++; console.log(f.split(/[\\/]/).pop(), '#' + i, '危险', r.regex.length + '字', r.replaceString.slice(0, 40)); }
  });
  console.log(f.split(/[\\/]/).pop(), '共', rx.length, '条，危险', bad);
}
