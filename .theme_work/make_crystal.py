# -*- coding: utf-8 -*-
"""生成星晶矿层纹理（灰度，供 SpriteRenderer tint 上色）。
- crystal_liquid.png : 主体矿层，256x256，将替代 Liquid.png 作为 _renderer 的 sprite
- 同时重写 liquid_bottom.png 的 RGB（alpha 逐像素保持不变）——底部晶体高光

纹理必须是灰度(R=G=B)：Unity tint = 顶点色 × 纹理色，灰度保留色相只贡献明暗层次。
"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPR = os.path.join(ROOT, 'Assets', 'Sprites')
CRYSTAL_DIR = os.path.join(ROOT, 'Assets', 'Crystal')
os.makedirs(CRYSTAL_DIR, exist_ok=True)

rng = np.random.default_rng(20261216)


def voronoi_gray(size, n_seeds, seed, lo=0.58, hi=0.98, edge_w=0.055):
    """手写 Voronoi 碎晶：每个晶面一个灰度，边界亮线模拟晶棱高光。"""
    r = np.random.default_rng(seed)
    h = w = size
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    pts = r.uniform(0, size, (n_seeds, 2))
    # 距离每个种子的欧氏距离，取最近
    best = np.full((h, w), np.inf, np.float32)
    best2 = np.full((h, w), np.inf, np.float32)
    idx = np.zeros((h, w), np.int32)
    for i, (px, py) in enumerate(pts):
        d = (xs - px) ** 2 + (ys - py) ** 2
        upd = d < best
        best2 = np.where(upd, best, np.minimum(best2, d))
        best = np.where(upd, d, best)
        idx = np.where(upd, i, idx)
    # 每个晶面基础灰度
    face = r.uniform(lo, hi, n_seeds).astype(np.float32)
    g = face[idx]
    # 晶面内渐变：离种子越远越暗一点（模拟斜切面）
    g *= (1.0 - np.clip(np.sqrt(best) / size, 0, 1) * 0.22)
    # 晶棱高光：最近与次近距离差很小的地方 = 边界，提亮
    diff = np.sqrt(best2) - np.sqrt(best)
    edge = np.clip(1.0 - diff / (size * edge_w), 0, 1)
    g = g + edge * 0.20
    # 星尘亮点
    stars = r.random((h, w))
    g += np.where(stars > 0.9985, 0.32, 0.0)
    g = np.clip(g, 0.30, 1.0)
    return g


def save_gray(gray, path):
    v = (np.clip(gray, 0, 1) * 255).astype(np.uint8)
    rgba = np.stack([v, v, v, np.full_like(v, 255)], axis=2)
    Image.fromarray(rgba, 'RGBA').save(path)


# --- 主体矿层纹理 256x256 ---
gray = voronoi_gray(256, 46, 101, lo=0.62, hi=0.99, edge_w=0.045)
# 叠加轻微的斜向条纹，强化"层叠矿层"感（很淡，避免像水波）
ys, xs = np.mgrid[0:256, 0:256].astype(np.float32)
band = np.sin((ys + xs * 0.35) * 0.16) * 0.025
gray = np.clip(gray + band, 0.3, 1.0)
save_gray(gray, os.path.join(CRYSTAL_DIR, 'crystal_liquid.png'))
print('wrote crystal_liquid.png 256x256')

# --- meta 文件（pivot 0.5,0 / ppu 256 -> 1x1 unit，与 Liquid.png 等效）---
meta = '''fileFormatVersion: 2
guid: 3c8f51a7d9b04612a5e37c1f0bd94e62
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {}
  serializedVersion: 11
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: 1
    linearTexture: 0
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
    alphaTestReferenceValue: 0.5
    mipMapFadeDistanceStart: 1
    mipMapFadeDistanceEnd: 3
  bumpmap:
    convertToNormalMap: 0
    externalNormalMap: 0
    heightScale: 0.25
    normalMapFilter: 0
  isReadable: 0
  streamingMipmaps: 0
  streamingMipmapsPriority: 0
  grayScaleToAlpha: 0
  generateCubemap: 6
  cubemapConvolution: 0
  seamlessCubemap: 0
  textureFormat: 1
  maxTextureSize: 2048
  textureSettings:
    serializedVersion: 2
    filterMode: 1
    aniso: 1
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  nPOTScale: 1
  lightmap: 0
  compressionQuality: 50
  spriteMode: 1
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 7
  spritePivot: {x: 0.5, y: 0}
  spritePixelsToUnits: 256
  spriteBorder: {x: 0, y: 0, z: 0, w: 0}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 0
  spriteTessellationDetail: -1
  textureType: 8
  textureShape: 1
  singleChannelComponent: 0
  maxTextureSizeSet: 0
  compressionQualitySet: 0
  textureFormatSet: 0
  applyGammaDecoding: 1
  platformSettings:
  - serializedVersion: 3
    buildTarget: DefaultTexturePlatform
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: 4
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
  spriteSheet:
    serializedVersion: 2
    sprites: []
    outline: []
    physicsShape: []
    bones: []
    spriteID: 5e97eb03825dee720800000000000000
    internalID: 0
    vertices: []
    indices: 
    edges: []
    weights: []
    secondaryTextures: []
  spritePackingTag: 
  pSDRemoveMatte: 0
  pSDShowRemoveMatteOption: 0
  userData: 
  assetBundleName: 
  assetBundleVariant: 
'''
open(os.path.join(CRYSTAL_DIR, 'crystal_liquid.png.meta'), 'w', newline='').write(meta)
print('wrote crystal_liquid.png.meta')

# --- liquid_bottom.png: RGB 改晶体高光，alpha 逐像素保持 ---
p = os.path.join(SPR, 'liquid_bottom.png')
im = Image.open(p).convert('RGBA')
arr = np.asarray(im)
alpha = arr[:, :, 3].copy()  # 严格保留
h, w = alpha.shape
# 用同一套碎晶，但按底部形状裁
g = voronoi_gray(256, 26, 77, lo=0.72, hi=1.0, edge_w=0.05)
gimg = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8), 'L').resize((w, h), Image.LANCZOS)
gv = np.asarray(gimg).astype(np.float32)
# 顶部更亮（液面边缘高光），到底部略暗
ys = np.linspace(1.06, 0.80, h).astype(np.float32)[:, None]
gv = np.clip(gv * ys, 0, 255).astype(np.uint8)
out = np.zeros_like(arr)
out[:, :, 0] = gv
out[:, :, 1] = gv
out[:, :, 2] = gv
out[:, :, 3] = alpha  # alpha 逐像素不变
new = Image.fromarray(out, 'RGBA')
assert np.array_equal(np.asarray(new)[:, :, 3], alpha)
new.save(p)
print('liquid_bottom.png RGB -> crystal highlight, alpha identical')
