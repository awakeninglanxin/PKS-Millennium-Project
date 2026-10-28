/* 默认态（steps=3 bend=5.35 Rainbow）canvas 原图 */
resetAll();
draw();
return document.getElementById('main').toDataURL('image/png').split(',')[1];
