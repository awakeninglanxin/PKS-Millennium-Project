/* 真机在线对拍：node live_check.js <端口> <页面文件名> <verify_core.js> */
'use strict';
const fs = require('fs'), path = require('path');
const cdp = require(path.join(__dirname, '..', '_shared', 'cdp.js'));
(async () => {
  const c = await cdp(process.argv[2] || '9361');
  const url = 'http://127.0.0.1:8792/' + encodeURIComponent(process.argv[3]);
  if (decodeURIComponent(c.target.url) !== url) await c.navigate(url);
  const core = fs.readFileSync(process.argv[4], 'utf8');
  const res = await c.ev('(function(){var R={pass:0,fail:0,report:[],' +
    'ok:function(n,cond,extra){if(cond)R.pass++;else{R.fail++;R.report.push("FAIL "+n+(extra?" ["+extra+"]":""));}},' +
    'allOk:function(){return R.fail===0;}};\n' + core + '\n' +
    'return {pass:R.pass,fail:R.fail,report:R.report};})()');
  console.log('在线对拍 通过 ' + res.pass + ' 项，失败 ' + res.fail + ' 项');
  res.report.forEach(l => console.log('  ' + l));
  c.close();
  process.exit(res.fail ? 1 : 0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
