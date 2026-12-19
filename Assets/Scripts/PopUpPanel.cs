using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;


public class PopUpPanel : ShowHidable
{
    [SerializeField] private Text _titleTxt;
    [SerializeField] private Text _messageTxt;
    [SerializeField] private List<Button> _buttons = new List<Button>();
    private ViewModel _mViewModel;

    public ViewModel MViewModel
    {
        get { return _mViewModel; }
        set
        {
            if (_buttons.Count < value.Buttons.Length)
                throw new Exception("Too Many Buttons");

            _titleTxt.text = value.Title;
            _messageTxt.text = value.Message;

            for (var i = 0; i < _buttons.Count; i++)
            {
                _buttons[i].gameObject.SetActive(i < value.Buttons.Length);
                if (i < value.Buttons.Length)
                {
                    _buttons[i].onClick.RemoveAllListeners();
                    var j = i;
                    _buttons[i].onClick.AddListener(() => OnClickButton(value.Buttons[j].Callback));
                    var buttonText = _buttons[i].GetComponentInChildren<Text>(true);
                    buttonText.text = value.Buttons[i].Title;
                    buttonText.rectTransform.anchoredPosition = Vector2.zero;
                }
            }

            SetVideoAdIcon(false);
            _mViewModel = value;
        }
    }

    private void OnClickButton(Action action = null)
    {
        Hide();
        action?.Invoke();
    }

    public override void Show(bool animate = true, Action completed = null)
    {
        //SharedUIManager.Blur = true;
        base.Show(animate, completed);
    }

    public override void Hide(bool animate = true, Action completed = null)
    {
        //SharedUIManager.Blur = false;
        base.Hide(animate, completed);
    }

    public void ShowAsConfirmation(string title, string message, Action<bool> callback = null)
    {
        MViewModel = new ViewModel
        {
            Title = title,
            Message = message,
            Buttons = new[]
           {

                new ViewModel.Button
                {
                    Title = "暂不",
                    Callback = () =>
                    {
                        callback?.Invoke(false);
                    }
                },
                new ViewModel.Button
                {
                    Title = "好的",
                    Callback = () =>
                    {
                        callback?.Invoke(true);
                    }
                }
            }
        };
        Show();
    }

    /// <summary>
    /// 视频广告确认弹窗：确认按钮显示视频广告标识与“看视频”文案，避免用户误触
    /// </summary>
    public void ShowAsVideoAdConfirmation(string title, string message, Action<bool> callback = null)
    {
        MViewModel = new ViewModel
        {
            Title = title,
            Message = message,
            Buttons = new[]
           {
                new ViewModel.Button
                {
                    Title = "暂不",
                    Callback = () =>
                    {
                        callback?.Invoke(false);
                    }
                },
                new ViewModel.Button
                {
                    Title = "看视频",
                    Callback = () =>
                    {
                        callback?.Invoke(true);
                    }
                }
            }
        };
        SetVideoAdIcon(true);
        Show();
    }

    /// <summary>
    /// 切换第 2 个按钮（确认按钮）上的视频广告标识，并调整文字让图标与文字整体居中
    /// </summary>
    private void SetVideoAdIcon(bool show)
    {
        if (_buttons.Count < 2 || _buttons[1] == null)
            return;

        var icon = _buttons[1].transform.Find("AdIcon");
        if (icon != null)
            icon.gameObject.SetActive(show);

        var buttonText = _buttons[1].GetComponentInChildren<Text>(true);
        if (buttonText != null)
        {
            var rect = buttonText.rectTransform;
            rect.anchoredPosition = new Vector2(show ? 16f : 0f, rect.anchoredPosition.y);
        }
    }

    public void ShowAsInfo(string title, string message, Action onClose = null)
    {
        MViewModel = new ViewModel
        {
            Title = title,
            Message = message,
            Buttons = new[]
           {
                new ViewModel.Button
                {
                    Title = "确认",
                    Callback = () =>
                    {
                        onClose?.Invoke();
                    }
                },

            }
        };
        Show();
    }

    public struct ViewModel
    {
        public string Title { get; set; }
        public string Message { get; set; }
        public Button[] Buttons { get; set; }

        public struct Button
        {
            public string Title { get; set; }
            public Action Callback { get; set; }
        }
    }
}
