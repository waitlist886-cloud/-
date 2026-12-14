// 别处来的人那一节的走查和截图：CDP_PORT=9377 node tools/shot_guests.mjs <出目录>（要先起无头 Chrome 和 8774 的本地服务）
import fs from 'fs';
const P=process.env.CDP_PORT||9377,O=process.argv[2];fs.mkdirSync(O,{recursive:true});
const U='http://localhost:8774/'+encodeURI('小样_此刻书/local.html');const sl=ms=>new Promise(r=>setTimeout(r,ms));
for(const[w,h,m,nm]of[[1920,945,0,'电脑'],[390,844,1,'手机']]){
 const t=await(await fetch(`http://127.0.0.1:${P}/json/new?about:blank`,{method:'PUT'})).json();const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
 let id=0;const wait={},err=[];ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id)wait[d.id]?.(d.result);if(d.method==='Runtime.exceptionThrown')err.push(d.params.exceptionDetails.text+(d.params.exceptionDetails.exception?.description||''));if(d.method==='Network.responseReceived'&&d.params.response.status>=400)err.push(d.params.response.status+' '+decodeURI(d.params.response.url))};
 const c=(method,params={})=>new Promise(r=>{wait[++id]=r;ws.send(JSON.stringify({id,method,params}))});const ev=async x=>(await c('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true})).result?.value;
 const shot=async(n,clip)=>fs.writeFileSync(`${O}/${nm}_${n}.jpg`,Buffer.from((await c('Page.captureScreenshot',{format:'jpeg',quality:86,...(clip?{clip:{...clip,scale:1},captureBeyondViewport:true}:{})})).data,'base64'));
 await c('Page.enable');await c('Runtime.enable');await c('Network.enable');await c('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:!!m});
 await c('Page.navigate',{url:U});await sl(4500);
 await ev(`document.querySelectorAll('#guests img').forEach(i=>i.loading='eager');document.querySelector('#guests').scrollIntoView();1`);for(let i=0;i<60&&!(await ev(`[...document.querySelectorAll('#guests img')].every(i=>i.complete&&i.naturalWidth)`));i++)await sl(500);
 const b=JSON.parse(await ev(`(()=>{const r=document.querySelector('#guests').getBoundingClientRect();return JSON.stringify({x:0,y:r.top+scrollY,width:r.width,height:r.height})})()`));
 await ev(`document.querySelector('#bar').style.visibility='hidden'`);await shot('整节',b);await ev(`document.querySelector('#bar').style.visibility=''`);
 console.log(nm,await ev(`JSON.stringify({卡:document.querySelectorAll('.gc').length,图坏:[...document.querySelectorAll('#guests img')].filter(i=>!i.naturalWidth).length,横向溢出:document.documentElement.scrollWidth-innerWidth,字出框:[...document.querySelectorAll('.gc .nm b,.gc .nm small')].filter(e=>e.scrollWidth>e.clientWidth+1).length})`));
 for(const n of['阿库娅','白厄','白','路迪乌斯']){await ev(`document.querySelector('.gc[data-p="${n}"]').click()`);await sl(1500);if(n==='白厄')await ev(`document.querySelector('#pf .otabs [data-o="5"]').click()`);await sl(600);await shot('档案_'+n);
  if(n==='阿库娅'){await ev(`document.querySelector('#pf .box').scrollTop=9999;document.querySelector('#pf').scrollTop=9999`);await sl(500);await shot('档案_阿库娅_末尾')}
  await ev(`document.querySelector('#pf .x').click()`);await sl(500)}
 console.log('每位档案',await ev(`(async()=>{const o=[];for(const b of document.querySelectorAll('.gc')){b.click();await new Promise(r=>setTimeout(r,350));const p=document.querySelector('#pf');if(p.querySelector('h3').textContent!==b.dataset.p||p.querySelectorAll('.otabs button').length!==(b.dataset.p==='白厄'?6:5)||p.querySelectorAll('.faces i').length!==9||/\\*\\*|★|裁定/.test(p.innerText)||!/之章 · /.test(p.querySelector('.tags').textContent))o.push(b.dataset.p);p.querySelector('.x').click();await new Promise(r=>setTimeout(r,350))}return '不对的 '+o.length+' '+o})()`),'报错',err.length,err.slice(0,4));
 await fetch(`http://127.0.0.1:${P}/json/close/${t.id}`);ws.close();}
