var R = [];
R.push('title = ' + document.title);
R.push('readyState = ' + document.readyState);
R.push('__RV__ = ' + (typeof window.__RV__));
R.push('M3 = ' + (typeof window.M3) + ' / encodeGif = ' + (typeof window.encodeGif));
if (window.__RV__) {
  var RV = window.__RV__;
  R.push('S = ' + JSON.stringify(RV.S));
  var sc = RV.sceneOf(RV.S.a, RV.S.p, RV.S.g);
  R.push('sceneOf(5,3,1).length = ' + sc.length);
  R.push('countOf(3,4) = ' + RV.countOf(3, 4));
  R.push('sceneInfo.R = ' + RV.sceneInfo(sc).R.toFixed(4));
  var cam = RV.camFor(600, 420, sc);
  R.push('cam.scale = ' + cam.scale.toFixed(4) + ' ortho=' + cam.ortho);
  R.push('segs(L0) = ' + JSON.stringify(RV.segsFor({sU:5,r:0.5}, cam.scale)));
  R.push('lastStat = ' + JSON.stringify(RV.lastStat()));
  R.push('cvMain = ' + (document.getElementById('cvMain')||{}).width + 'x' + (document.getElementById('cvMain')||{}).height);
  var e = 0;
  ['sA','vA','sP','vP','sG','vG','sYaw','vYaw','sPit','vPit','sZom','vZom','sSpd','sQual','selScheme','ckWire','ckHalf','bReset','bPlay','bLoop','bGif','bPng','bar','barfill','tnum','gifNote','bCamNb','ptoggle','mMain','stTab','stNote','eqBox','eqNote','rvTag','rvTag2','sq0','sq1','sq2','sq3','cvQ0','cvQ1','cvQ2','cvQ3'].forEach(function(id){
    if (!document.getElementById(id)) { e++; R.push('  ✗ 缺 id: ' + id); }
  });
  R.push('缺失 id 数 = ' + e);
  var hits = document.querySelectorAll('canvas').length;
  R.push('canvas 数 = ' + hits);
  R.push('data-cam 按钮 = ' + document.querySelectorAll('[data-cam]').length);
  R.push('data-preset 按钮 = ' + document.querySelectorAll('[data-preset]').length);
}
return R.join('\n');
