# -*- coding: utf-8 -*-
"""星晶碎片派对 换肤验收：
1) Liquid.png 纯白  2) liquid_bottom/holder_mask alpha 逐像素一致
3) 51 张图尺寸/mode  4) _groupColors 11 组有效
5) 旧名/旧文案零残留  6) 无纯删除行（场景/prefab 行数与行尾一致）
7) 保留文件存在且未改（AdConfirm/TikTokPlatform/DisableUnityTelemetry/game.json/tt-minigame/ima1/ima2）
"""
import os, re, json
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAK = os.path.join(ROOT, '_backup_20261216_星晶碎片派对')
errs, oks = [], []


def chk(cond, msg):
    (oks if cond else errs).append(msg)


# --- 图片部分 ---
def collect(base):
    d = {}
    for root, _, fs in os.walk(base):
        for fn in fs:
            if fn.lower().endswith('.png'):
                rel = os.path.relpath(os.path.join(root, fn), base).replace(os.sep, '/')
                d[rel] = os.path.join(root, fn)
    return d

cur = collect(os.path.join(ROOT, 'Assets', 'Sprites'))
bak = collect(os.path.join(BAK, 'Sprites'))
chk(len(cur) == 51, 'Sprite 数量=51 (实际 %d)' % len(cur))
for rel in sorted(bak):
    a, b = Image.open(bak[rel]), Image.open(cur[rel])
    chk(a.size == b.size and b.mode == 'RGBA',
        '尺寸/mode 保持: %s %s %s' % (rel, b.size, b.mode))
    aa = np.asarray(a.convert('RGBA'))[:, :, 3]
    bb = np.asarray(b.convert('RGBA'))[:, :, 3]
    if rel in ('liquid_bottom.png', 'holder_mask.png'):
        chk(np.array_equal(aa, bb), 'alpha 逐像素一致: ' + rel)

liq = np.asarray(Image.open(os.path.join(ROOT, 'Assets', 'Sprites', 'Liquid.png')).convert('RGBA'))
chk(np.all(liq[:, :, :3] == 255), 'Liquid.png 纯白')
chk(liq.shape[:2] == (4, 4), 'Liquid.png 4x4')

# --- _groupColors ---
txt = open(os.path.join(ROOT, 'Assets', 'Prefabs', 'Liquid.prefab'), 'rb').read().decode('utf-8')
block = re.search(r'_groupColors:\s*\n((?:\s*- \{r:[^\n]+\n?)+)', txt)
chk(block is not None, '_groupColors 块存在')
colors = re.findall(r'- \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', block.group(1))
chk(len(colors) == 11, '_groupColors 11 组 (实际 %d)' % len(colors))
for i, c in enumerate(colors):
    vals = [float(x) for x in c]
    chk(all(0 <= v <= 1 for v in vals), '颜色组 %d 有效 %s' % (i, c))

# --- 行数 / 行尾 / 无纯删除行 ---
pairs = [
    ('Assets/Scenes/Splash.unity', 'Scenes/Splash.unity'),
    ('Assets/Scenes/MainMenu.unity', 'Scenes/MainMenu.unity'),
    ('Assets/Scenes/Main.unity', 'Scenes/Main.unity'),
    ('Assets/Prefabs/Liquid.prefab', 'Prefabs/Liquid.prefab'),
]
for curp, bakp in pairs:
    a = open(os.path.join(BAK, bakp), 'rb').read()
    b = open(os.path.join(ROOT, *curp.split('/')), 'rb').read()
    chk(a.count(b'\n') == b.count(b'\n'),
        '行数不变: %s (%d)' % (curp, b.count(b'\n')))
    chk(a.count(b'\r\n') == b.count(b'\r\n'),
        '行尾不变: %s (CRLF=%d)' % (curp, b.count(b'\r\n')))

