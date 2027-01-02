# -*- coding: utf-8 -*-
"""批量提取所有未建页 nb 的可读文本与摘要，供分类与逐页建模。"""
import os, re, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '_batch', 'nbtext')
os.makedirs(OUT, exist_ok=True)

# 已建页以磁盘上同名 .html（去掉 -author/-source 后缀）为准
HTML_STEMS = set(os.path.splitext(f)[0] for f in os.listdir(ROOT) if f.endswith('.html'))
ALIAS = {
    'searl 4滚筒模拟MultipleFerrisWheels': '滚筒轨迹融合工作台SeArlRollerStudio',
    '勾股树': '勾股树PythagorasTree',
    '圆内多分割反射线FrequencyChordProjection': '频率弦投影FrequencyChordProjection',
    '圆环表面绕行模拟': '圆环表面绕行模拟TorusPaths',
    '（超美）多边形可变反射迭代图形IterativelyReflectedNGons': '多边形可变反射迭代图形IterativelyReflectedNGons',
    '（重点）圆环灯罩参数可变': '圆环灯罩参数可变',
    'fm 音乐合成器BasicFMSynthesisOfSounds': 'fm音乐合成器BasicFMSynthesisOfSounds',
    'harmonogragh simple 相位12分': 'harmonogragh_simple_相位12分',
    'harmonogragh simple 相位16分': 'harmonogragh_simple_相位16分',
    '量子跳跃五行QuantumOctahedralFractalViaRandomSpinStateJumps': '量子跳跃五行QuantumOctahedralFractal',
    '圆柱内向外立体投影CylindricalAnamorphosisOfParametricSurfaces': '圆柱内向外立体投影CylindricalAnamorphosis',
    '圆环表面向量变化图CellularAutomatonLikeNeuralNetworkInAToroidalVectorField': '圆环表面向量变化图',
    '圆环表面轨迹运动分量SpiralsAndHelices': '圆环表面轨迹运动分量',
    '圆锥体表面线段BoundaryValueProblemsForConeGeodesics': '圆锥体表面线段',
    '氢原子轨道HydrogenOrbitals': '氢原子轨道',
    '照片印在3d几何体螺贝MappingPhotographicImagesTo3DSurfaces': '照片印在3d几何体螺贝',
    '环内球体接触面压强研究HertzianContactStress': '环内球体接触面压强研究',
    '苹果圆环PositionDependentOpacity': '苹果圆环',
}
def is_done(nb):
    stem = os.path.splitext(nb)[0]
    for suf in ('-author', '-source'):
        if stem.endswith(suf):
            stem = stem[:-len(suf)]
    return stem in HTML_STEMS or ALIAS.get(stem) in HTML_STEMS

def readable(raw):
    s = raw.replace('[IndentingNewLine]', '\n').replace('\\\n', '\n')
    s = re.sub(r'"\\<([^"]*?)\\\>"', r'"\1"', s)
    return s

def main():
    files = sorted(f for f in os.listdir(ROOT) if f.endswith('.nb'))
    todo = [f for f in files if not is_done(f)]
    rows = []
    for i, f in enumerate(todo, 1):
        p = os.path.join(ROOT, f)
        raw = open(p, 'r', encoding='utf-8', errors='replace').read()
        txt = readable(raw)
        stem = os.path.splitext(f)[0]
        safe = re.sub(r'[^\w\u4e00-\u9fff-]', '_', stem)[:70]
        tp = os.path.join(OUT, '%02d_%s.txt' % (i, safe))
        open(tp, 'w', encoding='utf-8').write(txt)
        cells = len(re.findall(r'Cell\s*\[', txt))
        man = len(re.findall(r'Manipulate\s*\[', txt))
        pl = len(re.findall(r'ParametricPlot3D|Plot3D|Graphics3D|ParametricPlot|ContourPlot|DensityPlot|PolarPlot|ListPlot|Graphics\s*\[', txt))
        rows.append(dict(idx=i, file=f, bytes=len(raw.encode('utf-8')),
                         cells=cells, manipulate=man, plots=pl, txt=os.path.basename(tp),
                         head=txt[:220].replace('\n', ' ')))
    json.dump(rows, open(os.path.join(ROOT, '_batch', 'scan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    for r in rows:
        print('%2d  %7d B  c=%3d M=%2d P=%2d  %s' % (r['idx'], r['bytes'], r['cells'], r['manipulate'], r['plots'], r['file']))

if __name__ == '__main__':
    main()
