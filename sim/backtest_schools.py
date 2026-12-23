"""各退休流派需要準備年支出的幾倍？（通用設定，不含任何人的個人資料）

用法：python3 sim/backtest_schools.py ie_data.csv
ie_data.csv 是 Robert Shiller 公開的 ie_data 試算表中「Data」分頁另存的 CSV。
金額單位為「年支出」，全部扣除通膨，不計任何年金。
"""
import csv
import sys

import numpy as np

COST = dict(stock=.005, bond=.002, cash=.001, lev=.01)   # 每年費用與稅的假設
HAIRCUT = .02                                            # 保守情境：股票每年少賺
PATHS, BLOCK = 3000, 60                                  # 重抽樣路徑數、區塊長度（月）


def load(path):
    def num(row, i):
        return float(row[i].replace(",", "").strip())

    rows = []
    for row in csv.reader(open(path, encoding="utf-8-sig")):
        try:                      # 欄位：日期、CPI、GS10、實質總報酬指數、實質債券指數
            rows.append([num(row, i) for i in (0, 4, 6, 9, 18)])
        except (ValueError, IndexError):
            continue
    date, cpi, gs10, stock, bond = np.array(rows).T
    infl = cpi[1:] / cpi[:-1]
    rs = stock[1:] / stock[:-1] - 1
    borrow = (1 + gs10[:-1] / 1200) / infl - 1           # 槓桿成本以十年期公債近似
    raw = dict(stock=rs, bond=bond[1:] / bond[:-1] - 1,
               cash=(1 + np.maximum(gs10[:-1] - 1, 0) / 1200) / infl - 1,
               lev=np.maximum(2 * rs - borrow, -.99))
    return date.astype(int), {k: (1 + r) * (1 - COST[k] / 12) - 1 for k, r in raw.items()}


def survives(start, idx, returns, weights, rule, haircut):
    """每條路徑的錢是否撐到最後；彈性規則的支出不得低於起始的一半。"""
    wealth, spend, lowest = start.copy(), np.ones(len(start)), np.ones(len(start))
    alive = np.ones(len(start), bool)
    names, target = list(weights), np.array(list(weights.values()))
    drag = np.array([{"stock": 1, "lev": 2}.get(k, 0) * haircut / 12 for k in names])
    years = idx.shape[1] // 12
    if rule == "bucket":
        cash = np.minimum(3., start / 2)
        stock, level, high = start - cash, np.ones(len(start)), np.ones(len(start))
    for t in range(idx.shape[1]):
        year = t // 12
        if rule == "flex":
            spend = np.where(wealth < .8 * start, .7, 1.)
        elif rule == "front":
            spend = np.full(len(start), 1.2 if year < 15 else .8)
        elif rule == "guardrail" and t and t % 12 == 0:
            ratio = spend / np.maximum(wealth, 1e-9) * start
            spend = np.where((ratio > 1.2) & (year < years - 15), spend * .9,
                             np.where(ratio < .8, np.minimum(spend * 1.1, 1.5), spend))
        lowest = np.minimum(lowest, spend)
        if rule == "bucket":
            from_cash = np.where(level < .9 * high, np.minimum(cash, spend / 12), 0)
            cash, stock = cash - from_cash, stock - (spend / 12 - from_cash)
            if t % 12 == 0:       # 股市未大跌時才補滿現金桶
                refill = np.where(level < .9 * high, 0,
                                  np.clip(3 - cash, 0, np.maximum(stock, 0) * .2))
                cash, stock = cash + refill, stock - refill
            alive &= cash + stock > 0
            cash, stock = np.maximum(cash + np.minimum(stock, 0), 0), np.maximum(stock, 0)
            growth = (1 + returns["stock"][idx[:, t]]) * (1 - haircut / 12)
            stock, level = stock * growth, level * growth
            high, cash = np.maximum(high, level), cash * (1 + returns["cash"][idx[:, t]])
            continue
        wealth = wealth - spend / 12
        alive &= wealth > 0
        if t % 12 == 0:
            mix = np.tile(target, (len(start), 1))
        parts = np.maximum(wealth, 0)[:, None] * mix
        for k, name in enumerate(names):
            parts[:, k] *= (1 + returns[name][idx[:, t]]) * (1 - drag[k])
        wealth = parts.sum(1)
        mix = parts / np.maximum(wealth, 1e-9)[:, None]
    return alive & (lowest >= .5)


def required(idx, *args):
    """對每條路徑二分搜尋最低起始資產。"""
    low, high = np.full(len(idx), 2.), np.full(len(idx), 400.)
    for _ in range(14):
        mid = np.sqrt(low * high)
        ok = survives(mid, idx, *args)
        high, low = np.where(ok, mid, high), np.where(ok, low, mid)
    return high


SCHOOLS = {
    "指數 80/20＋彈性減支": (dict(stock=.8, bond=.2), "flex"),
    "前多後少（Die With Zero）": (dict(stock=.8, bond=.2), "front"),
    "4% 法則，股 60 債 40": (dict(stock=.6, bond=.4), "fixed"),
    "指數 80/20，固定支出": (dict(stock=.8, bond=.2), "fixed"),
    "護欄法 80/20": (dict(stock=.8, bond=.2), "guardrail"),
    "水桶：3 年現金＋股票": (dict(stock=1.), "bucket"),
    "正 2 一半＋現金一半": (dict(lev=.5, cash=.5), "fixed"),
    "S&P 500 全股票": (dict(stock=1.), "fixed"),
    "100% 正 2": (dict(lev=1.), "fixed"),
}

if __name__ == "__main__":
    dates, returns = load(sys.argv[1])
    total = len(returns["stock"])
    # 驗證：全股票固定支出的必要本金，等於支出以報酬折現的現值
    for years in (30, 40):
        n = years * 12
        hist = np.arange(total - n + 1)[:, None] + np.arange(n)
        rng = np.random.default_rng(3)
        first = rng.integers(0, total - BLOCK, (PATHS, n // BLOCK))
        boot = (first[:, :, None] + np.arange(BLOCK)).reshape(PATHS, n)
        exact = (1 + (1 / np.cumprod(1 + returns["stock"][hist], 1))[:, :-1].sum(1)) / 12
        check = required(hist, returns, dict(stock=1.), "fixed", 0.)
        assert np.abs(check / exact - 1).max() < 1e-3
        print(f"\n退休 {years} 年，{len(hist)} 個起點（{dates[0]}–{dates[len(hist) - 1]}）")
        print("流派 | 歷史中位數 | 歷史最壞 | 最壞起點 | 保守 90%")
        for name, (weights, rule) in SCHOOLS.items():
            h = required(hist, returns, weights, rule, 0.)
            b = required(boot, returns, weights, rule, HAIRCUT)
            print(f"{name} | {np.median(h):.1f} | {h.max():.1f} | {dates[h.argmax()]} | {np.percentile(b, 90):.1f}")
