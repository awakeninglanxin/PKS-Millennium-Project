const fs = require('fs');
const src = fs.readFileSync('AAA_诚实的空转_隐数坐标系图解.html', 'utf8');
const inject = `
<script>
window.__err = [];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
setTimeout(function(){
  var out = { err: window.__err };
  out.h = document.body.scrollHeight;
  out.sw = document.documentElement.scrollWidth;
  out.cw = document.documentElement.clientWidth;
  var wide = [];
  document.querySelectorAll('body *').forEach(function(el){
    var r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > out.cw + 2 || r.left < -2)) {
      wide.push(el.tagName + '.' + el.className + '@' + Math.round(r.left) + '-' + Math.round(r.right));
    }
  });
  out.wide = wide.slice(0, 8);
  var cvs = [];
  document.querySelectorAll('canvas').forEach(function(c){
    try {
      var g = c.getContext('2d');
      var d = g.getImageData(0, 0, c.width, c.height).data;
      var nw = 0;
      for (var k = 0; k < d.length; k += 4) { if (d[k] < 250 || d[k+1] < 250 || d[k+2] < 250) nw++; }
      cvs.push({ id: c.id, pct: +(100 * nw / (c.width * c.height)).toFixed(1), w: c.width, h: c.height });
    } catch (e) { cvs.push({ id: c.id, err: '' + e }); }
  });
  out.canvas = cvs;
  out.secs = ['s0','s1','s2','s3','s4','s5','s6','s7','s8'].filter(function(k){return !document.getElementById(k);});
  document.title = JSON.stringify(out);
}, 2500);
</script>
`;
fs.writeFileSync('_liu/qa.html', src.replace('</body>', inject + '</body>'));
console.log('qa written');
