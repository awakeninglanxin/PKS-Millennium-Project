# -*- coding: utf-8 -*-
# 补丁143（师示 2026-12-11 19:27）：材料成本浮窗右上角加「收起」按钮。
# 设计：
#   1. 浮窗 #costBox 本身 pointer-events:none，收起按钮单独 pointer-events:auto；
#   2. drawCost() 每次整块重建 innerHTML ⇒ 状态存在 box.classList('collapsed') 上，重建不丢；
#   3. click 与既有 change 一样挂在稳定父节点 #costBox 上做事件委托；
#   4. 收起只 display:none 内容（.cbody），不销毁 select 状态；再点展开。
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

def rep(old, new, tag):
    global s
    n = s.count(old)
    assert n == 1, '%s anchor count=%d' % (tag, n)
    s = s.replace(old, new, 1)
    print('  + ' + tag)

if 'p143-cost-fold' in s:
    print('patch143 already applied, skip')
    raise SystemExit(0)

# 1) CSS：右上角收起按钮 + 收起态（只隐藏 .cbody，浮窗缩成小胶囊）
_css_anchor = '    + ".costbox .cbtn:active{transform:translateY(1px)}" + chr(10), \'cost-btn-css\')'
_css_new = (
    '    + ".costbox .cbtn:active{transform:translateY(1px)}" + chr(10)\n'
    '    + ".costbox .ctog{position:absolute;right:6px;top:5px;width:15px;height:15px;line-height:13px;"\n'
    '    + "text-align:center;padding:0;border:1px solid #d9c9a8;border-radius:4px;background:#fffaf0;"\n'
    '    + "color:#8a6420;font-size:12px;font-weight:700;cursor:pointer;font-family:inherit;pointer-events:auto;z-index:3}"\n'
    '    + ".costbox .ctog:hover{background:#f6e8c4;border-color:#b8860b}" + chr(10)\n'
    '    + ".costbox.collapsed{width:auto;min-width:0;padding:5px 24px 5px 9px}" + chr(10)\n'
    '    + ".costbox.collapsed .cbody{display:none}" + chr(10)\n'
    '    + ".costbox.collapsed .ctitle{display:inline}" + chr(10)\n'
    '    + ".costbox .ctitle{display:none;font-weight:700;color:#8a6420;white-space:nowrap}" + chr(10), \'cost-btn-css\')'
)
rep(_css_anchor, _css_new, 'p143-cost-fold-css')

# 2) drawCost：两处 innerHTML 都先放按钮 + 标题，内容包进 .cbody（两个分支都要闭合）
_old_head = '''function drawCost(){
  var el = document.getElementById('costBox'); if (!el) return;
  var sel = '<div class="matrow"><label>上盘 ' + matSelHTML('matUp', P.matUp) + '</label>' +'''
_new_head = '''function drawCost(){
  var el = document.getElementById('costBox'); if (!el) return;
  /* p143-cost-fold: 状态在 box.classList 上，innerHTML 重建不丢 */
  var col = el.classList.contains('collapsed');
  var head = '<span class="ctitle">材料成本</span>' +
             '<button type="button" class="ctog" id="costTog" title="' +
             (col ? '展开' : '收起') + '">' + (col ? '+' : '−') + '</button>';
  var sel = head + '<div class="cbody"><div class="matrow"><label>上盘 ' + matSelHTML('matUp', P.matUp) + '</label>' +'''
rep(_old_head, _new_head, 'p143-drawcost-head')

_old_stale = "      '实时算会把拖动拖卡。<br>点上面那颗才算。</div>';"
_new_stale = "      '实时算会把拖动拖卡。<br>点上面那颗才算。</div></div>';"
rep(_old_stale, _new_stale, 'p143-close-stale')

_old_ok = "      m.dnName + ' ¥' + fmtPrice(m.dnPrice) + '/g（可改）</div>';"
_new_ok = "      m.dnName + ' ¥' + fmtPrice(m.dnPrice) + '/g（可改）</div></div>';"
rep(_old_ok, _new_ok, 'p143-close-ok')

# 3) click 委托：与既有 change 委托同一个 IIFE，重建后仍有效
_old_iife = '''    buildUI(); drawCost(); read1();
  });
})();'''
_new_iife = '''    buildUI(); drawCost(); read1();
  });
  /* p143-cost-fold: 右上角收起/展开，事件委托在稳定父节点上 */
  box.addEventListener('click', function(e){
    if (!e.target || e.target.id !== 'costTog') return;
    if (e.stopPropagation) e.stopPropagation();
    box.classList.toggle('collapsed');
    var t = document.getElementById('costTog');
    if (t){
      var col = box.classList.contains('collapsed');
      t.textContent = col ? '+' : '−';
      t.title = col ? '展开' : '收起';
    }
  });
})();'''
rep(_old_iife, _new_iife, 'p143-click-delegate')

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patch143 applied, chars=', len(s))
