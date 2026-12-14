// 模拟叫醒：node wake_test.mjs <模组.json>。黑名单照日里的规矩一条消息一条消息认。
import fs from 'fs'; import path from 'path';
const L=JSON.parse(fs.readFileSync(process.argv[2],'utf8')).prompt.lorebook;
const R=s=>{const m=s.match(/^\/([\s\S]*)\/$/);return m?new RegExp(m[1]):{test:t=>t.includes(s)}};
const wake=msgs=>L.filter(e=>msgs.slice(-e.scanDepth).some(m=>e.triggerWords.some(t=>R(t).test(m))&&!e.blackListWords.some(t=>R(t).test(m)))).map(e=>e.content.split('\n')[0].replace(/^#+ /,''));
const D='底稿/状态栏/大框/';const S=fs.readdirSync(D).filter(f=>/^样本_.*\.txt$/.test(f)).map(f=>[f,fs.readFileSync(D+f,'utf8')]);
const c={};for(const[f,t]of S){const w=wake(['',t]);const k=w.join('、')||'（无）';(c[k]??=[]).push(f)}
for(const k in c)console.log(c[k].length,'份样本 →',k,c[k].length<4?c[k]:'');
const e='§底座｜纪元：迷宫纪1001年·萌芽月 · 阿卡迪亚·下城\n';
for(const[n,m]of Object.entries({'点名找白厄':[e+'平常一轮','我想去金穗平原找白厄'],'点名空白':[e,'去掷月城见空和白'],'预载第一面':[e+'§预载｜第一面：和真、第一面：阿库娅','好'],'白厄在场':[e+'§角色｜白厄｜人类｜立绘:白厄\n§正文','继续'],'空白在场':[e+'§角色｜空｜人类｜立绘:空\n§角色｜白｜人类｜立绘:白\n','继续'],'打起来':[e+'§角色｜白厄｜x\n此身为炬','继续'],'纷争纪有温迪':['§底座｜纪元：纷争纪900年·x\n温迪抱着琴','继续'],'纷争纪平常':['§底座｜纪元：纷争纪900年·x','继续'],'1001遇温迪':[e+'温迪抱着琴','继续'],'昴回来':[e+'§角色｜菜月昴｜x\n§预载｜昴的回归怎么写','继续'],'凑一桌':[e+'佐藤和真和桐人坐下。§预载｜同乡会','继续'],'自由开局':['迷宫纪快速开局，先去碰见贝尔']}))console.log(n,'→',wake(m).join('、'));
for(const m of ['我去找和真聊聊','碰见贝尔','对和真相一无所知','见贝尔娜大人','安娜贝尔来了','跟贝尔说一声'])console.log(m,'→',wake([e,m]).slice(1).join('、')||'（只有常驻）');
