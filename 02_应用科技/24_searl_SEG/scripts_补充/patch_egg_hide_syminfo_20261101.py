# -*- coding: utf-8 -*-
"""patch_egg_hide_syminfo_20261101.py —— 隐藏「⇅ 上下等密」标定完成后的说明文字

老师 2026-11-01 要求：这段（已按当前参数标定 0.20→8.00 … + 三条提示）不再显示。
做法：#symInfo 的 innerHTML 置空 —— CSS 里已有 `#symInfo:empty{display:none}`，
空 div 会整块收起，不留空档。标定表本身仍在 R.symTab 里，console 可查。

用法（先 --dry）：
  py -3.12 scripts_补充/patch_egg_hide_syminfo_20261101.py --file <html> --dry
  py -3.12 scripts_补充/patch_egg_hide_syminfo_20261101.py --file <html>

幂等：若文件里已无「已按当前参数标定」，报 ALREADY-DONE 并 exit 0，不写盘。
写盘：一律 r+b + seek(0) + write + truncate，绝不文本模式 open('w')。
"""
import argparse
import hashlib
import sys

OLD = (
    "  var s=R.symTab.map(function(a){return a[0].toFixed(2)+'→'+a[1].toFixed(2);}).join('　');\n"
    "  symBtn('⇅ 等密 ON',true);\n"
    "  var el=document.getElementById('symInfo');\n"
    "  if(el) el.innerHTML='已按当前参数标定：'+s\n"
    "    +'<br>Ω₀ 的滑杆值会随呼吸自动变（此模式下被接管）。'\n"
    "    +'<br>改了 rc / J / EPS（或粒子数）之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。'\n"
    "    +'<br>改 <b>R</b> 不用重标定：表存的是参考尺度（R=4）的 Ω₀，会按 s<sup>1.5</sup> 自动跟着缩放。'\n"
    "    +(R.np>128?'<br>N='+R.np+'：标定只抽<b>前 128 颗</b>（全量太慢），画面用全部 '+R.np+' 颗。':'');\n"
)

NEW = (
    "  symBtn('⇅ 等密 ON',true);\n"
    "  /* 标定说明文字不再显示（按老师要求）。#symInfo 留空后由 CSS 的 #symInfo:empty{display:none}\n"
    "     整块收起，不留空档；标定表本身仍在 R.symTab 里，console 可查。 */\n"
    "  var el=document.getElementById('symInfo');\n"
    "  if(el) el.innerHTML='';\n"
)

MARK = "已按当前参数标定".encode("utf-8")


def read_bytes(p):
    with open(p, "rb") as f:
        return f.read()


def write_bytes(p, b):
    with open(p, "r+b") as f:
        f.seek(0)
        f.write(b)
        f.truncate()


def stats(tag, b):
    lf = b.count(b"\n")
    crlf = b.count(b"\r\n")
    print("%-8s %10d B  LF=%d  CRLF=%d  md5=%s"
          % (tag, len(b), lf, crlf, hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    p = a.file
    b = read_bytes(p)
    stats("改动前", b)

    # 幂等闸门：已改过就不再动手
    if b.count(MARK) == 0:
        print("ALREADY-DONE：文件里已无「已按当前参数标定」，无需再打补丁")
        return 0

    old = OLD.encode("utf-8")
    new = NEW.encode("utf-8")
    n = b.count(old)
    print("锚点命中 %d 处（必须 = 1）" % n)
    if n != 1:
        print("FAIL：锚点不唯一或不存在，拒绝写盘。请先 Read 目标段落核对缩进/引号。")
        return 2

    nb = b.replace(old, new, 1)
    assert nb.count(MARK) == 0, "补丁后仍有残留标记"
    stats("改动后", nb)

    if a.dry:
        print("[dry] 未写入")
        return 0
    write_bytes(p, nb)
    stats("已落盘", read_bytes(p))
    return 0


if __name__ == "__main__":
    sys.exit(main())
