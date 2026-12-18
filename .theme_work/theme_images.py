# -*- coding: utf-8 -*-
"""星晶碎片派对 —— 51 张 Sprite 换肤。
严格保留：每张图的尺寸、RGBA mode；alpha 通道逐像素不变（除完全重绘的卡片/背景/徽标）。
纯白 tint 图（Liquid/LiquidLine/Square）保持纯白；liquid_bottom/holder_mask alpha 完全不动。
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'Assets', 'Sprites')
FONT = os.path.join(ROOT, 'Assets', 'AdSDK', 'Font', 'DroidSansFallback.ttf')
FONT_BOLD = os.path.join(ROOT, 'Assets', 'Fonts', 'Roboto', 'Roboto-Bold.ttf')

# 11 组星晶色（顺序严格对应 _groupColors / 关卡索引 0..10）
CRYSTAL = [
    ( 91, 200, 255),  # 0 星光蓝
    (176, 108, 255),  # 1 紫晶
    (255, 209, 102),  # 2 星尘金
    (255, 158, 205),  # 3 樱粉
    (111, 231, 214),  # 4 薄荷青
    (141, 240, 122),  # 5 极光绿
    (255, 155, 106),  # 6 珊瑚橙
    (230, 244, 255),  # 7 冰银白
    (210,  77, 255),  # 8 霓虹紫
    (255, 107, 138),  # 9 星云红
    (255, 184,  77),  # 10 琥珀
]

DEEP = (12, 16, 38)
DEEP2 = (24, 22, 62)
SILVER = (168, 214, 255)
GOLD = (255, 218, 138)


def load(rel):
    return Image.open(os.path.join(SPR, rel.replace('/', os.sep))).convert('RGBA')


def save(rel, im, orig):
    im = im.convert('RGBA')
    assert im.size == orig.size, (rel, im.size, orig.size)
    im.save(os.path.join(SPR, rel.replace('/', os.sep)))


def keep_alpha(rgb_img, alpha_img):
    out = rgb_img.convert('RGBA')
    out.putalpha(alpha_img.getchannel('A') if isinstance(alpha_img, Image.Image)
                 else Image.fromarray(np.asarray(alpha_img), 'L'))
    return out


def remap_icon(im, dark, light, white_keep=True):
    """把非透明像素按亮度映射到 dark->light 双色渐变，alpha 原样保留。"""
    arr = np.asarray(im).astype(np.float32)
    rgb, a = arr[:, :, :3], arr[:, :, 3]
    lum = rgb.mean(axis=2) / 255.0
    d, l = np.array(dark, np.float32), np.array(light, np.float32)
    out = d[None, None, :] * (1 - lum[:, :, None]) + l[None, None, :] * lum[:, :, None]
    if white_keep:
        w = np.clip((rgb.min(axis=2) - 205) / 50.0, 0, 1)[:, :, None]
        out = out * (1 - w) + np.array([248, 251, 255], np.float32) * w
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')
    return keep_alpha(res, im)


def remap_ball(im, target):
    """球体：保留原图明暗体积，替换为星晶色并加高光。alpha 原样。"""
    arr = np.asarray(im).astype(np.float32)
    rgb, a = arr[:, :, :3], arr[:, :, 3]
    lum = rgb.max(axis=2)
    ln = np.clip(lum / 255.0, 0, 1)
    f = 0.26 + 0.74 * ln
    t = np.array(target, np.float32)
    out = t[None, None, :] * f[:, :, None]
    hi = np.clip((rgb.min(axis=2) - 165) / 90.0, 0, 1)[:, :, None]
    out = out + hi * 72.0
    # 暗部注入冷蓝，避免发灰
    dk = np.clip((48 - lum) / 48.0, 0, 1)[:, :, None]
    out = out + dk * np.array([6, 14, 34], np.float32)
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')
    return keep_alpha(res, im)


def make_nebula(w, h, seed=1):
    """深空星云派对背景：渐变 + 彩色云气 + 星点 + bokeh 光斑。"""
    rng = np.random.default_rng(seed)
    yy = np.arange(h, dtype=np.float32).reshape(h, 1, 1) / max(h - 1, 1)
    top = np.array([30, 18, 68], np.float32)
    bot = np.array([7, 12, 34], np.float32)
    base = top * (1 - yy) + bot * yy
    base = np.repeat(base, w, axis=1)

    cloud = Image.new('RGB', (w, h), (0, 0, 0))
    d = ImageDraw.Draw(cloud)
    pal = [(92, 58, 176), (38, 96, 178), (146, 58, 158), (36, 132, 158), (62, 48, 138)]
    for _ in range(30):
        cx = int(rng.integers(-w // 8, w + w // 8))
        cy = int(rng.integers(-h // 8, h + h // 8))
        rx = int(rng.integers(max(24, w // 14), max(48, w // 3)))
        ry = int(rx * rng.uniform(0.45, 1.7))
        c = pal[int(rng.integers(0, len(pal)))]
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)
    cloud = cloud.filter(ImageFilter.GaussianBlur(radius=max(14, min(w, h) // 9)))
    ca = np.asarray(cloud).astype(np.float32)
    base = np.clip(base + ca * 0.62, 0, 255)

    bokeh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(bokeh)
    bcols = [(120, 205, 255), (200, 145, 255), (255, 215, 140), (120, 255, 224), (255, 155, 195)]
    for _ in range(max(7, int(w * h / 80000))):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        r = int(rng.integers(max(9, w // 42), max(18, w // 13)))
        c = bcols[int(rng.integers(0, len(bcols)))]
        for k in range(7, 0, -1):
            rr = r * k // 7
            al = int(16 * (8 - k) / 7)
            db.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(c[0], c[1], c[2], al))

    stars = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(stars)
    n = max(90, int(w * h / 2400))
    for _ in range(n):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        r = int(rng.choice([1, 1, 1, 2, 2, 3]))
        al = int(rng.integers(100, 255))
        ds.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, al))
    for _ in range(max(3, n // 70)):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        r = int(rng.integers(3, 6))
        ds.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 255))
        arm = r * 4
        ds.line([x - arm, y, x + arm, y], fill=(170, 220, 255, 120), width=1)
        ds.line([x, y - arm, x, y + arm], fill=(170, 220, 255, 120), width=1)

    out = Image.fromarray(base.astype(np.uint8), 'RGB').convert('RGBA')
    out = Image.alpha_composite(out, bokeh)
    out = Image.alpha_composite(out, stars)
    return out


def draw_round_panel(size, radius=None, fill=(22, 28, 66, 245), border=GOLD, bw=5):
    w, h = size
    r = radius or min(w, h) // 9
    panel = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=fill, outline=border, width=bw)
    inner = max(2, bw)
    d.rounded_rectangle([inner, inner, w - 1 - inner, h - 1 - inner], radius=max(2, r - inner),
                        outline=(120, 180, 255, 130), width=2)
    return panel


def fit_font(path, text, max_w, start, min_size=10):
    s = start
    while s > min_size:
        f = ImageFont.truetype(path, s)
        if f.getbbox(text)[2] <= max_w:
            return f
        s -= 2
    return ImageFont.truetype(path, min_size)


def glow_text(draw, xy, text, font, size, color, glow, anchor='mm', passes=5):
    for i in range(passes, 0, -1):
        off = i * max(1, size // 45)
        for dx, dy in [(-off, 0), (off, 0), (0, -off), (0, off)]:
            draw.text((xy[0] + dx, xy[1] + dy), text, font=font, fill=glow, anchor=anchor)
    draw.text(xy, text, font=font, fill=color, anchor=anchor)


# ---------------------------------------------------------------- 处理
def main():
    processed = []

    # 1) 纯白 tint 图：完全不动
    for name in ['Liquid.png', 'LiquidLine.png', 'Square.png']:
        a = np.asarray(load(name))
        assert tuple(a[:, :, :3].reshape(-1, 3)[0]) == (255, 255, 255)
        processed.append(name)

    # 2) alpha 严格保留组：仅 RGB 保持白色（原本就是白色遮罩/半圆）
    for name in ['liquid_bottom.png', 'holder_mask.png']:
        processed.append(name)  # 不写入，字节级保持

    # 3) 球体 ball_1..11 —— 星晶 11 色
    for i in range(1, 12):
        rel = 'Balls/ball_%d.png' % i
        im = load(rel)
        save(rel, remap_ball(im, CRYSTAL[i - 1]), im)
        processed.append(rel)
    # 通用白球 / 圆环
    for rel, target in [('ball.png', CRYSTAL[7]), ('Circle.png', CRYSTAL[7])]:
        im = load(rel)
        save(rel, remap_ball(im, target), im)
        processed.append(rel)
    im = load('ball_border.png')
    save('ball_border.png', remap_icon(im, (128, 82, 24), (255, 226, 160)), im)
    processed.append('ball_border.png')

    # 4) 试管管身 —— 星辉晶柱（银蓝水晶）
    im = load('holder.png')
    save('holder.png', remap_icon(im, (46, 78, 136), (214, 240, 255)), im)
    processed.append('holder.png')

    # 5) 图标 / 按钮 —— 星辉银蓝，边框类走星尘金
    gold_names = ['back_btn.png', 'menu_btn.png', 'restart_btn.png', 'skip_btn.png',
                  'undo_btn.png', 'button_border.png', 'button_border_sm.png',
                  'button_border_sm_2.png', 'sub_btn_bg.png', 'restore_icon.png',
                  'restore_icon 1.png', 'no_ads_icon.png']
    blue_names = ['lock_icon.png', 'favourite_icon.png', 'sound_on_icon.png',
                  'sound_off_icon.png', 'rating_icon.png']
    for n in gold_names:
        im = load(n)
        save(n, remap_icon(im, (104, 66, 26), (255, 224, 150)), im)
        processed.append(n)
    for n in blue_names:
        im = load(n)
        save(n, remap_icon(im, (40, 70, 132), (186, 228, 255)), im)
        processed.append(n)
    # 粒子 / 星标 / 对勾
    for n, dark, light in [('paper_partical.png', (150, 190, 255), (255, 255, 255)),
                           ('baseline_star_white_18dp.png', (190, 220, 255), (255, 255, 255)),
                           ('right_mark.png', (36, 118, 96), (162, 246, 208))]:
        im = load(n)
        save(n, remap_icon(im, dark, light), im)
        processed.append(n)

    # 6) 框体（深空底 + 星辉边）—— 保留 alpha 与内部半透明层次
    for n in ['corner_box.png', 'rounded_rect.png', 'holo_rounded_rect.png']:
        im = load(n)
        arr = np.asarray(im).astype(np.float32)
        rgb, a = arr[:, :, :3], arr[:, :, 3]
        lum = rgb.mean(axis=2)
        warm = (rgb[:, :, 0] > rgb[:, :, 2] * 1.12) & ((rgb.max(axis=2) - rgb.min(axis=2)) > 18)
        edge = warm & (lum > 168)
        out = np.zeros_like(rgb)
        out[:] = np.array(DEEP, np.float32)
        out[warm & ~edge] = np.array(DEEP2, np.float32)
        out[edge] = np.array(GOLD, np.float32)
        light = (lum > 205) & ~warm
        out[light] = np.array([226, 240, 255], np.float32)
        res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB')
        save(n, keep_alpha(res, im), im)
        processed.append(n)

    # 7) 背景大图 —— 深空星云派对（完全重绘，尺寸/mode 保持）
    for n, seed in [('Background.png', 11), ('BackgroundBlur.png', 12), ('bg_blur.png', 13)]:
        im = load(n)
        bg = make_nebula(im.width, im.height, seed)
        if 'Blur' in n:
            bg = bg.filter(ImageFilter.GaussianBlur(radius=26))
        save(n, bg, im)
        processed.append(n)

    # 8) design.png —— 星晶柱特写（无文字，构图保持中间主体）
    im = load('design.png')
    w, h = im.size
    bg = make_nebula(w, h, 21)
    panel = draw_round_panel((int(w * 0.68), int(h * 0.56)), fill=(18, 24, 60, 214),
                             border=(168, 214, 255, 235), bw=8)
    px, py = (w - panel.width) // 2, int(h * 0.18)
    bg.alpha_composite(panel, (px, py))
    d = ImageDraw.Draw(bg)
    cx = w // 2
    tube_w, tube_h = int(panel.width * 0.42), int(panel.height * 0.72)
    tx0, ty0 = cx - tube_w // 2, py + int(panel.height * 0.10)
    # 晶柱玻璃
    d.rounded_rectangle([tx0, ty0, tx0 + tube_w, ty0 + tube_h], radius=tube_w // 3,
                        fill=(26, 34, 74, 210), outline=(198, 232, 255, 255), width=7)
    # 层叠星晶矿层
    layer_h = tube_h // 6
    for k in range(6):
        c = CRYSTAL[(k * 2 + 1) % 11]
        y0 = ty0 + tube_h - (k + 1) * layer_h + 6
        y1 = ty0 + tube_h - k * layer_h - 6
        d.rounded_rectangle([tx0 + 10, y0, tx0 + tube_w - 10, y1], radius=8,
                            fill=(c[0], c[1], c[2], 236))
        d.line([tx0 + 14, y0 + 4, tx0 + tube_w - 14, y0 + 4],
               fill=(255, 255, 255, 170), width=3)
    # 晶柱高光与星屑
    d.line([tx0 + tube_w // 4, ty0 + 24, tx0 + tube_w // 4, ty0 + tube_h - 24],
           fill=(255, 255, 255, 110), width=6)
    rng = np.random.default_rng(9)
    for _ in range(70):
        x, y = int(rng.integers(px, px + panel.width)), int(rng.integers(py, py + panel.height))
        r = int(rng.choice([1, 1, 2]))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.integers(120, 230))))
    save('design.png', bg, im)
    processed.append('design.png')

    # 9) video_icon.png —— 星云播放封面
    im = load('video_icon.png')
    w, h = im.size
    vi = make_nebula(w, h, 31)
    d = ImageDraw.Draw(vi)
    d.rounded_rectangle([6, 6, w - 7, h - 7], radius=min(w, h) // 8,
                        outline=(176, 220, 255, 230), width=6)
    cx, cy = w // 2, h // 2
    r = min(w, h) // 5
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 30, 70, 235),
              outline=(255, 224, 150, 255), width=6)
    d.polygon([(cx - r // 4, cy - r // 2), (cx - r // 4, cy + r // 2), (cx + r // 2, cy)],
              fill=(255, 232, 176, 255))
    save('video_icon.png', vi, im)
    processed.append('video_icon.png')

    # 10) logo.png —— 徽标：星晶碎片派对
    im = load('logo.png')
    w, h = im.size
    lg = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lg)
    halo = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo)
    dh.ellipse([w * 0.05, h * 0.20, w * 0.95, h * 0.88], fill=(96, 132, 255, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=w // 14))
    lg = Image.alpha_composite(lg, halo)
    d = ImageDraw.Draw(lg)
    title = '星晶碎片派对'
    f = fit_font(FONT, title, int(w * 0.90), int(h * 0.20))
    glow_text(d, (w // 2, h * 0.42), title, f, f.size, (255, 246, 214, 255), (92, 124, 255, 210))
    en = 'STAR CRYSTAL PARTY'
    fe = ImageFont.truetype(FONT_BOLD, max(12, int(h * 0.075)))
    d.text((w // 2, h * 0.62), en, font=fe, fill=(188, 224, 255, 255), anchor='mm')
    # 星屑装饰
    rng = np.random.default_rng(77)
    for _ in range(34):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h))
        r = int(rng.choice([1, 1, 2]))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.integers(120, 240))))
    save('logo.png', lg, im)
    processed.append('logo.png')

    # 11) AppIcon.png —— 深空徽标应用图标
    im = load('AppIcon.png')
    w, h = im.size
    ai = make_nebula(w, h, 41)
    d = ImageDraw.Draw(ai)
    d.rounded_rectangle([w * 0.06, h * 0.26, w * 0.94, h * 0.74], radius=w // 14,
                        fill=(16, 22, 56, 205), outline=(255, 220, 150, 235), width=max(5, w // 90))
    title = '星晶碎片派对'
    f = fit_font(FONT, title, int(w * 0.84), int(h * 0.105))
    glow_text(d, (w // 2, h * 0.40), title, f, f.size, (255, 248, 220, 255), (86, 118, 255, 215))
    en = 'STAR CRYSTAL PARTY'
    fe = ImageFont.truetype(FONT_BOLD, max(16, int(h * 0.042)))
    d.text((w // 2, h * 0.53), en, font=fe, fill=(196, 230, 255, 255), anchor='mm')
    # 底部星轨
    for k in range(7):
        y = int(h * (0.80 + k * 0.027))
        d.line([int(w * 0.08), y, int(w * 0.92), y], fill=(120, 170, 255, 60 + k * 8), width=2)
    save('AppIcon.png', ai, im)
    processed.append('AppIcon.png')

    # 12) rules_img.png —— 星晶规则卡（完全重绘，尺寸保持）
    im = load('rules_img.png')
    w, h = im.size
    rl = make_nebula(w, h, 51)
    panel = draw_round_panel((w - 24, h - 24), radius=w // 24,
                             fill=(16, 22, 54, 246), border=(168, 214, 255, 245), bw=8)
    rl.alpha_composite(panel, (12, 12))
    d = ImageDraw.Draw(rl)
    ftitle = fit_font(FONT, '星晶碎片派对', int(w * 0.82), int(h * 0.070))
    glow_text(d, (w // 2, h * 0.085), '星晶碎片派对', ftitle, ftitle.size,
              (255, 246, 214, 255), (96, 128, 255, 200))
    fsub = ImageFont.truetype(FONT, int(h * 0.030))
    d.text((w // 2, h * 0.145), '星晶浅规', font=fsub, fill=(182, 222, 255, 255), anchor='mm')
    fbody = ImageFont.truetype(FONT, int(h * 0.040))
    fsmall = ImageFont.truetype(FONT, int(h * 0.036))
    lines = [
        (0.215, '旅人 · 将同色星晶汇入同一支水晶试管', fbody, (232, 240, 255, 255)),
        (0.290, '1  轻触晶柱，倒出上层星晶', fbody, (206, 228, 255, 255)),
        (0.360, '2  再轻触，倒入同色或空置的晶柱', fbody, (206, 228, 255, 255)),
        (0.430, '3  每柱容量相同，满柱即成一颗星晶', fbody, (206, 228, 255, 255)),
        (0.500, '4  集齐全部晶序，星云自会散开', fbody, (206, 228, 255, 255)),
        (0.585, '道具 · 星币', fbody, (255, 224, 150, 255)),
        (0.655, '撤销倒晶    重置晶席    跃过晶序', fsmall, (206, 228, 255, 255)),
        (0.730, '观看激励广告可领取星币', fsmall, (206, 228, 255, 255)),
    ]
    for ty, txt, fnt, col in lines:
        d.text((w * 0.10, h * ty), txt, font=fnt, fill=col, anchor='lm')
    # 底部 11 颗星晶样本
    n = 11
    gap = int(w * 0.78 / (n - 1))
    x0 = (w - gap * (n - 1)) // 2
    y0 = int(h * 0.90)
    rr = int(w * 0.030)
    for i in range(n):
        c = CRYSTAL[i]
        x = x0 + i * gap
        d.ellipse([x - rr, y0 - rr, x + rr, y0 + rr], fill=(c[0], c[1], c[2], 240),
                  outline=(230, 244, 255, 220), width=3)
    save('rules_img.png', rl, im)
    processed.append('rules_img.png')

    # 13) 剩余图片兜底：确认全部覆盖
    allfiles = []
    for root, _, fs in os.walk(SPR):
        for fn in fs:
            if fn.lower().endswith('.png'):
                rel = os.path.relpath(os.path.join(root, fn), SPR).replace(os.sep, '/')
                allfiles.append(rel)
    missing = sorted(set(allfiles) - set(processed))
    print('processed:', len(processed))
    print('total png:', len(allfiles))
    print('missing:', missing)


if __name__ == '__main__':
    main()
