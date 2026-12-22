# -*- coding: utf-8 -*-
"""Splash.unity 挂「好的」按钮广告图标（自动适配行尾；C# 幂等补丁）。"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CRY = os.path.join(ROOT, 'Assets', 'Crystal')

GOID, RTID, CRID, IMGID = 881559979353063924, 885915961057103636, 746760542699410095, 369741100573501731
BTN_RT = 6226509937263903788
IMG_SCRIPT = 'fe87c0e1cc204ed48ad3b37840f39efc'
ICON_GUID = '9d24c7e5f8a34b16b0d95c2e7a4f1b83'
PANEL_SCRIPT = 'c490f9f867bdb8c44b953fe0d71f944d'

# ---------- 1) 图标 + meta（幂等） ----------
src = Image.open(os.path.join(ROOT, 'Assets', 'AdSDK', 'Resources', 'vd (2).png')).convert('RGBA')
arr = np.asarray(src).copy()
arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = 255, 226, 150
Image.fromarray(arr, 'RGBA').save(os.path.join(CRY, 'ad_video_icon.png'))
meta_path = os.path.join(CRY, 'ad_video_icon.png.meta')
if not os.path.exists(meta_path):
    import shutil
    shutil.copy(os.path.join(ROOT, '.theme_work', 'icon_meta_template.txt'), meta_path)
print('1) icon ok')

# ---------- 2) PopUpPanel.cs（幂等，BOM+CRLF） ----------
p = os.path.join(ROOT, 'Assets', 'Scripts', 'PopUpPanel.cs')
raw = open(p, 'rb').read()
if b'_adIcon' not in raw:
    bom, body = raw[:3], raw[3:].decode('utf-8')
    old_field = "    [SerializeField] private List<Button> _buttons = new List<Button>();\r\n"
    body = body.replace(old_field, old_field + "    [SerializeField] private GameObject _adIcon;\r\n")
    old_loop_end = ("                    _buttons[i].GetComponentInChildren<Text>().text = value.Buttons[i].Title;\r\n"
                    "                }\r\n            }\r\n\r\n            _mViewModel = value;\r\n")
    new_loop_end = ("                    _buttons[i].GetComponentInChildren<Text>().text = value.Buttons[i].Title;\r\n"
                    "                }\r\n            }\r\n\r\n"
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
    print('2) cs patched')
else:
    print('2) cs already patched')

# ---------- 3) Splash.unity（自动行尾） ----------
p = os.path.join(ROOT, 'Assets', 'Scenes', 'Splash.unity')
raw = open(p, 'rb').read()
crlf = raw.count(b'\r\n') == raw.count(b'\n') and raw.count(b'\n') > 0
sep = '\r\n' if crlf else '\n'
s = raw.decode('utf-8')
print('3) scene newline:', repr(sep))

assert '_adIcon' not in s or GOID in s, 'scene may already contain icon'

# 3a. 按钮 m_Children
old_children = sep.join(["  m_Children:", "  - {fileID: 6258964227926905809}",
                         "  m_Father: {fileID: 8688144629924494412}"])
new_children = sep.join(["  m_Children:", "  - {fileID: 6258964227926905809}",
                         "  - {fileID: %d}" % RTID,
                         "  m_Father: {fileID: 8688144629924494412}"])
assert s.count(old_children) == 1, 'children anchor not unique'
s = s.replace(old_children, new_children)

# 3b. PopUpPanel 字段
old_btns = sep.join(["  _buttons:",
                     "  - {fileID: 1614975008464387626}",
                     "  - {fileID: 6589429134990221564}"])
new_btns = old_btns + sep + "  _adIcon: {fileID: %d}" % GOID
assert s.count(old_btns) == 1, 'buttons anchor not unique'
s = s.replace(old_btns, new_btns)

# 3c. 新 YAML 块
B = lambda d: sep.join(d)
block = B([
    '--- !u!1 &%d' % GOID,
    'GameObject:',
    '  m_ObjectHideFlags: 0',
    '  m_CorrespondingSourceObject: {fileID: 0}',
    '  m_PrefabInstance: {fileID: 0}',
    '  m_PrefabAsset: {fileID: 0}',
    '  serializedVersion: 6',
    '  m_Component:',
    '  - component: {fileID: %d}' % RTID,
    '  - component: {fileID: %d}' % CRID,
    '  - component: {fileID: %d}' % IMGID,
    '  m_Layer: 5',
    '  m_Name: AdVideoIcon',
    '  m_TagString: Untagged',
    '  m_Icon: {fileID: 0}',
    '  m_NavMeshLayer: 0',
    '  m_StaticEditorFlags: 0',
    '  m_IsActive: 1',
    '--- !u!224 &%d' % RTID,
    'RectTransform:',
    '  m_ObjectHideFlags: 0',
    '  m_CorrespondingSourceObject: {fileID: 0}',
    '  m_PrefabInstance: {fileID: 0}',
    '  m_PrefabAsset: {fileID: 0}',
    '  m_GameObject: {fileID: %d}' % GOID,
    '  m_LocalRotation: {x: 0, y: 0, z: 0, w: 1}',
    '  m_LocalPosition: {x: 0, y: 0, z: 0}',
    '  m_LocalScale: {x: 1, y: 1, z: 1}',
    '  m_ConstrainProportionsScale: 0',
    '  m_Children: []',
    '  m_Father: {fileID: %d}' % BTN_RT,
    '  m_RootOrder: 1',
    '  m_LocalEulerAnglesHint: {x: 0, y: 0, z: 0}',
    '  m_AnchorMin: {x: 0.5, y: 0.5}',
    '  m_AnchorMax: {x: 0.5, y: 0.5}',
    '  m_AnchoredPosition: {x: -56, y: 30.18}',
    '  m_SizeDelta: {x: 44, y: 34}',
    '  m_Pivot: {x: 0.5, y: 0.5}',
    '--- !u!222 &%d' % CRID,
    'CanvasRenderer:',
    '  m_ObjectHideFlags: 0',
    '  m_CorrespondingSourceObject: {fileID: 0}',
    '  m_PrefabInstance: {fileID: 0}',
    '  m_PrefabAsset: {fileID: 0}',
    '  m_GameObject: {fileID: %d}' % GOID,
    '  m_CullTransparentMesh: 0',
    '--- !u!114 &%d' % IMGID,
    'MonoBehaviour:',
    '  m_ObjectHideFlags: 0',
    '  m_CorrespondingSourceObject: {fileID: 0}',
    '  m_PrefabInstance: {fileID: 0}',
    '  m_PrefabAsset: {fileID: 0}',
    '  m_GameObject: {fileID: %d}' % GOID,
    '  m_Enabled: 1',
    '  m_EditorHideFlags: 0',
    '  m_Script: {fileID: 11500000, guid: %s, type: 3}' % IMG_SCRIPT,
    '  m_Name: ',
    '  m_EditorClassIdentifier: ',
    '  m_Material: {fileID: 0}',
    '  m_Color: {r: 1, g: 1, b: 1, a: 1}',
    '  m_RaycastTarget: 0',
    '  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}',
    '  m_Maskable: 1',
    '  m_OnCullStateChanged:',
    '    m_PersistentCalls:',
    '      m_Calls: []',
    '  m_Sprite: {fileID: 21300000, guid: %s, type: 3}' % ICON_GUID,
    '  m_Type: 0',
    '  m_PreserveAspect: 0',
    '  m_FillCenter: 1',
    '  m_FillMethod: 4',
    '  m_FillAmount: 1',
    '  m_FillClockwise: 1',
    '  m_FillOrigin: 0',
    '  m_UseSpriteMesh: 0',
    '  m_PixelsPerUnitMultiplier: 1',
    '',
])
if not s.endswith('\n'):
    s += sep
s += block
open(p, 'wb').write(s.encode('utf-8'))
print('4) scene patched, lines=%d crlf=%d' % (s.count('\n'), s.count('\r\n')))
