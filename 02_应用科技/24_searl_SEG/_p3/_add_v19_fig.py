# -*- coding: utf-8 -*-
"""把老师提供的《seg vs托克马克.png》作为「A-0 底本原图」嵌入 ⑲ 视图。
   · 原图 2048×1152 / 3.29 MB / 右下角水印「元宝 AI生成」⇒ 标 B 级 · 待核
   · 用页面既有的 figure/figcaption 文风，新增 .figraw 类（整幅宽图，点击放大）
"""
import io, os, urllib.parse

ROOT = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG'
P = os.path.join(ROOT, 'SEG充磁三明治_三种磁场仿真.html')
IMG_DIR = os.path.join(ROOT, '相关图片')

# ── 0. 用真实文件名生成 URL（含空格 ⇒ 百分号编码），避免手写错 ──
names = [n for n in os.listdir(IMG_DIR) if n.startswith('seg') and '托克' in n]
assert len(names) == 1, names
name = names[0]
url = urllib.parse.quote(name)
print('图片实际文件名 :', repr(name))
print('width/height   :', end=' ')
from PIL import Image
im = Image.open(os.path.join(IMG_DIR, name)); print(im.size, '%.2f MB' % (os.path.getsize(os.path.join(IMG_DIR, name))/1048576))
SRC = '相关图片/' + url

s = io.open(P, encoding='utf-8').read()
n0 = len(s)

# ── 1. CSS：新增 .figraw ──
anchor_css = u'  .figgrid.wave figcaption b { color:var(--txt); }'
assert s.count(anchor_css) == 1
CSS = anchor_css + u'''
  /* ── ⑲ 底本原图（元宝 AI 生成对照图 · v3.60）：整幅宽图按容器宽自适应，点击可放大到原始像素 ── */
  .figraw { margin:12px 0 4px; background:var(--panel2); border:1px solid var(--line); border-radius:8px; overflow:hidden; }
  .figraw img { display:block; width:100%; max-width:100%; height:auto; background:#f5f7fc;
                border-bottom:1px solid var(--line); cursor:zoom-in; }
  .figraw figcaption { padding:8px 11px; font-size:11.5px; color:var(--dim); line-height:1.62; }
  .figraw figcaption b { color:var(--txt); }
  .figraw.zoom { overflow-x:auto; overflow-y:hidden; }
  .figraw.zoom img { width:2048px; max-width:none; cursor:zoom-out; }'''
s = s.replace(anchor_css, CSS, 1)

# ── 2. 正文：在 §A 卡之前插入 A-0 卡 ──
anchor_card = u'''  <div class="card">
    <h3 class="h3s">A · 七维度对照表（元宝原表，逐行照录）</h3>'''
