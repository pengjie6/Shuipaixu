using System;
using Game;
using UnityEngine;

/// <summary>
/// 广告总入口（已切换为「抖音小游戏」单一渠道）。
/// 真正的平台实现见 Assets/AdSDK/Scripts：
///   AdManager（场景节点 DouyinAdManager）→ IAdPlatform → TikTokPlatform（TTSDK）
/// 这个类只负责把游戏逻辑的调用翻译成抖音广告调用，对外 API 与原 AdMob/UnityAds 版本保持一致。
/// </summary>
// ReSharper disable once HollowTypeName
public partial class AdsManager : Singleton<AdsManager>
{
    /// <summary>
    /// 编辑器里没有真实广告，默认模拟成「看完广告」，方便调试跳过关卡等流程。
    /// 打包到抖音真机时这段代码不参与编译。
    /// </summary>
    public static bool SimulateAdsInEditor = true;

    public bool Initialized { get; private set; }

    public static int InterstitialCount { get; private set; } = 0;

    private void Start()
    {
        Init();
    }

    public void Init()
    {
        if (Initialized)
            return;

        if (AdManager.Instance == null)
        {
            Debug.LogWarning("[广告] 场景里没有 DouyinAdManager 节点，广告将不可用。" +
                             "请在 Splash 场景的 DouyinAdManager 上填写小游戏 AppId 与广告位 ID。");
        }
        else
        {
            Debug.Log("[广告] 已使用抖音小游戏广告通道");
        }

        Initialized = true;
    }

    /// <summary>
    /// 抖音广告管理节点（可能为 null：场景里没放 / 已被销毁）
    /// </summary>
    private static AdManager Douyin
    {
        get
        {
            var manager = AdManager.Instance;
            if (manager == null)
                Debug.LogWarning("[广告] 未找到 DouyinAdManager，广告调用被忽略");
            return manager;
        }
    }

    #region 广告展示

    /// <summary>
    /// 插屏广告（抖音插屏有 15s 起步 / 30s 间隔限制，由 TikTokPlatform 内部处理）
    /// </summary>
    public static void ShowInterstitial()
    {
        if (!ResourceManager.EnableAds)
            return;

        var manager = Douyin;
        if (manager == null)
            return;

        manager.ShowInterstitialAd();
    }

    /// <summary>
    /// 视频广告
    /// </summary>
    /// <param name="rewarded">true=激励视频（看完发奖）；false=插屏</param>
    /// <param name="completed">true=用户完整看完 / 播放成功</param>
    public static void ShowVideoAds(bool rewarded, Action<bool> completed = null)
    {
#if UNITY_EDITOR
        if (SimulateAdsInEditor)
        {
            Debug.Log("[广告] 编辑器模拟播放：" + (rewarded ? "激励视频" : "插屏") + "，直接回调成功");
            completed?.Invoke(true);
            return;
        }
#endif

        var manager = Douyin;
        if (manager == null)
        {
            completed?.Invoke(false);
            return;
        }

        if (!rewarded)
        {
            manager.ShowInterstitialAd();
            completed?.Invoke(true);
            return;
        }

        manager.ShowRewardedVideoAd(
            () => completed?.Invoke(true),
            error =>
            {
                Debug.LogWarning("[广告] 激励视频播放失败：" + error);
                completed?.Invoke(false);
            });
    }

    #endregion

    #region 可用性判断

    /// <summary>
    /// 抖音没有同步的「广告是否就绪」接口，只能判断通道是否存在
    /// </summary>
    public static bool IsVideoAvailable(bool rewarded = true)
    {
#if UNITY_EDITOR
        if (SimulateAdsInEditor)
            return true;
#endif
        return AdManager.Instance != null;
    }

    public static bool IsInterstitialAvailable()
    {
#if UNITY_EDITOR
        if (SimulateAdsInEditor)
            return true;
#endif
        return AdManager.Instance != null;
    }

    #endregion

    public enum VideoType
    {
        Skip,
        Full
    }
}


public partial class AdsManager
{
    private static int AdsPassLeftCount
    {
        get
        {
            if (!PlayerPrefs.HasKey(nameof(AdsPassLeftCount)))
            {
                SetForNextAds();
            }

            return PlayerPrefs.GetInt(nameof(AdsPassLeftCount));
        }
        set => PlayerPrefs.SetInt(nameof(AdsPassLeftCount), value);
    }


    public static void ShowOrPassAdsIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;

        if (AdsPassLeftCount <= 0)
        {
            ShowAdsIfPassedIfCan();
        }
        else
        {
            PassAdsIfCan();
        }
    }

    public static void ShowAdsIfPassedIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;
        if (AdsPassLeftCount <= 0)
        {

            ShowInterstitial();
            SetForNextAds();

        }
    }

    private static void SetForNextAds()
    {
        AdsPassLeftCount =
            UnityEngine.Random.Range(GameSettings.Default.AdsSettings.minAndMaxGameOversBetweenInterstitialAds.x,
                GameSettings.Default.AdsSettings.minAndMaxGameOversBetweenInterstitialAds.y + 1);
    }

    public static void PassAdsIfCan()
    {
        if (!ResourceManager.EnableAds)
            return;

        AdsPassLeftCount = Mathf.Max(AdsPassLeftCount - 1, 0);
    }
}
