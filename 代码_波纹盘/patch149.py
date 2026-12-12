# -*- coding: utf-8 -*-
"""补丁149（师示 2026-12-11）：板厚台阶根治。
根因：q 档板厚沿法向偏移用的 (QNR,QNY) 是 θ=0 冻结母线法向，无周向分量；
      N_arm>0 时曲面被相位 -arm·θ 螺旋扭转，真实法向有周向分量且随 θ 变，
      旧法向与真实法向夹角 mean 14.7°/max 73° ⇒ 板厚投影不等 ⇒ 多阶台阶。
修法（方案A 真曲面法向）：posAt() 的 q 分支，arm>0 时改用 nAt(ii,jj)（含周向分量的真实曲面法向），
      arm=0 仍走 QNR/QNY（已实测与真法向夹角 0.01°，保持画面不变）。
      nAt 是 22_/27_ 档成熟算法，本补丁只把它在 q+螺旋档启用。
备份 .bak_before_p149 已由外部 cp。"""
import io

GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
before = len(s)

def rep(old, new, tag):
    global s
    c = s.count(old)
    if c != 1:
        raise SystemExit('[锚点失败] %s 命中 %d 次\n%r' % (tag, c, old[:160]))
    s = s.replace(old, new)

# 定位：补丁111 的 C_posAt_NEW 就是生成器里写入 posAt q 分支的那段文本
OLD = """_P111_C_posAt_NEW = \"    if (PROF_SRC === 'q'){\\n      /* ★ 补丁111：板厚沿蛋弧母线法向（垂直于原波纹曲面），不再沿纯 y 平移。\\n         内表面 d=0 就是设计面、一点不动；外表面 d=tN 沿法向朝外长。\\n         (nr,ny) 预计算自母线中心差分，dr→0 处用 (0,sgn) 兜底，不炸、不钩状自交。 */\\n      var nr = QNR ? QNR[ii] : 0, ny = QNY ? QNY[ii] : 1;\\n      out[0] = x0 + d*nr*cth[jj]; out[1] = y0 + d*ny; out[2] = z0 + d*nr*sth[jj];\\n      return out;\\n    }\""""

NEW = """_P111_C_posAt_NEW = \"    if (PROF_SRC === 'q'){\\n      /* ★ 补丁149：arm>0 曲面是螺旋扭的，母线法向(QNR,QNY)无周向分量、与真法向夹角 mean14.7°/max73°，\\n         板厚沿它偏移⇒多阶台阶。改用 nAt() 的真实曲面法向（含周向、随θ变）；arm=0 仍用母线法向\\n         （实测夹角 0.01°），画面不变。nAt 是 22_/27_ 成熟算法，这里只在 q+螺旋档启用。 */\\n      if (typeof EQQ_ARM === 'number' && EQQ_ARM > 0){\\n        var nn = nAt(ii, jj, nnS);\\n        out[0] = x0 + d*(nn.nr*cth[jj] - nn.nt*sth[jj]);\\n        out[1] = y0 + d*nn.ny;\\n        out[2] = z0 + d*(nn.nr*sth[jj] + nn.nt*cth[jj]);\\n        return out;\\n      }\\n      var nr = QNR ? QNR[ii] : 0, ny = QNY ? QNY[ii] : 1;\\n      out[0] = x0 + d*nr*cth[jj]; out[1] = y0 + d*ny; out[2] = z0 + d*nr*sth[jj];\\n      return out;\\n    }\""""

rep(OLD, NEW, 'p149-posAt')

# 在生成器尾部追加一条说明 print（幂等锚点：补丁111 的 print 行）
rep("print('  + 补丁111：蛋形板厚改法向偏移；寻优不自交判据统一 hypot')",
    "print('  + 补丁111：蛋形板厚改法向偏移；寻优不自交判据统一 hypot')\nprint('  + 补丁149：arm>0 板厚改用真实曲面法向 nAt（含周向），根治调大板厚时的多阶台阶')",
    'p149-print')

io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('patch149 OK %d -> %d bytes (delta %+d)' % (before, len(s), len(s)-before))
