// 12-05：从现行手机那一份出几份变体，各放一个目录（文件名不变，vlist 的 dir= 认）
import fs from 'node:fs';
import { flat, join } from './cssparse.mjs';
const M = 'aldran_m_c22e86734408.css', MP = 'aldran_m_por_maze_cf49860afbfa.css';
const R = flat(fs.readFileSync('css/' + M, 'utf8'));
const out = (dir, css, por) => { fs.mkdirSync(dir, { recursive: true }); for (const f of fs.readdirSync('css')) fs.copyFileSync('css/' + f, dir + '/' + f); fs.writeFileSync(dir + '/' + M, css); if (por != null) fs.writeFileSync(dir + '/' + MP, por); console.log(dir, Math.round(css.length / 1024), 'KB', css.split('{').length); };
out('css_nohas', join(R.filter((r) => r.at || !/:has\(/.test(r.sel))));
out('css_noattr', join(R.filter((r) => r.at || !/\[data-[a-z-]+[*^$]?="/.test(r.sel))));
console.log('规则', R.length, '带:has', R.filter((r) => /:has\(/.test(r.sel || '')).length, '带[data-x="…"]', R.filter((r) => /\[data-[a-z-]+[*^$]?="/.test(r.sel || '')).length);
