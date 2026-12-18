# -*- coding: utf-8 -*-
"""AdSDK 内带旧名的图片内容替换（文件名不变，避免破坏引用）：
- logo.png -> 星晶徽标（深空版）
- 温茶闲看流云cbl.png -> 侧边栏引导图，示例小程序名改「星晶派对」，顶部「常用小程序」保留
- ui_coin.png -> 「星」字星币
ima1/ima2 不触碰。
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AD = os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources')
MAIN_SPR = os.path.join(ROOT, 'Assets', 'Sprites')
FONT = os.path.join(ROOT, 'Assets', 'AdSDK', 'Font', 'DroidSansFallback.ttf')
FONT_BOLD = os.path.join(ROOT, 'Assets', 'Fonts', 'Roboto', 'Roboto-Bold.ttf')


def fit_font(text, max_w, start, min_size=10):
    s = start
    while s > min_size:
        f = ImageFont.truetype(FONT, s)
        if f.getbbox(text)[2] <= max_w:
            return f
        s -= 2
    return ImageFont.truetype(FONT, min_size)


def nebula(w, h, seed):
    rng = np.random.default_rng(seed)
    yy = np.arange(h, dtype=np.float32).reshape(h, 1, 1) / max(h - 1, 1)
    base = np.array([28, 18, 64], np.float32) * (1 - yy) + np.array([8, 12, 34], np.float32) * yy
    base = np.repeat(base, w, axis=1)
    cloud = Image.new('RGB', (w, h), (0, 0, 0))
    d = ImageDraw.Draw(cloud)
    pal = [(96, 58, 176), (40, 96, 178), (146, 58, 158)]
    for _ in range(18):
        cx, cy = int(rng.integers(0, w)), int(rng.integers(0, h))
        rx = int(rng.integers(w // 10, w // 3))
        ry = int(rx * rng.uniform(0.5, 1.5))
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=pal[int(rng.integers(0, len(pal)))])
    cloud = cloud.filter(ImageFilter.GaussianBlur(radius=max(10, min(w, h) // 8)))
    base = np.clip(base + np.asarray(cloud).astype(np.float32) * 0.55, 0, 255)
    return Image.fromarray(base.astype(np.uint8), 'RGB').convert('RGBA')


# 1) AdSDK logo.png —— 星晶徽标（保留文件名/尺寸/透明背景风格）
p = os.path.join(AD, 'logo.png')
im = Image.open(p).convert('RGBA')
w, h = im.size
lg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
halo = Image.new('RGBA', (w, h), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse([w * .04, h * .18, w * .96, h * .9], fill=(96, 132, 255, 76))
lg = Image.alpha_composite(lg, halo.filter(ImageFilter.GaussianBlur(radius=w // 14)))
d = ImageDraw.Draw(lg)
f = fit_font('星晶派对', int(w * .9), int(h * .2))
for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3)]:
    d.text((w // 2 + dx, h * .40 + dy), '星晶派对', font=f, fill=(92, 124, 255, 220), anchor='mm')
d.text((w // 2, h * .40), '星晶派对', font=f, fill=(255, 246, 214, 255), anchor='mm')
fe = ImageFont.truetype(FONT_BOLD, max(12, int(h * .075)))
d.text((w // 2, h * .62), 'STAR CRYSTAL PARTY', font=fe, fill=(188, 224, 255, 255), anchor='mm')
lg.save(p)

# 2) 温茶闲看流云cbl.png —— 侧边栏引导图（保留「侧边栏」结构，替换示例小程序名）
p = os.path.join(AD, '温茶闲看流云cbl.png')
im = Image.open(p).convert('RGBA')
w, h = im.size
# 原图是手机侧边栏截图，尺寸较小。整体重绘为深空卡片 + 常用小程序条目
cb = Image.new('RGBA', (w, h), (16, 22, 52, 246))
d = ImageDraw.Draw(cb)
d.rounded_rectangle([0, 0, w - 1, h - 1], radius=10, outline=(168, 214, 255, 240), width=3)
fh = ImageFont.truetype(FONT, max(11, h // 7))
d.text((10, 6), '常用小程序', font=fh, fill=(234, 242, 255, 255))
d.text((w - 10, 6), '全部 >', font=fh, fill=(150, 190, 240, 255), anchor='ra')
# 三个小程序图标卡
card_y = int(h * .30)
card_h = int(h * .58)
card_w = int(w * .27)
names = ['小程序A', '星晶派对', '小程序C']
cols = [(120, 92, 220), (92, 158, 240), (86, 184, 168)]
for i in range(3):
    x0 = 8 + i * (card_w + 6)
    d.rounded_rectangle([x0, card_y, x0 + card_w, card_y + card_h], radius=8,
                        fill=cols[i] + (255,), outline=(255, 255, 255, 200), width=2)
    fn = fit_font(names[i], card_w - 6, max(9, h // 9))
    d.text((x0 + card_w // 2, card_y + card_h // 2), names[i], font=fn,
           fill=(255, 255, 255, 255), anchor='mm')
# 手指点击指示（保留引导语义）
d.ellipse([w * .58, h * .52, w * .76, h * .92], outline=(255, 224, 150, 220), width=3)
cb.save(p)

# 3) ui_coin.png 「茶」->「星」星币（保留 alpha 形状）
p = os.path.join(AD, 'ui_coin.png')
im = Image.open(p).convert('RGBA')
arr = np.asarray(im).astype(np.float32)
rgb, a = arr[:, :, :3], arr[:, :, 3]
lum = rgb.mean(axis=2) / 255.0
d, l = np.array((92, 64, 28), np.float32), np.array((255, 226, 152), np.float32)
out = d[None, None, :] * (1 - lum[:, :, None]) + l[None, None, :] * lum[:, :, None]
w8 = np.clip((rgb.min(axis=2) - 205) / 50.0, 0, 1)[:, :, None]
out = out * (1 - w8) + np.array([246, 250, 255], np.float32) * w8
coin = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
coin.putalpha(Image.fromarray(a.astype(np.uint8), 'L'))
# 覆盖中心文字区域为「星」（近似圆形币面中心）
d2 = ImageDraw.Draw(coin)
w, h = coin.size
f = fit_font('星', int(w * .5), int(h * .55))
d2.text((w // 2, h // 2 - 4), '星', font=f, fill=(60, 44, 96, 235), anchor='mm')
coin.save(p)

print('AdSDK text-bearing images updated; ima1/ima2 untouched')
