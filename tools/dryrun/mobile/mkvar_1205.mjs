// 12-05：从现行手机那一份出几份变体，各放一个目录（文件名不变，vlist 的 dir= 认）
import fs from 'node:fs';
import { flat, join } from './cssparse.mjs';
const M = 'aldran_m_c22e86734408.css', MP = 'aldran_m_por_maze_cf49860afbfa.css';
const R = flat(fs.readFileSync('css/' + M, 'utf8'));
const out = (dir, css, por) => { fs.mkdirSync(dir, { recursive: true }); for (const f of fs.readdirSync('css')) fs.copyFileSync('css/' + f, dir + '/' + f); fs.writeFileSync(dir + '/' + M, css); if (por != null) fs.writeFileSync(dir + '/' + MP, por); console.log(dir, Math.round(css.length / 1024), 'KB', css.split('{').length); };
out('css_nohas', join(R.filter((r) => r.at || !/:has\(/.test(r.sel))));
out('css_noattr', join(R.filter((r) => r.at || !/\[data-[a-z-]+[*^$]?="/.test(r.sel))));
console.log('规则', R.length, '带:has', R.filter((r) => /:has\(/.test(r.sel || '')).length, '带[data-x="…"]', R.filter((r) => /\[data-[a-z-]+[*^$]?="/.test(r.sel || '')).length);
// 12-05 合成层：全关动画；只把 fill 的 forwards、both 拿掉（看层数，样子会不对）
out('css_noanim', join(R) + '\n.custom-styles *,.custom-styles *::before,.custom-styles *::after{animation:none!important;transition:none!important}');
out('css_nofill', join(R.map((r) => r.at ? r : { ...r, text: r.text.replace(/(animation(?:-fill-mode)?\s*:[^;}]*?)\b(forwards|both)\b/g, '$1none'), body: r.body })));
