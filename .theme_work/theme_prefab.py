# -*- coding: utf-8 -*-
"""Liquid.prefab _groupColors 11 组 -> 星晶色系。字节级替换，保留 CRLF 与行数。"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, 'Assets', 'Prefabs', 'Liquid.prefab')

CRYSTAL = [
    (91, 200, 255), (176, 108, 255), (255, 209, 102), (255, 158, 205),
    (111, 231, 214), (141, 240, 122), (255, 155, 106), (230, 244, 255),
    (210, 77, 255), (255, 107, 138), (255, 184, 77),
]

b = open(P, 'rb').read()
sep = b'\r\n'
assert sep in b, 'expected CRLF'
lines = b.split(sep)
before = len(lines)
idx = [i for i, l in enumerate(lines) if l.strip() == b'_groupColors:']
assert len(idx) == 1, idx
idx = idx[0]

for k in range(11):
    ln = idx + 1 + k
    assert lines[ln].startswith(b'  - {r:'), (ln, lines[ln][:60])
    r, g, bl = CRYSTAL[k]
    lines[ln] = ('  - {r: %.8f, g: %.8f, b: %.8f, a: 1}' %
                 (r / 255.0, g / 255.0, bl / 255.0)).encode('ascii')

out = sep.join(lines)
after = len(out.split(sep))
assert after == before, (before, after)
open(P, 'wb').write(out)
print('lines before/after:', before, after)
print('new colors:')
for l in lines[idx + 1:idx + 12]:
    print(' ', l.decode('ascii'))
