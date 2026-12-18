# -*- coding: utf-8 -*-
"""AdSDK 侧边栏底板与按钮换肤：仅重着色，保留尺寸/RGBA/alpha；不写任何文字。
标题「侧边栏」保持在 prefab 中不变；ima1/ima2 不触碰。
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AD = os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources')


def recolor(path, dark, light, whitemax=205):
    im = Image.open(path).convert('RGBA')
    arr = np.asarray(im).astype(np.float32)
    rgb, a = arr[:, :, :3], arr[:, :, 3]
    lum = rgb.mean(axis=2) / 255.0
    d, l = np.array(dark, np.float32), np.array(light, np.float32)
    out = d[None, None, :] * (1 - lum[:, :, None]) + l[None, None, :] * lum[:, :, None]
    w = np.clip((rgb.min(axis=2) - whitemax) / (255 - whitemax), 0, 1)[:, :, None]
    out = out * (1 - w) + np.array([246, 250, 255], np.float32) * w
    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    res.putalpha(Image.fromarray(a.astype(np.uint8), 'L'))
    assert res.size == im.size
    res.save(path)


# 深空蓝紫底 + 星辉银边；星金按钮底 + 亮金边
recolor(os.path.join(AD, '侧边栏底板.png'), (18, 24, 58), (150, 196, 246))
recolor(os.path.join(AD, '侧边栏 (2).png'), (40, 70, 132), (206, 236, 255))
recolor(os.path.join(AD, '按钮.png'), (96, 66, 26), (255, 226, 156))
recolor(os.path.join(AD, 'ui_button_blue.png'), (30, 54, 104), (176, 220, 255))
recolor(os.path.join(AD, 'ui_button_brown.png'), (92, 64, 28), (255, 222, 152))
recolor(os.path.join(AD, 'ui_upgrades_frame.png'), (26, 30, 66), (168, 208, 252))
recolor(os.path.join(AD, '领取按钮.png'), (92, 64, 28), (255, 224, 152))
print('AdSDK sidebar/button art recolored (ima1/ima2 untouched)')
