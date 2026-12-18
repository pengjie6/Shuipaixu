import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'Assets', 'Sprites')
AD = os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources')
OUT = os.path.join(ROOT, '.theme_work')

# enlarge text-bearing images
for name, maxw in [('logo.png', 900), ('AppIcon.png', 900),
                   ('design.png', 900), ('rules_img.png', 900)]:
    im = Image.open(os.path.join(SPR, name)).convert('RGBA')
    im.thumbnail((maxw, 1400), Image.LANCZOS)
    bg = Image.new('RGBA', im.size, (18, 20, 30, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(os.path.join(OUT, 'text_' + name))

# AdSDK contact sheet
names = ['侧边栏底板.png', '按钮.png', '侧边栏 (2).png', 'logo.png',
         '领取按钮.png', 'ui_button_blue.png', 'ui_button_brown.png',
         'ui_coin.png', 'ui_upgrades_frame.png', 'Tip_NoAd.png',
         'close (2).png', '+.png', '×.png', 'vd (2).png',
         'jili_bubble.png', '温茶闲看流云cbl.png', 'ima1.png', 'ima2.png']
CELL, COLS = 260, 4
rows = (len(names) + COLS - 1) // COLS
sheet = Image.new('RGBA', (COLS * CELL, rows * CELL), (22, 24, 36, 255))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    p = os.path.join(AD, n)
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert('RGBA')
    im.thumbnail((CELL - 24, CELL - 40), Image.LANCZOS)
    bx, by = (i % COLS) * CELL, (i // COLS) * CELL
    sheet.alpha_composite(im, (bx + (CELL - im.width) // 2,
                               by + 8 + (CELL - 34 - im.height) // 2))
    d.text((bx + 8, by + CELL - 26), '%d: %s' % (i + 1, n),
           fill=(235, 238, 255, 255))
sheet.convert('RGB').save(os.path.join(OUT, 'preview_ad.png'))
for i, n in enumerate(names, 1):
    print('%d -> %s' % (i, n))
