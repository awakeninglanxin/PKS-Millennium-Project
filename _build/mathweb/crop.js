const puppeteer = require('puppeteer-core');
(async () => {
  const b = await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe', headless:'new', args:['--allow-file-access-from-files','--no-sandbox']});
  const p = await b.newPage();
  await p.setViewport({width:1440,height:900,deviceScaleFactor:2});
  await p.goto('file:///'+process.argv[2].replace(/\\/g,'/'),{waitUntil:'load'});
  await new Promise(r=>setTimeout(r,3000));
  await p.screenshot({path:'shots/crop_center.png', clip:{x:380,y:280,width:420,height:130}});
  await b.close();
})();
