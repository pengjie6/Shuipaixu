# -*- coding: utf-8 -*-
"""「好的」按钮广告标识：① 生成星金色视频图标 ② 改 PopUpPanel.cs 显隐逻辑 ③ Splash.unity 挂图标。"""
import os, re
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRY = os.path.join(ROOT, 'Assets', 'Crystal')

GOID, RTID, CRID, IMGID = 881559979353063924, 885915961057103636, 746760542699410095, 369741100573501731
BTN_RT = 6226509937263903788      # 「好的」按钮 RectTransform
PANEL_SCRIPT = 'c490f9f867bdb8c44b953fe0d71f944d'  # PopUpPanel.cs
IMG_SCRIPT = 'fe87c0e1cc204ed48ad3b37840f39efc'    # UnityEngine.UI.Image
ICON_GUID = '9d24c7e5f8a34b16b0d95c2e7a4f1b83'      # ad_video_icon.png

# ---------- 1) 星金色视频图标（保留 vd (2).png 形状/alpha） ----------
src = Image.open(os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources', 'vd (2).png')).convert('RGBA')
arr = np.asarray(src).copy()
arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = 255, 226, 150  # 星尘金
Image.fromarray(arr, 'RGBA').save(os.path.join(CRY, 'ad_video_icon.png'))

icon_meta = '''fileFormatVersion: 2
guid: %s
TextureImporter:
  internalIDToNameTable: []
  externalObjects: {}
  serializedVersion: 11
  mipmaps:
    mipMapMode: 0
    enableMipMap: 0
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
  nPOTScale: 0
  lightmap: 0
  compressionQuality: 50
  spriteMode: 1
  spriteExtrude: 1
  spriteMeshType: 1
  alignment: 0
  spritePivot: {x: 0.5, y: 0.5}
  spritePixelsToUnits: 100
  spriteBorder: {x: 0, y: 0, z: 0, w: 0}
  spriteGenerateFallbackPhysicsShape: 1
  alphaUsage: 1
  alphaIsTransparency: 1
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
    textureCompression: 0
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
''' % ICON_GUID
open(os.path.join(CRY, 'ad_video_icon.png.meta'), 'w', newline='').write(icon_meta)
print('1) icon written')

# ---------- 2) PopUpPanel.cs（BOM + CRLF 原样保留） ----------
p = os.path.join(ROOT, 'Assets', 'Scripts', 'PopUpPanel.cs')
raw = open(p, 'rb').read()
bom = raw[:3]
body = raw[3:].decode('utf-8')
old_field = "    [SerializeField] private List<Button> _buttons = new List<Button>();\r\n"
new_field = old_field + "    [SerializeField] private GameObject _adIcon;\r\n"
assert body.count(old_field) == 1
body = body.replace(old_field, new_field)

old_loop_end = "                    _buttons[i].GetComponentInChildren<Text>().text = value.Buttons[i].Title;\r\n                }\r\n            }\r\n\r\n            _mViewModel = value;\r\n"
new_loop_end = ("                    _buttons[i].GetComponentInChildren<Text>().text = value.Buttons[i].Title;\r\n"
                "                }\r\n"
                "            }\r\n\r\n"
                "            var isAd = (value.Title ?? string.Empty).Contains(\"视频\")\r\n"
                "                       || (value.Title ?? string.Empty).Contains(\"广告\")\r\n"
                "                       || (value.Message ?? string.Empty).Contains(\"视频\")\r\n"
                "                       || (value.Message ?? string.Empty).Contains(\"广告\");\r\n"
                "            if (_adIcon != null)\r\n"
                "                _adIcon.SetActive(isAd);\r\n\r\n"
                "            _mViewModel = value;\r\n")
assert body.count(old_loop_end) == 1
body = body.replace(old_loop_end, new_loop_end)
open(p, 'wb').write(bom + body.encode('utf-8'))
print('2) PopUpPanel.cs patched, crlf=%d' % body.count('\r\n'))

# ---------- 3) Splash.unity（LF 原样保留） ----------
p = os.path.join(ROOT, 'Assets', 'Scenes', 'Splash.unity')
s = open(p, 'rb').read().decode('utf-8')

# 3a. 按钮 m_Children 挂图标
old_children = "  m_Children:\n  - {fileID: 6258964227926905809}\n  m_Father: {fileID: 8688144629924494412}"
new_children = ("  m_Children:\n  - {fileID: 6258964227926905809}\n"
                "  - {fileID: %d}\n  m_Father: {fileID: 8688144629924494412}" % RTID)
assert s.count(old_children) == 1
s = s.replace(old_children, new_children)

# 3b. PopUpPanel 序列化字段加 _adIcon（接在 _buttons 列表后）
old_btns = "  _buttons:\n  - {fileID: 1614975008464387626}\n  - {fileID: 6589429134990221564}"
new_btns = old_btns + "\n  _adIcon: {fileID: %d}" % GOID
assert s.count(old_btns) == 1
s = s.replace(old_btns, new_btns)

# 3c. 追加 4 个新 YAML 块（LF）
block = '''--- !u!1 &{goid}
GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
  - component: {{fileID: {rtid}}}
  - component: {{fileID: {crid}}}
  - component: {{fileID: {imgid}}}
  m_Layer: 5
  m_Name: AdVideoIcon
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1
--- !u!224 &{rtid}
RectTransform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {goid}}}
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: {btn_rt}}}
  m_RootOrder: 1
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
  m_AnchorMin: {{x: 0.5, y: 0.5}}
  m_AnchorMax: {{x: 0.5, y: 0.5}}
  m_AnchoredPosition: {{x: -56, y: 30.18}}
  m_SizeDelta: {{x: 44, y: 34}}
  m_Pivot: {{x: 0.5, y: 0.5}}
--- !u!222 &{crid}
CanvasRenderer:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {goid}}}
  m_CullTransparentMesh: 0
--- !u!114 &{imgid}
MonoBehaviour:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {goid}}}
  m_Enabled: 1
  m_EditorHideFlags: 0
  m_Script: {{fileID: 11500000, guid: {img_script}, type: 3}}
  m_Name: 
  m_EditorClassIdentifier: 
  m_Material: {{fileID: 0}}
  m_Color: {{r: 1, g: 1, b: 1, a: 1}}
  m_RaycastTarget: 0
  m_RaycastPadding: {{x: 0, y: 0, z: 0, w: 0}}
  m_Maskable: 1
  m_OnCullStateChanged:
    m_PersistentCalls:
      m_Calls: []
  m_Sprite: {{fileID: 21300000, guid: {icon_guid}, type: 3}}
  m_Type: 0
  m_PreserveAspect: 0
  m_FillCenter: 1
  m_FillMethod: 4
  m_FillAmount: 1
  m_FillClockwise: 1
  m_FillOrigin: 0
  m_UseSpriteMesh: 0
  m_PixelsPerUnitMultiplier: 1
'''.format(goid=GOID, rtid=RTID, crid=CRID, imgid=IMGID, btn_rt=BTN_RT,
           img_script=IMG_SCRIPT, icon_guid=ICON_GUID)
if not s.endswith('\n'):
    s += '\n'
s += block
open(p, 'wb').write(s.encode('utf-8'))
print('3) Splash.unity patched, lines=%d' % s.count('\n'))