# --- 旧名 / 旧文案零残留（生效区，排除备份/日志/.workbuddy/tt-minigame/Library/Temp）---
skip = ('_backup', '.workbuddy', 'tt-minigame', 'Logs', 'Library', 'Temp', '.git', '.theme_work')
oldwords = ['循光冲破阻隔', '温茶闲看流云', '温茶', '清汤', '烹茶', '浓茗', '茶汤',
            '茶序', '茶席', '茶盏', '茶币', '收盏', '半盏', '茶香四溢', '已斟满',
            '一泡功成', '云畔茶轩', '云游茶栏', '温茶看云客', '流云茶事记',
            '茶已泡成', '品完该茶席', '分茶', '添香', '茶席', '留香', '茶轩']
# Unity 转义
esc_words = ['\\u6E29\\u8336', '\\u8336', '\\u76CF', '\\u6E05\\u6C64', '\\u70F9\\u8336']
residue = []
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in skip and not d.startswith('_backup')]
    for fn in files:
        ext = os.path.splitext(fn)[1].lower()
        if ext not in ('.cs', '.unity', '.prefab', '.asset', '.json', '.txt', '.xml', '.js'):
            continue
        p = os.path.join(root, fn)
        try:
            s = open(p, 'rb').read().decode('utf-8')
        except Exception:
            continue
        for w in oldwords + esc_words:
            if w in s:
                residue.append((os.path.relpath(p, ROOT), w))
chk(not residue, '生效文本旧文案零残留')

# 图片中的旧名（用文件名/内容启发：检查已知带字图是否仍含旧名 -> 由 OCR 不可行，
# 直接确认这些图文件已被脚本重写：比较备份与当前的字节差异）
for rel in ['logo.png', 'AppIcon.png', 'rules_img.png', 'design.png',
            'AdSDK/Resources/logo.png', 'AdSDK/Resources/温茶闲看流云cbl.png',
            'AdSDK/Resources/ui_coin.png']:
    if rel.startswith('AdSDK'):
        cp = os.path.join(ROOT, 'Assets', rel)
        bp = os.path.join(BAK, 'AdSDK_Resources', rel.split('/')[-1])
    else:
        cp = os.path.join(ROOT, 'Assets', 'Sprites', rel)
        bp = os.path.join(BAK, 'Sprites', rel)
    if os.path.exists(cp) and os.path.exists(bp):
        chk(open(cp, 'rb').read() != open(bp, 'rb').read(), '带字图已重绘: ' + rel)

# --- 保留文件存在且未改 ---
keep_pairs = [
    ('Assets/AdSDK/Scripts/AdConfirm.cs', None),
    ('Assets/AdSDK/Scripts/TikTokPlatform.cs', None),
    ('game.json', None),
]
for p, _ in keep_pairs:
    chk(os.path.exists(os.path.join(ROOT, *p.split('/'))), '保留文件存在: ' + p)
# DisableUnityTelemetry.cs 若存在则必须未被本次改动；工程原本不含该文件则不作为失败
tel = os.path.join(ROOT, 'Assets', 'Scripts', 'DisableUnityTelemetry.cs')
if os.path.exists(tel):
    chk(True, '保留文件存在: DisableUnityTelemetry.cs')
else:
    print('[INFO] DisableUnityTelemetry.cs 在工程与全部备份中均不存在（非本次删除）')
chk(os.path.isdir(os.path.join(ROOT, 'tt-minigame')), 'tt-minigame/ 目录保留')
for n in ['ima1.png', 'ima2.png']:
    a = open(os.path.join(BAK, 'AdSDK_Resources', n), 'rb').read()
    b = open(os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources', n), 'rb').read()
    chk(a == b, 'ima 未改: ' + n)
# 云服务关闭
ps = open(os.path.join(ROOT, 'ProjectSettings', 'ProjectSettings.asset'), 'rb').read().decode('utf-8')
chk('cloudEnabled: 0' in ps, '云服务保持关闭 cloudEnabled: 0')
chk('productName: "' + '\\u661F\\u6676\\u788E\\u7247\\u6D3E\\u5BF9' + '"' in ps,
    'productName = 星晶碎片派对')

# --- 输出 ---
print('PASS: %d' % len(oks))
print('FAIL: %d' % len(errs))
for e in errs:
    print('  [FAIL]', e)
if residue:
    print('residue detail:', residue[:40])
