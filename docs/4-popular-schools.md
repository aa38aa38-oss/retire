# 附錄：網路上的退休流派

前三份文件以學術文獻為主，這份整理網路社群常見的說法。它們多半是部落格、媒體或暢銷書觀點，**不是學術定論**。除特別註明外，本頁來源都只讀過搜尋摘要（🟢），引用前請打開原文核對。

## 1. 流派一覽

| 流派 | 核心理論 | 主要弱點 | 來源 |
|---|---|---|---|
| **4% 法則／傳統 FIRE** | 存到年支出的 25 倍，每年領 4% | 原本為 30 年退休設計，提早退休要用更久 | [NerdWallet](https://www.nerdwallet.com/retirement/learn/financial-independence-retire-early) |
| **Lean／Fat FIRE** | 用極省或寬裕的生活水準提早退休 | 太省難持久，太寬裕要存很久 | [Bankrate](https://www.bankrate.com/retirement/different-types-of-fire-movement) |
| **Coast FIRE** | 早點存夠，之後不再投入，靠複利長大 | 非常依賴報酬率與支出假設 | [Kitces](https://www.kitces.com/blog/coast-fire-career-flexibility-retirement-savings-financial-advisor-ongoing-value/)、[Of Dollars and Data](https://ofdollarsanddata.com/coast-fire/) |
| **Barista FIRE** | 半退休，用兼職補足生活費 | 健康與工作機會不一定配合 | [Bankrate](https://www.bankrate.com/retirement/different-types-of-fire-movement) |
| **指數／總報酬派** | 買大盤，需要用錢時賣出一部分 | 大跌時仍要有紀律 | [清流君](https://www.sinotrade.com.tw/richclub/master/%E9%AB%98%E8%82%A1%E6%81%AFETF%E8%BF%B7%E6%80%9D-0050-vs-0056%E7%9A%8418%E5%B9%B4%E5%9B%9E%E6%B8%AC%E6%AF%94%E8%BC%83-%E9%80%80%E4%BC%91%E5%BE%8C%E5%8F%AA%E9%A0%98%E6%81%AF%E7%9C%9F%E7%9A%84%E6%AF%94%E8%BC%83%E5%AE%89%E5%85%A8%E5%97%8E--%E6%B8%85%E6%B5%81%E5%90%9B-6a96260494a7c30b34edaf57) |
| **高股息／存股派** | 只領息、不賣股，心理上踏實 | 配息不固定，總報酬可能落後 | [今周刊](https://www.businesstoday.com.tw/article/category/183013/post/202608250051/) |
| **正 2／生命週期槓桿** | 年輕時放大曝險，退休前逐步降低 | 大跌與盤整時損耗大，容易撐不住 | [方法介紹](https://vocus.cc/article/63f83571fd8978000144e53f)、[今周刊案例](https://www.businesstoday.com.tw/article/category/183012/post/202612140012/) |
| **水桶派** | 近年生活費放現金，其餘投資 | 回測多輸給單純再平衡，見[議題 2](2-after-retirement.md) ✅ | 同左 |
| **黃金／全天候派** | 股、債、黃金分散，減少大跌 | 高提領率多來自 1970 年後的美國回測 | [Portfolio Charts](https://portfoliocharts.com/portfolios/golden-butterfly-portfolio/)、[反方：ERN](https://earlyretirementnow.com/2026/07/27/risk-parity-swr-series-part-64/) |
| **Die With Zero** | 趁健康時花錢換體驗，不必留太多 | 壽命與醫療費難以預測 | [Kiplinger](https://www.kiplinger.com/retirement/retirement-planning/the-die-with-zero-rule-of-retirement)、[反方：ERN](https://earlyretirementnow.com/2023/10/06/how-useful-is-the-die-with-zero-retirement-approach-swr-series-part-60) |

各流派需要存多少，見[回測結果](5-backtest.md)。

## 2. Coast FIRE 怎麼算？

> **現在需要的金額 ＝ 退休時需要的金額 ÷（1＋實質報酬率）^ 距離退休的年數**

用[議題 3](3-when-to-retire.md) 的虛構人物示範：40 歲，想在 60 歲退休，屆時需要約 1,030 萬元（今日物價）。實質報酬率 3.6% 時，現在需要 1,030 ÷ 1.036^20 ≈ **508 萬元**。這個人只有 300 萬，所以還不能停止投入。

- 金額和報酬率都要用**扣除通膨後**的數字，不能混用名目報酬。
- 公式假設每年報酬固定，沒有算進波動。剛達標就停止投入，等於沒有緩衝。
- 達標後仍要工作支付生活費，所以它不等於退休。
- 比較穩健的用法是當**安全網**：達標後仍繼續投入，但失業或換低薪工作時，計畫不會立刻垮掉。

## 3. 三個常見爭論

### 領息還是賣股？

清流君回測從 2008 年起投入相同金額、領走相同現金，0050 最後的資產是 0056 的 2.78 倍。🟢 但起點、提領規則和股息是否再投入，都會改變差距。支持高股息的一方看重現金流穩定和不必賣股的安心感。

比較時應看**總報酬**，不是配息率。配息後股價會相應下降，配息並不是額外多出來的錢。

### 提早退休還能領 4% 嗎？

Early Retirement Now（2016）以 60 年退休期和當時約 27 的 CAPE 估計，提領率約要降到 **3.25%**。🟢 [原文](https://earlyretirementnow.com/2016/12/21/the-ultimate-guide-to-safe-withdrawal-rates-part-3-equity-valuation/) 這是美國資料，估值不同時要重算。願意在大跌時減少支出，起始提領率可以高一些。

### 哪一派適合我？

Pfau 與 Murguia 的 RISA 架構用兩個問題分類：偏好**有保證的收入**，還是靠市場長期成長？願意**鎖定承諾**，還是保留彈性？🟢 [Kitces](https://www.kitces.com/blog/risa-framework-retirement-income-planning-client-preferences-total-return-strategy-risk-tolerance/)、[Morningstar](https://www.morningstar.com/retirement/whats-your-retirement-income-style)

| 風格 | 對應做法 |
|---|---|
| 總報酬 | 分散投資組合，按規則提領 |
| 收入保障 | 用年金蓋住基本開銷 |
| 時間分段 | 水桶法 |
| 風險包裝 | 有保證給付的變額年金，加上投資組合 |

## 4. 怎麼用這些流派？

以下是我的判讀，不是文獻結論：

1. 流派可以混用，因為它們回答的問題不同：FIRE 談**存多少**，指數或高股息談**買什麼**，4% 或水桶談**怎麼領**，Die With Zero 談**怎麼花**。
2. 看到回測先問四件事：起點是哪一年、有沒有扣通膨、股息有沒有再投入、作者有沒有賣相關商品。
3. 大跌時撐得下去的方法，比回測最漂亮的方法重要。
