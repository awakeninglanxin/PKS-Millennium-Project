const puppeteer=require('puppeteer-core');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const F='file:///'+encodeURI('D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/SEG_AHCS_量子计算接口审计.html');
(async()=>{
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless:'new',args:['--no-sandbox','--disable-background-timer-throttling','--disable-renderer-backgrounding'],
  defaultViewport:{width:1440,height:1400,deviceScaleFactor:2}});
const p=await b.newPage(); await p.bringToFront();
await p.goto(F,{waitUntil:'load'}); await wait(700);
const hs=await p.$$('h2');
for(const idx of [1,6,7]){
  await hs[idx].scrollIntoView();
  await wait(250);
  const box=await p.evaluate((i)=>{
    const h=document.querySelectorAll('h2')[i];
    const nx=document.querySelectorAll('h2')[i+1]||document.querySelector('.foot');
    const a=h.getBoundingClientRect(), t=nx.getBoundingClientRect();
    return {x:0,y:a.top+window.scrollY, w:document.documentElement.clientWidth,
            h:Math.min(t.top-a.top-8, 1250)};
  }, idx);
  await p.screenshot({path:'sec'+idx+'.png', clip:{x:box.x,y:box.y,width:box.w,height:box.h}});
}
await b.close();
})();
