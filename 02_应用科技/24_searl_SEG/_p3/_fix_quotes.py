# -*- coding: utf-8 -*-
import io
P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\_p3\_mk_gallery.py'
t = io.open(P, encoding='utf-8').read()

REPL = [
 (u'（大意："你说我没受过正规教育，谢天谢地，否则我就跟你们一样疯了"）。',
  u'（大意：「你说我没受过正规教育，谢天谢地，否则我就跟你们一样疯了」）。'),
 (u'金色晶球被"陀螺架"托住', u'金色晶球被「陀螺架」托住'),
 (u'把金属"电化"进线圈', u'把金属「电化」进线圈'),
 (u'并说这工艺"相对原始、国际通用、大样品很耗电"', u'并说这工艺「相对原始、国际通用、大样品很耗电」'),
 (u'Searl 声称的"输出大于输入"得到任何支持', u'Searl 声称的「输出大于输入」得到任何支持'),
 (u'是这套叙事里最"物理"、也最需要检验的一句话', u'是这套叙事里最「物理」、也最需要检验的一句话'),
 (u'（每个"花瓣"打一个小环）', u'（每个「花瓣」打一个小环）'),
 (u'中央是一对对称涡旋构成的"蝶/眼"形，', u'中央是一对对称涡旋构成的「蝶/眼」形，'),
 (u'一个四涡旋的"X"形结构', u'一个四涡旋的「X」形结构'),
 (u'那一行是"乘出来的"，不是测出来的', u'那一行是「乘出来的」，不是测出来的'),
 (u'整体像一朵由圆弧构成的"花环"，是参数化生成。', u'整体像一朵由圆弧构成的「花环」，是参数化生成。'),
 (u'Searl 强调这"只是举例"。', u'Searl 强调这「只是举例」。'),
 (u'并作为评估"滚筒为什么转、为什么留在盘上、需要多大输入功率"的模型；',
  u'并作为评估「滚筒为什么转、为什么留在盘上、需要多大输入功率」的模型；'),
 (u'（自建 SEG 里滚筒互相顶住造成的"交通堵塞"）', u'（自建 SEG 里滚筒互相顶住造成的「交通堵塞」）'),
 (u'俄语圈"多相环形自持"方案', u'俄语圈「多相环形自持」方案'),
 (u'提供，"其中许多项目目前属于机密"。', u'提供，「其中许多项目目前属于机密」。'),
 (u'注明"单色且同相 = 相干"', u'注明「单色且同相 = 相干」'),
 (u'是因为"涡流"使部件彼此不接触', u'是因为「涡流」使部件彼此不接触'),
 (u'</code>（"THE LEARNING CURVE TO THE SEG — COIL RESEARCH AND "',
  u'</code>（「THE LEARNING CURVE TO THE SEG — COIL RESEARCH AND '),
 (u'"DEVELOPMENT = TIME AND COST" + i034 同款线圈结构）',
  u'DEVELOPMENT = TIME AND COST」 + i034 同款线圈结构）'),
]

n = 0
for a, b in REPL:
    if a in t:
        t = t.replace(a, b); n += 1
    else:
        print('MISS:', a[:60])
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
print('replaced', n, 'of', len(REPL))

# 复查：内容行里不应再有「紧邻中日韩字符的 ASCII 双引号」
import re
pat = re.compile(u'(?:\u4e00-\u9fff["])|(?:["]\u4e00-\u9fff)|(?:\uff0c["])|(?:["]\uff09)|(?:[\uff08]["])')
bad = 0
for i, l in enumerate(t.split('\n'), 1):
    if pat.search(l):
        print('  STILL', i, l.strip()[:100]); bad += 1
print('remaining suspects =', bad)
