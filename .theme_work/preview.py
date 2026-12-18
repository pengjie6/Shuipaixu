import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'Assets', 'Sprites')
OUT = os.path.join(ROOT, '.theme_work')

GROUPS = [
    ['Background.png', 'BackgroundBlur.png', 'bg_blur.png', 'design.png',
     'logo.png', 'AppIcon.png', 'rules_img.png', 'video_icon.png'],
    ['Balls/ball_%d.png' % i for i in range(1, 12)] +
    ['ball.png', 'Circle.png', 'ball_border.png'],
    ['holder.png', 'holder_mask.png', 'liquid_bottom.png', 'Liquid.png',
     'LiquidLine.png', 'Square.png', 'corner_box.png', 'rounded_rect.png',
     'holo_rounded_rect.png', 'sub_btn_bg.png', 'paper_partical.png'],
    ['back_btn.png', 'menu_btn.png', 'restart_btn.png', 'skip_btn.png',
     'undo_btn.png', 'lock_icon.png', 'favourite_icon.png', 'no_ads_icon.png',
     'sound_on_icon.png', 'sound_off_icon.png', 'rating_icon.png',
     'restore_icon.png', 'restore_icon 1.png', 'button_border.png',
     'button_border_sm.png', 'button_border_sm_2.png',
     'baseline_star_white_18dp.png', 'right_mark.png'],
]

CELL = 250
COLS = 4
BG = (22, 24, 36, 255)

for gi, group in enumerate(GROUPS, 1):
    rows = (len(group) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (COLS * CELL, rows * CELL), BG)
    draw = ImageDraw.Draw(sheet)
    for idx, rel in enumerate(group):
        path = os.path.join(SPR, rel.replace('/', os.sep))
        im = Image.open(path).convert('RGBA')
        im.thumbnail((CELL - 24, CELL - 40), Image.LANCZOS)
        bx = (idx % COLS) * CELL
        by = (idx // COLS) * CELL
        px = bx + (CELL - im.width) // 2
        py = by + 8 + (CELL - 34 - im.height) // 2
        sheet.alpha_composite(im, (px, py))
        draw.text((bx + 8, by + CELL - 26), '%d: %s' % (idx + 1, rel),
                  fill=(235, 238, 255, 255))
    out = os.path.join(OUT, 'preview_%d.png' % gi)
    sheet.convert('RGB').save(out)
    print('preview_%d.png:' % gi)
    for i, rel in enumerate(group, 1):
        print('  %d -> %s' % (i, rel))
