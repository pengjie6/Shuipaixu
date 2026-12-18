# -*- coding: utf-8 -*-
"""对比备份与当前 51 张图：尺寸、mode、alpha 逐像素一致性。"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUR = os.path.join(ROOT, 'Assets', 'Sprites')
BAK = os.path.join(ROOT, '_backup_20261216_星晶碎片派对', 'Sprites')


def collect(base):
    d = {}
    for root, _, fs in os.walk(base):
        for fn in fs:
            if fn.lower().endswith('.png'):
                rel = os.path.relpath(os.path.join(root, fn), base).replace(os.sep, '/')
                d[rel] = os.path.join(root, fn)
    return d


cur, bak = collect(CUR), collect(BAK)
print('current=%d backup=%d' % (len(cur), len(bak)))
errs = []
for rel in sorted(bak):
    if rel not in cur:
        errs.append('MISSING ' + rel)
        continue
    a, b = Image.open(bak[rel]), Image.open(cur[rel])
    if a.size != b.size:
        errs.append('SIZE %s %s->%s' % (rel, a.size, b.size))
    if a.mode != 'RGBA' or b.mode != 'RGBA':
        errs.append('MODE %s %s->%s' % (rel, a.mode, b.mode))
    aa, bb = np.asarray(a.convert('RGBA'))[:, :, 3], np.asarray(b.convert('RGBA'))[:, :, 3]
    same_alpha = np.array_equal(aa, bb)
    if rel in ('liquid_bottom.png', 'holder_mask.png'):
        if not same_alpha:
            errs.append('ALPHA-DIFF(critical) ' + rel)
    if rel in ('Liquid.png', 'LiquidLine.png', 'Square.png'):
        rgb = np.asarray(b.convert('RGBA'))[:, :, :3]
        if not np.all(rgb == 255):
            errs.append('NOT-PURE-WHITE ' + rel)
    print('%-42s alpha=%s' % (rel, 'SAME' if same_alpha else 'changed'))

print('\n=== ERRORS ===')
for e in errs:
    print(e)
print('TOTAL ERRORS:', len(errs))
