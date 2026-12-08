// node mk_rules.mjs <卡.json> <出.json>：从一张卡里抽出聊天页会套的显示正则（跟 build.mjs 同一个筛法），给 run.mjs 的 rules= 用。
// 顺手把 stream_gate 的样式写成 x_gate.css（run.mjs 的 xcss= 用；卡钉着的样式文件里还没有这一段）
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Z]:)/, '$1');
const [cardF, outF] = process.argv.slice(2);
const card = JSON.parse(fs.readFileSync(cardF, 'utf8'));
const rules = (card.assistantRegexReplace || []).filter((r) => r.enabled !== false && (r.messageRole === 'all' || r.messageRole === 'assistant') && (r.applyMode === 'all' || r.applyMode === 'front-end'))
  .map((r) => ({ regex: r.regex, rep: r.replaceString, name: r.name || r.title || '' }));
fs.writeFileSync(path.join(here, outF), JSON.stringify(rules));
const ROOT = process.env.ALDRAN_ROOT || 'E:/aldran_art';
const py = 'import sys;sys.path.insert(0,"' + ROOT + '/底稿/状态栏/大框");sys.dont_write_bytecode=True;import stream_gate as S;sys.stdout.reconfigure(encoding="utf-8");sys.stdout.write(S.CSS.replace("@R@",".custom-styles .rili-markdown-renderer:has(.sz-hud)"))';
fs.writeFileSync(path.join(here, 'x_gate.css'), execFileSync('python', ['-I', '-X', 'utf8', '-c', py], { encoding: 'utf8' }));
console.log('显示正则', rules.length, '条 →', outF, '；x_gate.css', fs.statSync(path.join(here, 'x_gate.css')).size);
