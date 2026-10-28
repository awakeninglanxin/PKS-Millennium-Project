# -*- coding: utf-8 -*-
"""追加 §4.5 来源记录与当日工作日志（读数用落盘后实测值）"""
import io
import os

SRC = '链接源自.txt'
LOG = 'C:/Users/ThinkPad/WorkBuddy/2026-09-02-16-30-24/.workbuddy/memory/2026-10-17.md'

BLOCK = '''

================================================================================
【2026-10-17 追加】10_Trexar 新增 §4.5「装到机器上：它究竟接在哪一端」
================================================================================
问题来源：老师问「Trexar 是怎么连接振动源头机器，比如 Dynasphere 或者其它的机器」

一、SVP 逐页核证（本轮新抓，均为 verbatim）
  https://svpwiki.com/Trexar
  https://svpwiki.com/Trexnonar
  https://svpwiki.com/Trextrinar
  https://svpwiki.com/Bixar
  https://svpwiki.com/nodal-transmitter
  https://svpwiki.com/Telephone-Head
  https://svpwiki.com/Sympathetic-Transmitter
  https://svpwiki.com/siren
  https://svpwiki.com/Chladni-wave-plate
  https://svpwiki.com/vibratory-disk
  https://svpwiki.com/Dynasphere
  https://svpwiki.com/20.02---Keely-Describing-Dynasphere-Construction
  https://svpwiki.com/Globe-Motor
  https://svpwiki.com/19.03---Philosophy-of-Transmission-and-Rotation-of-Musical-Sphere

二、关键原文（已写入页面，逐字）
  1) 两端接法（Snell, The Book，见 Trexar 页）
     "connected at one end with the vibratory machine which is the source of power and at its
      other end with the engine or cannon"
  2) 中继接法（Snell p.4，见 nodal transmitter / Telephone-Head / siren）
     "...the scale of ninths which is placed at the base of the vibratory transmitter with the
      telephone head ... by rotating the siren so as to induce a sympathetic communication along
      the nodal transmitter, or wire, that associates the two instruments."
  3) ★ 否定项（Keely, 19.03）
     "The action induced by the mouth organ, transmitted at a distance from the sphere
      without any connection of wire ..."  -> Dynasphere 是无线感应，不接 Trexar
     "The dark side of the shell, which represents fifty per cent of its full area, is the
      receptive area ... to bombard upon"   -> 接收面 = 涂黑半球（50%）
  4) 单线负载（Snell p.3 / Sympathetic-Transmitter）
     "the positive end of the wire having been attached" / "upon changing the positive to the
      negative"  -> 单线、极性反转即升降反向
  5) 材料史冲突
     vibratory disk 页与 Bixar 页都说「八年」做出的是 platinum and silver（两段，无金）；
     Trexar 页却说「八年」做出的是 silver, gold and platinum（三段）。
     -> 史料内部不一致，页面如实标为「存疑」，并给出「金段为补齐 3:6:9 三联」的推断（明标为推断）

三、原图（下载后放大目视核对，已 base64 内嵌进页面，单文件自包含）
  http://svpwiki.com/imagesCOS/The_Engine_1.jpg   -> SVP Fig 19.12「THE ENGINE」
       可见：球左轴承座出线 -> 经六角压紧接头 -> 接基座前方横卧玻璃管左端（右端带小手轮）
       判读：端接件形制是管接头，不是电端子
  http://svpwiki.com/imagesCOS/Globe_Motor.jpg    -> SVP Fig 19.05「GLOBE MOTOR AND PROVISIONAL ENGINE」
       可见：两根细线在球体上方悬空跨越至临时发动机顶部；图注未说明这两根线是什么
  http://svpwiki.com/imageswiki/Siren.jpg         （siren 实物图，未内嵌）

四、新增计算（独立于页面实现，探针用 Node 侧 SI 直代重算）
  机械阻抗（0.3 mm 银线）Z0 = rho*c*A = 2.086 N.s/m，c = 2812.88 m/s
  集中质量串联阻抗 Zs = j*w*m；Gamma = Zs/(2Z0+Zs)；R = |Gamma|^2
  1.0 mm 金珠（m = 10.11 mg）：R(20k) = 8.51% / R(180k) = 88.24% / R(1.62M) = 99.84%
  周期阵列色散 cos(qa) = cos(ka) - [w*m/(2Z0)]*sin(ka)
  双频（20k & 180k）同通窗口：周期 7.81 mm（= 180 kHz 半波长）、单窗宽 1.73 mm、5-150 mm 内 17 个
  三频（加 1.62M）同通总宽仅 0.81 mm（占全程 0.56%）

五、页面状态（落盘后实测，铁律 174）
  390,084 B / 357,404 码点 / 2,511 行 / 10 canvas / 2 img / 0 裸 LF / 0 反斜杠引号
  md5 c66e7cf844ee7d5d3cdc007c2c49a7ab
  探针 _check/_z_trex10.js：80 项 -> 99 项，全过 0 失败

六、本轮新铁律候选
  (1) Python 用 open(encoding='utf-8') 默认通用换行，会把 CRLF 读成 LF，
      导致带 \\r\\n 的 old_string 永远匹配不到 -> 改文件必须 open(..., newline='')
  (2) 内嵌 base64 大图会显著撑大单文件；先压到目标显示宽度的 1.5 倍再编码，
      并给 <img> 加 max-width，否则竖长图会把版面拉出上千像素空白
  (3) 画布标题与“频率标注”分处两行时必须留 >=16px，否则 10px 小字会压在 11px 标题上
'''

