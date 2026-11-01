# -*- coding: utf-8 -*-
"""patch_egg_simlock_scale_20261101.py —— 关掉相似律时首行别印「s = R/4 = 1.0000」

#hSim 第一行原写「缩放因子 s = R/4 = 1.0000」。关掉相似律后 simS() 恒返回 1，
于是 R=8 时会印出**明显自相矛盾**的「s = 8/4 = 1.0000」——8/4 怎么等于 1。
数字是对的（s 确实被强制成 1），但算式写法是错的，读者只会判定为 bug。

改法：按 R.simLock 分两句
  开 → 「缩放因子 s = R/4 = x.xxxx　⇒　实际生效：…」（原样）
  关 → 「相似律已关：不缩放（s ≡ 1，与 R 无关）　⇒　实际生效：…」

幂等：已有「不缩放（s ≡ 1」就 ALREADY-DONE。
用法（先 --dry）：
  py -3.12 scripts_补充/patch_egg_simlock_scale_20261101.py --file <html> --dry
"""
import argparse
import hashlib
import sys

OLD = """    var t='缩放因子 <b>s = R/'+RREF+' = '+sc.toFixed(4)+'</b>　⇒　实际生效：'+
      'J = '+P.J.toFixed(2)+'（基准 '+R.J.toFixed(2)+'）　Ω₀ = '+P.OM0.toFixed(3)+
"""

NEW = """    /* 🔴 关掉时不能印「s = R/4 = 1.0000」—— R=8 时那是 8/4=1，自相矛盾。
       数字没算错（s 被强制成 1），错的是算式写法。 */
    var t=(R.simLock
        ? '缩放因子 <b>s = R/'+RREF+' = '+sc.toFixed(4)+'</b>　⇒　实际生效：'
        : '<b>相似律已关</b>：不缩放（s ≡ 1，与 R 无关）　⇒　实际生效：')
      +'J = '+P.J.toFixed(2)+'（基准 '+R.J.toFixed(2)+'）　Ω₀ = '+P.OM0.toFixed(3)+
"""

MARK = "不缩放（s ≡ 1".encode("utf-8")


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
        print("ALREADY-DONE：首行已按开关分句，无需再打补丁")
        return 0

    o, n = OLD.encode("utf-8"), NEW.encode("utf-8")
    c = b.count(o)
    print("锚点命中 %d 处（必须 = 1）" % c)
    if c != 1:
        print("FAIL：锚点不唯一或不存在，拒绝写盘。")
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
