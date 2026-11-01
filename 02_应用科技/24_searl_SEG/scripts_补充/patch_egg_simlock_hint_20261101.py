# -*- coding: utf-8 -*-
"""patch_egg_simlock_hint_20261101.py —— 关掉相似律时 #hSim 的结论不能再说「形态应与 R=4 相同」

问题：`fillGeoTable()` 末尾按 `sc=simS()` 写结论。关掉相似律后 `simS()` 恒返回 1，
于是无论 R 是多少都印「（= 基准档，行为与旧版逐位一致）」—— 但这时页面走的是
**绝对物理语义**：J/Ω₀/RC/RJ 用基准绝对值、不随 R 缩放，形态其实是**随 R 变的**。
s=1 只表示「没缩放」，不表示「等于基准档」。这是口径错，必须分开说。

改法：先判 R.simLock。
  关 + R≠4 → 「相似律已关：… 形态随 R 变」（暖色告警）
  关 + R=4 → 仍印「（= 基准档…）」—— 此时两种模式在数值上确实等价
  开        → 原来的 sc===1 / ✓ 两支不变

幂等：文件里已有「相似律已关」就 ALREADY-DONE。
用法（先 --dry）：
  py -3.12 scripts_补充/patch_egg_simlock_hint_20261101.py --file <html> --dry
"""
import argparse
import hashlib
import sys

OLD = """      (sc===1?'　<b class="eq">（= 基准档，行为与旧版逐位一致）</b>'
             :'　<b class="eq">✓ 形态应与 R='+RREF+' 相同</b>');
"""

NEW = """      /* 🔴 s=1 有两种含义，不能混说：相似律**开着**且 R=4 ⇒ 真等于基准档；
         相似律**关着** ⇒ 只是「没缩放」，R≠4 时形态其实随 R 变（绝对物理语义）。 */
      (!R.simLock
        ? (Math.abs(P.R-RREF)<1e-9
           ? '　<b class="eq">（= 基准档，行为与旧版逐位一致）</b>'
           : '　<b style="color:#e08a00">⚠ 绝对物理语义：J/Ω₀/RC/RJ 用基准绝对值、不随 R 缩放'
             + ' ⇒ 形态随 R 变（涡旋芯不变而容器放大，R≫4 会塌轴）</b>')
        : (sc===1?'　<b class="eq">（= 基准档，行为与旧版逐位一致）</b>'
                 :'　<b class="eq">✓ 形态应与 R='+RREF+' 相同</b>'));
"""

# 🔴 MARK 必须够长且唯一：按钮 title 里也有「绝对物理语义」四个字，用短的会被它撞掉
#    （第一次就撞了：hint 补丁误判 ALREADY-DONE 直接跳过）。
MARK = "⚠ 绝对物理语义：J/Ω₀/RC/RJ 用基准绝对值".encode("utf-8")


def stats(tag, b):
    print("%-8s %10d B  LF=%d  md5=%s"
          % (tag, len(b), b.count(b"\n"), hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    with open(a.file, "rb") as f:
        b = f.read()
    stats("改动前", b)

    if b.count(MARK) > 0:
        print("ALREADY-DONE：已有「⚠ 绝对物理语义…」告警分支，无需再打补丁")
        return 0

    o, n = OLD.encode("utf-8"), NEW.encode("utf-8")
    c = b.count(o)
    print("锚点命中 %d 处（必须 = 1）" % c)
    if c != 1:
        print("FAIL：锚点不唯一或不存在，拒绝写盘。先 Read fillGeoTable 末尾核对缩进。")
        return 2

    nb = b.replace(o, n, 1)
    stats("改动后", nb)
    if a.dry:
        print("[dry] 未写入")
        return 0
    with open(a.file, "r+b") as f:
        f.seek(0); f.write(nb); f.truncate()
    with open(a.file, "rb") as f:
        back = f.read()
    stats("已落盘", back)
    assert back == nb
    return 0


if __name__ == "__main__":
    sys.exit(main())
