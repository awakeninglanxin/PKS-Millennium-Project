/* 探针：对比正交 / 透视两种视角下，主图实际画了多少条线（lineTo 调用数） */
var out = [];
if (!window.__hook) {
  window.__hook = 1;
  window.__lc = 0; window.__mv = 0;
  var p = CanvasRenderingContext2D.prototype;
  var ol = p.lineTo, om = p.moveTo;
  p.lineTo = function () { window.__lc++; return ol.apply(this, arguments); };
  p.moveTo = function () { window.__mv++; return om.apply(this, arguments); };
}
function count(tag, js) {
  eval(js);
  window.__lc = 0; window.__mv = 0;
  __PK__.drawMain();
  out.push(tag + '  moveTo=' + window.__mv + '  lineTo=' + window.__lc);
}
var R = __PK__;
R.setPoly('Dodecahedron');
R.S.onlyEdge = false; R.S.showFace = true; R.S.tpoly = 0.5; R.S.tlines = 1;
R.S.yaw = 0; R.S.pit = 0; R.S.zom = 1;
count('正交(yaw=0,pit=0) ', '');
R.S.yaw = -45; R.S.pit = 25;
count('透视 iso(-45,25)  ', '');
R.S.yaw = 0; R.S.pit = 25;
count('透视 (0,25)      ', '');
R.S.yaw = -45; R.S.pit = 25;
R.S.showFace = false;
count('透视 iso 无面     ', '');
R.S.showFace = true;
out.push('--- 球数：should be 20 ---');
out.push('chords = ' + R.chords('Dodecahedron').length);
/* 看透视相机参数 */
var c = R.currentCam(1000, 820);
out.push('focal=' + c.focal.toFixed(3) + ' fovY=' + c.fovY.toFixed(3) +
  ' eye=[' + c.eye.map(function (x) { return x.toFixed(3); }) + ']');
out.push('scale(ortho)=' + R.orthoScaleOf('Dodecahedron', 1000, 820, R.PAD, 1).toFixed(3));
/* 采样：统计主图上的线颜色（用 offscreen 重绘并取像素） */
var cv = document.createElement('canvas'); cv.width = 400; cv.height = 328;
var g = cv.getContext('2d');
var keep = { yaw: R.S.yaw, pit: R.S.pit, zom: R.S.zom };
function sample(tag) {
  g.fillStyle = '#08070e'; g.fillRect(0, 0, 400, 328);
  var cam = R.currentCam(400, 328);
  R.paintInto(g, 'Dodecahedron', cam, 400, 328, false);   /* 只画线，不画面 */
  var d = g.getImageData(0, 0, 400, 328).data;
  var red = 0, blue = 0, lit = 0;
  for (var i = 0; i < d.length; i += 4) {
    if (d[i] + d[i + 1] + d[i + 2] > 120) {
      lit++;
      if (d[i] > d[i + 2]) red++; else blue++;
    }
  }
  out.push(tag + '  亮像素=' + lit + '  暖(红>蓝)=' + red + '  冷=' + blue);
}
R.S.yaw = 0; R.S.pit = 0; sample('正交 只画线');
R.S.yaw = -45; R.S.pit = 25; sample('透视 只画线');
return out.join('\n');
