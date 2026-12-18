# -*- coding: utf-8 -*-
"""星晶碎片派对 —— 文案替换（场景 m_Text / 脚本字符串 / JSON 产品名）。
场景走 \\uXXXX 字节替换，保留原行尾与行数；脚本与 JSON 走明文替换。
"""
import os, re, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 明文映射（脚本字符串 / JSON）
PLAIN = [
    # GamePlayPanel.cs
    ('茶序 {LevelManager', '晶序 {LevelManager'),
    ('"云路中断","抱歉，暂无可用的茶币视频，请检查网络连接！"',
     '"星路中断","抱歉，暂无可用的星币视频，请检查网络连接！"'),
    ('"跃席","观看视频跃过此茶序"', '"跃席","观看视频跃过此晶序"'),
    ('"收盏？","确定要结束这场温茶时光吗？"', '"收晶？","确定要结束这场星晶派对吗？"'),
    # UIManager.cs
    ('"茶已泡成！", "你已品完该茶席的全部茶序"',
     '"星晶已成！", "你已集齐该晶席的全部晶序"'),
    # PaiHangBang.cs
    ('快来试试温茶闲看流云！', '快来试试星晶碎片派对！'),
    ('我在温茶闲看流云中分茶成序，快来挑战我吧！', '我在星晶碎片派对中分晶成序，快来挑战我吧！'),
    # project.config.json
    ('"projectname":"温茶闲看流云"', '"projectname":"星晶碎片派对"'),
]

# 场景 m_Text：明文 -> 星晶（脚本会用 \uXXXX 形式在字节层替换）
SCENE_MAP = {
    '暂不': '暂不',
    '稍后': '稍后',
    '愿意点一颗星，为温茶闲趣添香吗？\n只需不到一分钟。\n感谢你的品鉴！':
        '愿意点一颗星，为星晶派对添辉吗？\n只需不到一分钟。\n感谢你的品鉴！',
    '喜欢这段温茶闲趣吗？': '喜欢这场星晶派对吗？',
    '确认': '确认',
    '点盏留香': '点晶留辉',
    '收盏': '收晶',
    '半盏': '半晶',
    '温茶': '星晶',
    '清汤': '清辉',
    '烹茶': '熔晶',
    '分茶入盏': '分晶入柱',
    '浓茗': '璀璨',
    '茶汤': '晶辉',
    '茶序': '晶序',
    '茶席': '晶席',
    '茶序 12': '晶序 12',
    '茶序 10': '晶序 10',
    '茶盏': '晶盏',
    '云畔茶轩': '星畔晶殿',
    '一泡功成': '一晶功成',
    '再续一盏': '再续一柱',
    '点击续盏！': '点击续晶！',
    '茶香四溢！': '晶辉四溢！',
    '已斟满！': '已晶满！',
    # Canvas / MainMenuPanel prefab 中的同类文案
    '进入云畔茶栏': '进入星畔晶栏',
    '进入云游茶栏': '进入星游晶栏',
}


def esc(s):
    """Python str -> Unity YAML \\uXXXX 转义（大写十六进制），换行 -> \\n。"""
    out = []
    for ch in s:
        if ch == '\n':
            out.append('\\n')
        elif ord(ch) < 128:
            out.append(ch)
        else:
            out.append('\\u%04X' % ord(ch))
    return ''.join(out)


def apply_scene(path):
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    count = 0
    # 匹配 m_Text: "...." 中的引号串
    pat = re.compile(r'(m_Text: )("(?:[^"\\]|\\.)*")')

    def repl(m):
        nonlocal count
        prefix, quoted = m.group(1), m.group(2)
        s = json.loads(quoted)
        if s in SCENE_MAP and SCENE_MAP[s] != s:
            count += 1
            return prefix + '"' + esc(SCENE_MAP[s]) + '"'
        return m.group(0)

    new = pat.sub(repl, text)
    # 行尾与行数校验
    assert new.count('\n') == text.count('\n'), path
    open(path, 'wb').write(new.encode('utf-8'))
    print('%-32s replaced=%d lines=%d' % (os.path.basename(path), count, new.count('\n')))
    return count


def apply_plain(path):
    raw = open(path, 'rb').read()
    # 处理 BOM
    bom = b''
    if raw.startswith(b'\xef\xbb\xbf'):
        bom, raw = raw[:3], raw[3:]
    text = raw.decode('utf-8')
    n = 0
    for old, newstr in PLAIN:
        if old in text:
            text = text.replace(old, newstr)
            n += 1
    open(path, 'wb').write(bom + text.encode('utf-8'))
    print('%-45s replaced=%d' % (path.replace(ROOT, '.'), n))


# AdSDK prefab 里的 \\uXXXX 文案（保留「侧边栏」标题）
ADSCENE_MAP = {
    '添加茶币': '添加星币',
    '看广告领茶币': '看广告领星币',
    '进入云游茶栏': '进入星游晶栏',
    '进入云畔茶栏': '进入星畔晶栏',
    '温茶看云客': '星晶看云客',
    '流云茶事记': '流云晶事记',
}


def apply_escaped_plain(path, mapping):
    """把明文映射转成 \\uXXXX 后在字节层替换（用于 prefab / .asset）。"""
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    n = 0
    for old, newstr in mapping.items():
        o, nn = esc(old), esc(newstr)
        if o in text:
            text = text.replace(o, nn)
            n += 1
    open(path, 'wb').write(text.encode('utf-8'))
    print('%-55s replaced=%d' % (path.replace(ROOT, '.'), n))
    return n


def apply_product_name(path):
    """productName: "\\u6E29\\u8336\\u95F2\\u770B\\u6D41\\u4E91" -> 星晶碎片派对。"""
    raw = open(path, 'rb').read()
    text = raw.decode('utf-8')
    old = 'productName: "' + esc('温茶闲看流云') + '"'
    new = 'productName: "' + esc('星晶碎片派对') + '"'
    n = text.count(old)
    assert n >= 1, 'productName pattern not found'
    text = text.replace(old, new)
    open(path, 'wb').write(text.encode('utf-8'))
    print('%-55s productName replaced=%d' % (path.replace(ROOT, '.'), n))


def main():
    total = 0
    for p in ['Assets/Scenes/Splash.unity', 'Assets/Scenes/MainMenu.unity', 'Assets/Scenes/Main.unity']:
        total += apply_scene(os.path.join(ROOT, *p.split('/')))
    for p in ['Assets/Scripts/GamePlayPanel.cs', 'Assets/Scripts/Game/UIManager.cs',
              'Assets/AdSDK/Scripts/PaiHangBang.cs', 'project.config.json']:
        apply_plain(os.path.join(ROOT, *p.split('/')))
    # 产品名
    apply_product_name(os.path.join(ROOT, 'ProjectSettings', 'ProjectSettings.asset'))
    # AdSDK prefab 文案（保留「侧边栏」标题，不动 ima1/ima2）
    for p in ['Assets/AdSDK/Resources/AdConfirm.prefab',
              'Assets/AdSDK/Resources/AdSliderBar.prefab',
              'Assets/AdSDK/Resources/AdSliderBar_Hor.prefab']:
        apply_escaped_plain(os.path.join(ROOT, *p.split('/')), ADSCENE_MAP)
    print('scene m_Text total replaced:', total)


if __name__ == '__main__':
    main()
