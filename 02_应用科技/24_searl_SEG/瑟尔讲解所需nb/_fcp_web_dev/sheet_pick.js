/* sheet_pick.js —— 原版黑白 vs hsv 三种上色方式，大图并排（定默认用） */
const CELL = 520, LAB = 28;
const ITEMS = [
  { cmap: '', cmode: 'comp', label: '原版黑白（不用 cmap）' },
  { cmap: 'hsv', cmode: 'comp', label: 'hsv / comp 互补双色' },
  { cmap: 'hsv', cmode: 'dark', label: 'hsv / dark 明暗同色' },
  { cmap: 'hsv', cmode: 'same', label: 'hsv / same 整条同色' }
];
const cv = document.getElementById('main');
const big = document.createElement('canvas');
big.width = ITEMS.length * CELL;
big.height = CELL + LAB + 12;
const g = big.getContext('2d');
g.fillStyle = '#0e0c14'; g.fillRect(0, 0, big.width, big.height);
setP('ka', 7); setP('res', 150); setP('s', 2.5); setP('z', 0.6);
for (let i = 0; i < ITEMS.length; i++) {
  S.cmode = ITEMS[i].cmode;
  setCmap(ITEMS[i].cmap);
  draw();
  g.drawImage(cv, i * CELL + 6, 6, CELL - 12, CELL - 12);
  g.fillStyle = '#e8e4f5'; g.font = '15px "Microsoft YaHei",monospace';
  g.fillText(ITEMS[i].label, i * CELL + 10, CELL + 10);
}
S.cmode = 'comp'; setCmap('hsv');
return big.toDataURL('image/png').split(',')[1];