assert s.count(anchor_card) == 1
CARD = u'''  <div class="card" style="border-color:#8a2b00">
    <h3 class="h3s">A-0 · 底本原图：老师提供的「SEG vs 磁笼」对照图
      <span class="ev b">B 级 · 第三方 / AI 生成 · 待核</span></h3>
    <p class="desc">
      老师 2026-10-11 提供的对照图（<code>相关图片/''' + name + u'''</code>，2048×1152）。
      <b>点图可放大到原始像素，再点一次还原。</b>
    </p>
    <figure class="figraw" id="fig019raw">
      <img src="''' + SRC + u'''"
           alt="SEG vs 磁笼 对照图：左＝SEG 同心环装置（标注「未经独立验证」）／右＝磁笼 托卡马克·仿星器；中列六行对照：能量流、磁场来源、谁在动、工作介质、冷热分布、验证状态；底部「看起来处处相反，其实三处相同」"
           title="点击放大 / 还原（原图 2048×1152）"
           onclick="document.getElementById('fig019raw').classList.toggle('zoom')">
      <figcaption>
        <b>图里有什么</b>：左＝<b>SEG 同心环装置</b>，图上自带标签「<b>未经独立验证</b>」；右＝<b>磁笼：托卡马克 / 仿星器</b>；
        中间<b>六行</b>逐项对照（能量流 · 磁场来源 · 谁在动 · 工作介质 · 冷热分布 · 验证状态）；
        底部结论条「<b>看起来处处相反，其实三处相同</b>」；右下角收束句「<b>每处「相反」，都指向同一件事 —— 把输入说成输出</b>」。
        <br><b>来源与等级</b>：图像右下角水印为「<b>元宝 AI生成</b>」⇒ 属
        <span class="ev b">B 级</span> <b>第三方综述 / AI 生成图</b>，<b>不是实测数据、不是原始论文</b>。
        图中每个数字（含 Q≈0.67、Q=10）都请按 B 级对待。
        <br><b>与本页四块的对应</b>：底图六行 ↔ 本页 <b>§A</b> 的对照表
        （本页表多出「输出形式 / 尺度」两行；底图的「验证状态」一行本页放在 <b>§E</b> 的取证链表里，故不在表内）；
        底图底部的「三处相同」＝ ① 磁场不做功 → <b>§C-1</b>、② 都在追求对称 → <b>§C-2</b>、
        ③ 不是同一类东西（真正的对手是仿星器）→ <b>§C-4</b>。
        （本页 §C-3「磁面 / 旋转变换在 SEG 上不存在」是底图未涉及的补充。）
        <br>🔴 <b>口径不可跨</b>：底图把「JET 的 Q≈0.67」与「SEG 主张的净输出」<b>并排</b> ——
        <b>并排可以，相除不行</b>（前者实测、后者主张）。
      </figcaption>
    </figure>
    <p class="srcnote">
      ★ <b>逐行核对记录</b>（本页把底图与元宝正文对照过）：六行措辞一致，
      例如底图「真实的<b>氘氚</b>等离子体」＝本页 §A 表的「<b>D-T 等离子体</b>」；
      <b>未发现相互矛盾之处</b>。若日后发现冲突，以元宝正文与本页表为准，并在表内标注差异。
    </p>
  </div>

''' + anchor_card
s = s.replace(anchor_card, CARD, 1)

# ── 3. 版本号与标签 ──
h1_old = u'交互仿真 <span style="font-size:13px;color:#32425b">v3.58</span></h1>'
h1_new = u'交互仿真 <span style="font-size:13px;color:#32425b">v3.60</span></h1>'
assert s.count(h1_old) == 1
s = s.replace(h1_old, h1_new, 1)

h2_old = u'<span style="font-size:13px;color:#32425b">v3.59 新增</span></h2>'
h2_new = u'<span style="font-size:13px;color:#32425b">v3.59 新增 · v3.60 加 A-0 底本原图</span></h2>'
assert s.count(h2_old) == 1
s = s.replace(h2_old, h2_new, 1)

# ── 4. 页脚更新日志 ──
ft_old = u'并补上本页自建立以来<b>一直缺失的 <code>&lt;/main&gt;</code> 闭合标签</b>（置于页尾，零视觉影响）。</footer>'
ft_new = (u'并补上本页自建立以来<b>一直缺失的 <code>&lt;/main&gt;</code> 闭合标签</b>（置于页尾，零视觉影响）。'
          u'<br><b>v3.60</b> 在 <b>⑲ SEG × 托卡马克</b>卡内新增 <b>A-0 底本原图</b> ——'
          u'贴入老师提供的《seg vs 托克马克.png》（2048×1152 · 元宝 AI 生成，标 <b>B 级 · 待核</b>，'
          u'并注明水印来源），整幅宽图自适应 + <b>点击放大到原始像素</b>；'
          u'同时写明三条对应关系：底图六行 ↔ 本页 <b>§A</b> 表、底图「三处相同」↔ <b>§C-1 / C-2 / C-4</b>、'
          u'底图「验证状态」行 ↔ 本页 <b>§E</b>；页首版本号 <b>v3.58 → v3.60</b>'
          u'（⚠️ 页脚开头仍写 v3.31，是否统一<b>待老师定夺</b>，本次未动）。</footer>')
assert s.count(ft_old) == 1
s = s.replace(ft_old, ft_new, 1)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('OK  chars %d -> %d  (delta %+d)' % (n0, len(s), len(s)-n0))
