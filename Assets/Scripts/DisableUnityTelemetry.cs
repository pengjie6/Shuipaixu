using UnityEngine;

/// <summary>
/// 关闭 Unity 引擎自带的统计/遥测（Unity Analytics、性能上报等）。
///
/// 背景：抖音小游戏环境只允许访问白名单域名，引擎内置的统计服务
/// （config.uca.cloud.unity3d.com / cdp.cloud.unity.cn / cdp.cloud.unity3d.com/v1/events）
/// 不在白名单里，运行时会不停报「url not in domain list」刷屏。
/// 配合 ProjectSettings 里已关闭的 cloudServicesEnabled 使用。
///
/// 本文件完全独立，删除即可还原，不影响任何游戏逻辑。
/// </summary>
public static class DisableUnityTelemetry
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void Disable()
    {
        try { UnityEngine.Analytics.Analytics.enabled = false; } catch (System.Exception) { }
        try { UnityEngine.Analytics.Analytics.deviceStatsEnabled = false; } catch (System.Exception) { }
        try { UnityEngine.Analytics.Analytics.initializeOnStartup = false; } catch (System.Exception) { }
        try { UnityEngine.Analytics.PerformanceReporting.enabled = false; } catch (System.Exception) { }
        Debug.Log("[遥测] Unity Analytics / 性能上报已关闭");
    }
}
