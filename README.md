# 日本麻將牌效率的線性代數模型

線性代數期末報告「日本麻將牌效率的線性代數模型：以向聽數與進張張數選擇打法」的程式碼。

把手牌、已見牌與剩餘牌表示成 34 維向量，用 34×55 的面子矩陣描述和牌型，
向聽數定義為手牌與和牌向量的最大重疊張數的函數，再由打出、摸進後的向聽數矩陣得到有效牌與進張張數。

## 檔案

| 檔案 | 內容 | 對應報告 |
| --- | --- | --- |
| `mahjong_shanten.py` | 核心程式：手牌向量、面子矩陣 A、向聽數、進張與打法排序 | 第3節 |
| `verify.py` | 與 mahjong 套件比對（100 手向聽數、10 手有效牌矩陣、空聽） | 4.1 |
| `cases.py` | 兩個案例與 lookahead 的輸出 | 4.2、4.3 |
| `extras.py` | A 的性質、和牌拆法、七對子比較、計時、非零位置圖 | 輔助 |

## 執行方式

```
pip install -r requirements.txt
python verify.py
python cases.py
python extras.py
```

`verify.py` 約需 20 到 30 秒。`mahjong` 套件只用於驗證，不參與主程式的計算。
`extras.py` 的圖使用繁體中文字型，沒有安裝時圖上的中文會顯示成方框，不影響其他輸出。

## 手牌寫法

數字後接花色字母：m 萬子、p 筒子、s 索子、z 字牌（1z 到 7z 依序是東南西北白發中），赤寶牌寫成 0，仍算 5。
例如 `1239m34456p789s55z`。

## 參考

- MahjongRepository, mahjong: https://pypi.org/project/mahjong/
