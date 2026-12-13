const {chromium}=require('playwright');(async()=>{
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
const names={title:'01_title_card',map:'02_map_scene',chart:'03_chart_scene',photo:'04_photo_lower_third',sources:'05_sources_card'};
for(const f in names){await p.goto('file://'+__dirname+'/../05_style/frames.html?f='+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
 await p.screenshot({path:__dirname+'/../05_style/'+names[f]+'.png'});
 const fonts=await p.evaluate(()=>[...document.fonts].filter(x=>x.status==='loaded').map(x=>x.family+' '+x.weight));
 const small=await p.evaluate(()=>{const o=[];document.querySelectorAll('#'+new URLSearchParams(location.search).get('f')+' *').forEach(e=>{if(e.offsetParent===null&&e.tagName!=='text'&&e.tagName!=='tspan')return;const t=[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim());if(!t)return;const fs=parseFloat(getComputedStyle(e).fontSize);const r=e.getBoundingClientRect();if(fs<42)o.push('SMALL '+fs+' '+e.textContent.trim().slice(0,30));if(r.left<96-1||r.right>1824+1||r.top<54-1||r.bottom>1026+1)o.push('SAFE '+Math.round(r.left)+','+Math.round(r.top)+','+Math.round(r.right)+','+Math.round(r.bottom)+' '+e.textContent.trim().slice(0,30))});return o});
 console.log(f,[...new Set(fonts)].join(','),small.join(' | ')||'text ok');}
await b.close()})();
