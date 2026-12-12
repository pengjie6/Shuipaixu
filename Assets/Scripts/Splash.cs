// /*
// Created by Darsan
// */

using System.Collections;
using MyGame;
using UnityEngine;

public class Splash : MonoBehaviour
{
    private IEnumerator Start()
    {
        // 隐私授权（GDPR Consent）面板已移除：
        // 抖音小游戏的隐私合规由平台侧统一弹窗处理，游戏内不再二次询问。
        yield return null;

        GameManager.LoadScene("MainMenu");
    }
}
