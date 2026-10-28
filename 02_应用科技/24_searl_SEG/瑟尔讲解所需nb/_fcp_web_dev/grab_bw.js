/* grab_bw.js —— 默认参数下切回「原版黑白」，导出 canvas 原图（与旧版逐像素对照用） */
S.cmap = ''; S.cmode = 'comp';
S.ka = 6; S.res = 120; S.s = 2; S.z = 0; S.lw = 1;
S.bg = '#808080'; S.circle = false;
syncAll(); draw();
return document.getElementById('main').toDataURL('image/png').split(',')[1];
