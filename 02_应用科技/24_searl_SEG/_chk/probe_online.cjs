const puppeteer=require('puppeteer-core');
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const U='https://awakeninglanxin.github.io/cross-domain-atlas/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/02_%E5%BA%94%E7%94%A8%E7%A7%91%E6%8A%80/24_searl_SEG/SEG_AHCS_%E9%87%8F%E5%AD%90%E8%AE%A1%E7%AE%97%E6%8E%A5%E5%8F%A3%E5%AE%A1%E8%AE%A1.html';
let pass=0,fail=0;
const ok=(n,c,i)=>{ if(c){pass++;console.log('  ✓ '+n+(i!==undefined?'  ['+i+']':''));} else {fail++;console.log('  ✗ FAIL '+n+(i!==undefined?'  ['+i+']':''));} };
(async()=>{
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless:'new',args:['--no-sandbox'],defaultViewport:{width:1440,height:1000,deviceScaleFactor:1}});
const p=await b.newPage();
const errs=[]; p.on('pageerror',e=>errs.push(String(e)));
const r=await p.goto(U,{waitUntil:'load',timeout:60000});
ok('线上 HTTP 200', r.status()===200, String(r.status()));
await wait(1200);
const d=await p.evaluate(()=>({
  h2:document.querySelectorAll('h2').length,
  n227:document.getElementById('nAtSeg').textContent,
  rq:document.getElementById('rQ').textContent,
  cut:document.getElementById('radCut').textContent,
  self:document.getElementById('selfChk').textContent,
  dark:document.body.classList.contains('dark'),
  api:!!window.__segAhcs
}));
ok('10 个章节渲染', d.h2===10, String(d.h2));
ok('n(227K)=945', d.n227==='945', d.n227);
ok('5.0×10⁷', /5\.0×10⁷/.test(d.rq), d.rq);
ok('67.3%', d.cut==='67.3', d.cut);
ok('页内自检全部通过', /全部通过/.test(d.self), d.self.slice(0,10));
ok('默认亮色', d.dark===false);
ok('__segAhcs 已挂载（脚本跑通）', d.api===true);
ok('无 JS 报错', errs.length===0, errs.slice(0,1).join('')||'none');
await p.screenshot({path:'online_top.png'});
await b.close();
console.log('\n  线上：'+pass+' 通过 / '+fail+' 失败');
process.exit(fail?1:0);
})();
