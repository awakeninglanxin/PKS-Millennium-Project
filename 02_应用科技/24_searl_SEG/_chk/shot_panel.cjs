const puppeteer=require('puppeteer-core');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const F='file:///'+encodeURI('D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/SEG_AHCS_量子计算接口审计.html');
(async()=>{
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless:'new',args:['--no-sandbox','--disable-background-timer-throttling','--disable-renderer-backgrounding'],
  defaultViewport:{width:1440,height:1000,deviceScaleFactor:2}});
const p=await b.newPage(); await p.bringToFront();
await p.goto(F,{waitUntil:'load'}); await wait(800);
// 顶部
await p.screenshot({path:'top.png'});
// 面板：先拖到 SEG 点
const seg=await p.evaluate(()=>{const LO=Math.log10(0.008),HI=Math.log10(350);
  return Math.round((Math.log10(227)-LO)/(HI-LO)*1000);});
await p.$eval('#tS',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));},seg);
await wait(200);
const el=await p.$('.panel');
await el.screenshot({path:'panel_seg.png'});
// 拖到底 10 mK
const lo=await p.evaluate(()=>{const LO=Math.log10(0.008),HI=Math.log10(350);
  return Math.round((Math.log10(0.012)-LO)/(HI-LO)*1000);});
await p.$eval('#tS',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));},lo);
await wait(200);
await (await p.$('.panel')).screenshot({path:'panel_mk.png'});
await b.close();
})();
