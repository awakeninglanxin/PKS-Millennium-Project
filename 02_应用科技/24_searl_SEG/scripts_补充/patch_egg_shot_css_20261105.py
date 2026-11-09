# -*- coding: utf-8 -*-
"""v9.44 补丁 4：右键菜单的排版微调（实测截图后改）

人眼终检发现三件事：
  1) 第一行副标题折成两行，另两行一行 ⇒ 三行不等高，看着参差
  2) 356px 宽装中文偏挤，右侧按钮离文字太近
  3) 正文 12 / 副标题 10.5 px 在 1080p 屏上偏小

改：宽度 384；副标题统一占两行高（三行等高）；字号 12.5 / 11；按钮 12px。
"""
import io, os, shutil

DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html'))

REP = [
    ("#shotM{position:fixed;left:0;top:0;z-index:99999;display:none;width:356px;padding:6px;",
     "#shotM{position:fixed;left:0;top:0;z-index:99999;display:none;width:384px;padding:7px;"),
    ("#shotM .sh-row{display:flex;align-items:center;gap:9px;padding:8px;border-radius:8px;\n  transition:background .12s}",
     "#shotM .sh-row{display:flex;align-items:center;gap:9px;padding:8px;border-radius:8px;\n  min-height:56px;transition:background .12s}"),
    ("#shotM .sh-t b{display:block;font-weight:600;color:var(--ink);font-size:12px}",
     "#shotM .sh-t b{display:block;font-weight:600;color:var(--ink);font-size:12.5px}"),
    ("#shotM .sh-t span{display:block;color:var(--ink4);font-size:10.5px;margin-top:2px}",
     "#shotM .sh-t span{display:block;color:var(--ink4);font-size:11px;line-height:1.45;\n  margin-top:2px;min-height:2.9em}"),
    ("#shotM .sh-b{flex:none;padding:5px 10px;border-radius:6px;border:1px solid var(--line2);\n  background:var(--btna);color:var(--btnt);font-size:11.5px;font-family:inherit;",
     "#shotM .sh-b{flex:none;padding:6px 11px;border-radius:6px;border:1px solid var(--line2);\n  background:var(--btna);color:var(--btnt);font-size:12px;font-family:inherit;"),
    ("#shotM .sh-f{padding:7px 8px 3px;margin-top:3px;border-top:1px solid var(--line);\n  color:var(--ink5);font-size:10.5px;line-height:1.6}",
     "#shotM .sh-f{padding:8px 8px 3px;margin-top:4px;border-top:1px solid var(--line);\n  color:var(--ink5);font-size:11px;line-height:1.65}"),
]


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    out = s
    for old, new in REP:
        assert out.count(old) == 1, ('锚点不唯一', old[:60], out.count(old))
        out = out.replace(old, new, 1)
    assert out.count('width:384px') == 1
    assert out.count('min-height:56px') == 1
    assert out.count('min-height:2.9em') == 1
    back = out
    for old, new in REP:
        back = back.replace(new, old, 1)
    assert back == s, '回滚不一致'
    io.open('_tmp_menu.html', 'w', encoding='utf-8', newline='\n').write(out)
    assert io.open('_tmp_menu.html', 'r', encoding='utf-8').read() == out
    print('delta %+d chars' % (len(out) - len(s)))
    shutil.copyfile('_tmp_menu.html', SRC)
    print('written %d bytes' % os.path.getsize(SRC))


if __name__ == '__main__':
    main()
