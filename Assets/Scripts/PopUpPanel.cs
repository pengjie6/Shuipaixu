using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;


public class PopUpPanel : ShowHidable
{
    [SerializeField] private Text _titleTxt;
    [SerializeField] private Text _messageTxt;
    [SerializeField] private List<Button> _buttons = new List<Button>();
    [SerializeField] private GameObject _adIcon;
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
                    _buttons[i].GetComponentInChildren<Text>().text = value.Buttons[i].Title;
                }
            }

            var isAd = (value.Title ?? string.Empty).Contains("视频")
                       || (value.Title ?? string.Empty).Contains("广告")
                       || (value.Message ?? string.Empty).Contains("视频")
                       || (value.Message ?? string.Empty).Contains("广告");
            if (_adIcon != null)
                _adIcon.SetActive(isAd);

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
