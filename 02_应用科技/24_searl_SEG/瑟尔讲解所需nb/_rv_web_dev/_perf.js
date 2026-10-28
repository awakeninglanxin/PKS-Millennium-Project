var RV = window.__RV__, out = [];
[[5,3,1],[5,3,2],[5,3,3],[5,3,4],[5,4,4],[10,2,4],[3,4,3]].forEach(function(c){
  RV.S.a=c[0]; RV.S.p=c[1]; RV.S.g=c[2];
  RV.drawMain();
  var st = RV.lastStat();
  out.push('a='+c[0]+' p='+c[1]+' g='+c[2]+'  环数='+RV.countOf(c[1],c[2])+'  面片='+st.quads+'  用时='+st.ms.toFixed(1)+'ms');
});
RV.resetAll();
return out.join('\n');
