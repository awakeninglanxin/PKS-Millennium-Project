# -*- coding: utf-8 -*-
"""
tp_build.py —— 把 template.html + three.min.js 合成**单文件**网页

  输入： template.html            （开发版，用 <script src="three.min.js"> 引外部库）
         three.min.js             （Three.js r160 UMD 构建，MIT）
  输出： ../圆环表面绕行模拟TorusPaths.html   （内联 Three.js，双击即用、完全离线）

用法： python tp_build.py
"""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'template.html')
LIB = os.path.join(HERE, 'three.min.js')
OUT = os.path.abspath(os.path.join(HERE, '..', '圆环表面绕行模拟TorusPaths.html'))

SRC_TAG = '<script src="three.min.js"></script>'


def main():
    tpl = io.open(TPL, encoding='utf-8').read()
    lib = io.open(LIB, encoding='utf-8').read()

    if SRC_TAG not in tpl:
        raise SystemExit('✗ template.html 里找不到 %s' % SRC_TAG)
    if '</script' in lib:
        raise SystemExit('✗ three.min.js 含 </script，不能安全内联')

    # 消掉库开头那条 r150+ 弃用告警。
    # ⚠️ 坑：文件开头是 `console.warn(...), function(t,e){...}(...)` 的**逗号表达式**，
    #    直接删掉整段会让 `function(...)` 变成行首的**函数声明** ⇒ 语法错误、THREE 整个消失。
    #    所以只把 console.warn 换成 void(...)，表达式结构原样保留。
    lib = lib.replace("console.warn('Scripts \"build/three.js\"", "void('Scripts \"build/three.js\"", 1)

    banner = ('<script>\n'
              '/* ===== Three.js r160（UMD 构建）内联于此，保证单文件、离线可用 =====\n'
              ' * Three.js (c) 2010-2023 Three.js Authors — MIT License\n'
              ' * https://github.com/mrdoob/three.js\n'
              ' */\n')
    out = tpl.replace(SRC_TAG, banner + lib + '\n</script>')

    # 闸门：确认真的内联成功、且没有残留外链
    if 'src="three.min.js"' in out:
        raise SystemExit('✗ 仍有外部 three.min.js 引用')
    if 'THREE.REVISION' in lib and 'REVISION' not in out:
        raise SystemExit('✗ 内联内容异常')

    io.open(OUT, 'w', encoding='utf-8').write(out)

    kb = os.path.getsize(OUT) / 1024.0
    print('✔ 已生成 %s' % OUT)
    print('  体积 %.1f KB（其中 Three.js 内联 %.1f KB）' % (kb, len(lib) / 1024.0))
    # 抽样核对：应用段与库段都在
    for probe in ['id="app"', 'function buildScene', 'function TorusPathPoints', 'THREE.TubeGeometry']:
        print('   %-26s %s' % (probe, '✓' if probe in out else '✗ 缺失'))


if __name__ == '__main__':
    main()
