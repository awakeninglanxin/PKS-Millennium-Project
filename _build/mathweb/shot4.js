const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe', headless:'new', args:['--allow-file-access-from-files','--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:1280,height:1000,deviceScaleFactor:1});
  await p.goto('file:///'+process.argv[2].replace(/\\/g,'/'),{waitUntil:'load'});
  await new Promise(r=>setTimeout(r,400));
  await p.evaluate(()=>document.getElementById('m0').scrollIntoView());
  await new Promise(r=>setTimeout(r,250));
  await p.screenshot({path:'shots/hub_m0.png'});
  const ov = await p.evaluate(()=>({sw:document.documentElement.scrollWidth,iw:innerWidth}));
  console.log(JSON.stringify(ov));
  await b.close();
})();
