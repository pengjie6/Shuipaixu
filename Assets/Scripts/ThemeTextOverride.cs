// 循关步步攻坚 —— 独立换肤补丁（新增文件，不修改任何现有脚本）
// 作用：把代码运行时生成的旧茶主题文案转换为攻坚主题。
// 删除本文件即可完全还原，不影响原游戏逻辑。
using System;
using UnityEngine;
using UnityEngine.UI;

public static class ThemeTextOverride
{
    // 长句优先，避免短词先命中造成残留
    private static readonly string[][] Rules =
    {
        new[] { "抱歉，暂无可用的茶币视频，请检查网络连接！", "抱歉，暂无可用的攻坚点视频，请检查网络连接！" },
        new[] { "你已品完该茶席的全部茶序", "你已打通该攻坚线的全部关卡" },
        new[] { "确定要结束这场温茶时光吗？", "确定要结束这场攻坚行动吗？" },
        new[] { "观看视频跃过此茶序", "观看视频跃过此关卡" },
        new[] { "愿意点一颗星，为温茶闲趣添香吗？", "愿意点一颗星，为攻坚挑战助力吗？" },
        new[] { "感谢你的品鉴！", "感谢你的支持！" },
        new[] { "喜欢这段温茶闲趣吗？", "喜欢这场攻坚挑战吗？" },
        new[] { "我在温茶闲看流云中分茶成序，快来挑战我吧！", "我在循关步步攻坚中层层突破，快来挑战我吧！" },
        new[] { "快来试试温茶闲看流云！", "快来试试循关步步攻坚！" },
        new[] { "茶已泡成！", "攻坚完成！" },
        new[] { "云路中断", "通道中断" },
        new[] { "收盏？", "收兵？" },
        new[] { "跃席", "跃关" },
        new[] { "温茶闲趣", "攻坚挑战" },
        new[] { "温茶闲看流云", "循关步步攻坚" },
        new[] { "茶币", "攻坚点" },
        new[] { "茶席", "攻坚线" },
        new[] { "茶序", "关卡" },
        new[] { "茶汤", "试剂" },
    };

    public static string Convert(string s)
    {
        if (string.IsNullOrEmpty(s)) return s;

        // 关卡命名：茶序 N -> 第 N 关攻坚
        if (s.StartsWith("茶序 ", StringComparison.Ordinal))
        {
            string no = s.Substring(3).Trim();
            return "第 " + no + " 关攻坚";
        }

        for (int i = 0; i < Rules.Length; i++)
        {
            if (s.IndexOf(Rules[i][0], StringComparison.Ordinal) >= 0)
                s = s.Replace(Rules[i][0], Rules[i][1]);
        }
        return s;
    }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Init()
    {
        // 纯静态挂钩，不创建任何场景对象；重复进出场景不会重复注册
        Canvas.willRenderCanvases -= PatchAll;
        Canvas.willRenderCanvases += PatchAll;
    }

    // 画布渲染前触发，晚于游戏脚本的 Start/Update，能覆盖运行时赋值的文本
    private static void PatchAll()
    {
        Text[] texts = UnityEngine.Object.FindObjectsOfType<Text>(true);
        for (int i = 0; i < texts.Length; i++)
        {
            Text t = texts[i];
            if (t == null) continue;
            string src = t.text;
            string dst = Convert(src);
            if (!string.Equals(src, dst, StringComparison.Ordinal))
                t.text = dst;
        }
    }
}
