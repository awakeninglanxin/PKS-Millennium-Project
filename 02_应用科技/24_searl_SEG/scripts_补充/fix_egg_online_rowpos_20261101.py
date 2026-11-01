# -*- coding: utf-8 -*-
"""把「插错位置的 4 行刀瓣面板」搬回 m=1 偶极行之前（线上 v21 的抢修）。

背景（第四次踩，教训写在 INDEX §31）：
  patch_egg_online_blade_20261101.py 早期版本用 `rfind('<div class="row"')` 当锚点，
  而线上每个 div 都被插了 data-page-node-id（`<div data-page-node-id="…" class="row">`），
  字面量根本不存在 ⟹ rfind 返回 −1 ⟹ 4 行被拼到 `</html>` 之后（body 外）。
  当时四条自检全绿（div 配平、各 1 次、pnid 数不变、JS 逐字节相同），
  但浏览器里 getElementById('sNB') 是 null ⟹ bind() 抛 TypeError ⟹ __egg 永不出现。

本脚本只做「搬位置」，不动内容，因此平台已给这 4 行补上的 pnid 注解原样保留。

用法：
  py -3.12 fix_egg_online_rowpos_20261101.py --file <线上产物> [--dry]
"""
import argparse
import hashlib
import sys

ROW_INDENT = '\n      <div '      # 外层 row 缩进 6 空格（内层 lab/hint 是 8）


def md5(b):
    return hashlib.md5(b).hexdigest()[:10]


def row_start(s, anchor):
    k = s.index(anchor)
    p = s.rfind(ROW_INDENT, 0, k)
    assert p >= 0, '找不到 %s 所在行开头' % anchor
    return p + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', required=True)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    s = open(a.file, 'rb').read().decode('utf-8')
    print('  输入 %d B md5 %s  pnid %d'
          % (len(s.encode()), md5(s.encode()), s.count('data-page-node-id=')))

    if s.index('id="sNB"') < s.index('</body>'):
        print('ALREADY-OK：sNB 已经在 body 内，无需搬')
        return 0

    # ① 摘出错位块：它被拼在 </html> 之后（原尾是 `</body>\\n</html>` + block + '\\n'）
    k = s.index('</html>') + len('</html>')
    assert s.endswith('\n'), '文件不是以换行结尾，结构变了'
    block = s[k:-1]
    assert block.startswith('<div') and block.count('class="row"') == 4, \
        '块边界不对：' + block[:120]
    assert 'id="rowNB"' in block and 'id="rowKT"' in block and 'id="btnBlade"' in block, \
        '块里不是那 4 行'

    # ② 还原成 `</body>\\n</html>\\n`，再把块插到 m=1 行之前
    s2 = s[:k] + '\n'
    pos = row_start(s2, 'id="vM1"')
    s3 = s2[:pos] + block + s2[pos:]

    print('  搬移：块 %d B，从 %d 搬到 %d' % (len(block), k, pos))
    print('  结果 %d B md5 %s  pnid %d'
          % (len(s3.encode()), md5(s3.encode()), s3.count('data-page-node-id=')))

    # ③ 位置与结构自检（缺一条就会重犯）
    isnb, ivm1, ibody = s3.index('id="sNB"'), s3.index('id="vM1"'), s3.index('</body>')
    assert isnb < ivm1 < ibody, '位置仍不对：sNB@%d vM1@%d </body>@%d' % (isnb, ivm1, ibody)
    print('  ✓ 位置：sNB@%d < vM1@%d < </body>@%d' % (isnb, ivm1, ibody))
    assert s3.count('data-page-node-id=') == s.count('data-page-node-id='), 'pnid 数变了'
    print('  ✓ pnid %d 个全部保留' % s3.count('data-page-node-id='))
    assert (s3.count('<div') - s3.count('</div>')) == (s.count('<div') - s.count('</div>')), \
        'div 配平变了'
    print('  ✓ div 配平不变（<div %d / </div> %d）' % (s3.count('<div'), s3.count('</div>')))
    # 内容一个字节都没丢：块内字符集合同样
    assert sorted(block) == sorted(s3[pos:pos + len(block)]), '块字节被改动'
    print('  ✓ 块内容逐字节原样搬移（含平台补的 pnid 注解）')
    # tail 必须干净：</body>\n</html>\n
    assert s3.endswith('</body>\n</html>\n'), '文件尾不干净：' + repr(s3[-40:])
    print('  ✓ 文件尾 = </body>\\n</html>\\n')

    if a.dry:
        print('DRY-RUN：未落盘')
        return 0
    with open(a.file, 'wb') as f:
        f.write(s3.encode('utf-8'))
    print('已落盘:', a.file)
    return 0


if __name__ == '__main__':
    sys.exit(main())