LOG_BLOCK = '''

## 2026-10-17（续）· 10 号页 §4.5「Trexar 怎么接振动源机器」

老师问：Trexar 是怎么连接振动源头机器（Dynasphere 或其它）。逐页核 SVP 14 个页面后得到结论：

- **三条接法，互不相同**：A 有线中继（vibratory transmitter → nodal transmitter 导线 → disintegrator）；
  B 无线感应（口琴 → 空气 → Dynasphere）；C 单线负载（sympathetic transmitter → 银铂线 → 飞艇/金属球/炮）。
- **关键否定**：Keely 原文 19.03 亲口说 Dynasphere 是「without any connection of wire」，
  接收面是涂黑的半球（50% 面积）被声波轰击；Dynasphere 与 20.02 构造页**零命中** Trexar/金银铂/wire/node。
  => 「Trexar 接 Dynasphere」这个常见说法在原文里没有依据。
- **源端注入件**：telephone head（电话听筒头）+ scale of ninths，激励靠**旋转 siren**（可调频声源）。
- **材料史硬矛盾**：「八年」在 Bixar 页指银+铂两段，在 Trexar 页指银+金+铂三段 —— 如实标「存疑」。
- **图像证据**：下载 SVP 原图放大目视。Fig 19.12 可见球左轴承出线经六角**管接头**接横卧玻璃管；
  Fig 19.05 可见两根细线悬空跨过球体到临时发动机。两图都**不能**证明那就是 Trexar（看不出分段/珠节点）。
- **节点加载声学**：1 mm 金珠在 0.3 mm 银线上 R(20k)=8.5%、R(180k)=88.2%、R(1.62M)=99.8%
  => 珠子频率越高越像镜子，「用珠子把 20 kHz 抬到 180 kHz」在纯线性声学上方向相反。
  周期阵列 = 一维声子晶体；双频同通窗口周期 7.81 mm（=180k 半波长）、单窗 1.73 mm、共 17 个；
  三频同通总宽仅 0.81 mm。这是「调珠间距」唯一能对上的现代工程读法（B+）。

交付：§4.5 新增（含 2 张内嵌原图 + 图 8 接线拓扑 + 图 9 节点加载），nav ④ 改为「制作与接线」。
读数 390,084 B / 357,404 码点 / 2,511 行 / 10 canvas / 2 img / md5 c66e7cf8…
探针 80 → 99 项全过。新增经验：open() 通用换行会把 CRLF 读成 LF，改文件须 newline=''。
'''


def append(path, text):
    if not os.path.exists(path):
        print('不存在:', path)
        return False
    b = open(path, 'rb').read()
    crlf = b.count(b'\r\n') > 0
    body = text.replace('\r\n', '\n')
    if crlf:
        body = body.replace('\n', '\r\n')
    with open(path, 'ab') as f:
        f.write(body.encode('utf-8'))
    print('appended', os.path.getsize(path), len(b), '->', os.path.getsize(path) - len(b), 'bytes ', path)
    return True


append(SRC, BLOCK)
append(LOG, LOG_BLOCK)
