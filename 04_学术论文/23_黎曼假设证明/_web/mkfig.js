const fs = require('fs');
const src = fs.readFileSync('AAA_黎曼假设_专题_临界线与算术之墙.html', 'utf8');
const id = process.argv[2], out = process.argv[3], scale = process.argv[4] || '1.5';
const inject = `
<script>setTimeout(function(){
  var c = document.getElementById('${id}');
  if (!c) { document.title = 'NO CANVAS'; return; }
  var cap = c.closest('figure') ? c.closest('figure').querySelector('figcaption').innerHTML : '';
  var img = c.toDataURL('image/png');
  var W = Math.round(${scale} * c.width);
  document.documentElement.innerHTML = '<body style="margin:0;padding:18px;background:#fbfaf7;font-family:Segoe UI,Microsoft YaHei,sans-serif">'
    + '<img src="' + img + '" style="width:' + W + 'px;display:block;border:1px solid #d8d2c4">'
    + '<div style="width:' + W + 'px;font-size:13px;line-height:1.7;color:#3a3630;margin-top:10px">' + cap + '</div></body>';
  document.title = 'OK ' + W;
}, 1500);</script>
`;
fs.writeFileSync(out, src.replace('</body>', inject + '</body>'));
console.log('written', out);
