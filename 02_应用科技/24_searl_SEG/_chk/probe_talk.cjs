const puppeteer=require('puppeteer-core');
const fs=require('fs'), path=require('path');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const TALK='D:/AAA我的文件/AAA_演讲入口_60分钟.html';
const F='file:///'+encodeURI(TALK);
let pass=0,fail=0;
const ok=(n,c,i)=>{ if(c){pass++;console.log('  ✓ '+n+(i!==undefined?'  ['+i+']':''));} else {fail++;console.log('  ✗ FAIL '+n+(i!==undefined?'  ['+i+']':''));} };
(async()=>{
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless:'new',args:['--no-sandbox','--disable-background-timer-throttling','--disable-renderer-backgrounding'],
  defaultViewport:{width:1440,height:1000,deviceScaleFactor:2}});
const p=await b.newPage(); await p.bringToFront();
const errs=[]; p.on('pageerror',e=>errs.push(String(e)));
await p.goto(F,{waitUntil:'load'}); await wait(600);

console.log('\n=== 置顶入口 ===');
const q=await p.evaluate(()=>{
  const cards=[...document.querySelectorAll('#qv .qg a.q')];
  return { n:cards.length,
    items:cards.map(a=>({i:a.querySelector('.qi').textContent, t:a.querySelector('.qt').textContent.trim(),
      h:a.getAttribute('href')})),
    head:document.querySelector('#qv .qh b').textContent };
});
ok('置顶入口 5 张卡', q.n===5, String(q.n));
ok('标题写明「五份」', /五份/.test(q.head), q.head);
ok('第 ⑤ 张是 SEG×AHCS', /SEG × AHCS/.test(q.items[4].t), q.items[4].t);
ok('⑤ 的编号是 ⑤', q.items[4].i==='⑤', q.items[4].i);
const abs=path.resolve(path.dirname(TALK), q.items[4].h);
ok('⑤ 指向的文件本地存在', fs.existsSync(abs), path.basename(abs));

console.log('\n=== 物段卡片 ===');
const wu=await p.evaluate(()=>{
  const links=[...document.querySelectorAll('.sec .pg')].map(a=>({t:a.querySelector('.ttl').textContent.trim(),h:a.getAttribute('href')}));
  return links.filter(x=>/SEG/.test(x.t)||/AHCS/.test(x.t));
});
ok('「物」段有 SEG×AHCS 卡', wu.length===1, wu.length?wu[0].t.slice(0,22):'none');
ok('该卡链接落地存在', wu.length===1 && fs.existsSync(path.resolve(path.dirname(TALK), wu[0].h)));

console.log('\n=== 布局 ===');
const lay=await p.evaluate(()=>{
  const g=document.querySelector('#qv .qg');
  const cs=getComputedStyle(g).gridTemplateColumns;
  const cols=cs.split(' ').length;
  const rects=[...g.querySelectorAll('a.q')].map(a=>Math.round(a.getBoundingClientRect().top));
  const rows=[...new Set(rects)].length;
  return {cols, rows, cs, ov:document.body.scrollWidth-document.documentElement.clientWidth};
});
ok('桌面端 5 张排成 1 行（5 列）', lay.cols===5 && lay.rows===1, lay.cols+' 列 / '+lay.rows+' 行');
ok('无横向溢出', lay.ov<=2, lay.ov+'px');

console.log('\n=== 报错 ===');
ok('无 pageerror', errs.length===0, errs.slice(0,1).join('')||'none');

console.log('\n=== 截图 ===');
const qv=await p.$('#qv');
await qv.screenshot({path:'talk_qv.png'});
await b.close();

// 手机
const b2=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless:'new',args:['--no-sandbox'],defaultViewport:{width:390,height:844,deviceScaleFactor:2,isMobile:true,hasTouch:true}});
const m=await b2.newPage();
const me=[]; m.on('pageerror',e=>me.push(String(e)));
await m.goto(F,{waitUntil:'load'}); await wait(600);
const mq=await m.evaluate(()=>{
  const g=document.querySelector('#qv .qg');
  const cols=getComputedStyle(g).gridTemplateColumns.split(' ').length;
  return {cols, ov:document.body.scrollWidth-document.documentElement.clientWidth,
          n:g.querySelectorAll('a.q').length};
});
ok('手机端 5 张卡都在', mq.n===5, String(mq.n));
ok('手机端无横向溢出', mq.ov<=2, mq.ov+'px');
await m.screenshot({path:'talk_mobile.png'});
await b2.close();

console.log('\n============================');
console.log('  结果：'+pass+' 通过 / '+fail+' 失败');
console.log('============================');
process.exit(fail?1:0);
})();
