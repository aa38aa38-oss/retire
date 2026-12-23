"""買進方式、股債配置、再平衡方式的歷史回測（通用設定，不含任何人的個人資料）

用法：python3 sim/backtest_strategies.py ie_data.csv [gold.csv]
ie_data.csv：Robert Shiller 公開的 ie_data「Data」分頁另存的 CSV。
gold.csv：選用，月金價，欄位為 Date（YYYY-MM）與 Price。
報酬全部扣除通膨與基本費用；費用假設見 backtest_schools.py。
"""
import csv
import sys

import numpy as np

from backtest_schools import load, required

TRADE_COST = .001                       # 再平衡時每買或賣 1 元的成本
START = 242                             # 買進測試從 1891 年起，讓 CAPE 有十年可比較


def load_signals(path):
    """實質含息指數、CAPE、CPI；列的篩選條件與 load() 相同。"""
    rows = []
    for row in csv.reader(open(path, encoding="utf-8-sig")):
        try:
            vals = [float(row[i].replace(",", "")) for i in (0, 4, 6, 9, 18)]
        except (ValueError, IndexError):
            continue
        try:
            cape = float(row[12])
        except ValueError:
            cape = np.nan
        rows.append((vals[3], cape, vals[1]))
    return np.array(rows).T


def signals(index, cape):
    drawdown = index / np.maximum.accumulate(index) - 1
    average = np.full(len(index), np.nan)
    median = np.full(len(index), np.nan)
    for i in range(len(index)):
        if i >= 9:
            average[i] = index[i - 9:i + 1].mean()
        past = cape[:i + 1][~np.isnan(cape[:i + 1])]
        if len(past) >= 120:            # 只用當時已知的資料
            median[i] = np.median(past)
    return drawdown, index >= average, cape <= median


def accumulate(rule, months, sig, ret, index):
    """每月存 1 元，回傳各起點的期末資產。訊號一律延後一個月。"""
    drawdown, uptrend, cheap = sig
    first = np.arange(START, len(ret["stock"]) - months + 1)
    stock, cash = np.zeros(len(first)), np.zeros(len(first))
    for t in range(months):
        now, seen = first + t, first + t - 1
        if rule == "perfect":           # 事後諸葛：每年的 12 元都買在當年最低點
            low = index[(first + t // 12 * 12)[:, None] + np.arange(12)].argmin(1)
            stock = (stock + 12. * (low == t % 12)) * (1 + ret["stock"][now])
            continue
        cash = cash + 1
        buy = {"monthly": lambda: cash,
               "yearly": lambda: cash * (t % 12 == 11),
               "dip10": lambda: np.where(drawdown[seen] <= -.1, cash, 0),
               "dip20": lambda: np.where(drawdown[seen] <= -.2, cash, 0),
               "reserve": lambda: np.where(drawdown[seen] <= -.2, cash, np.minimum(.8, cash)),
               "cheap": lambda: np.where(cheap[seen], cash, 0),
               "trend": lambda: np.where(uptrend[seen], cash, -stock)}[rule]()
        stock = (stock + buy) * (1 + ret["stock"][now])
        cash = (cash - buy) * (1 + ret["cash"][now])
    return stock + cash


def lump_sum(spread, months, ret):
    """一筆錢分 spread 個月投入。"""
    first = np.arange(len(ret["stock"]) - months + 1)
    stock, cash = np.zeros(len(first)), np.ones(len(first))
    for t in range(months):
        buy = cash / (spread - t) if t < spread else 0 * cash
        stock = (stock + buy) * (1 + ret["stock"][first + t])
        cash = (cash - buy) * (1 + ret["cash"][first + t])
    return stock + cash


def portfolio(assets, weights, months, rule="yearly", start=0):
    """一次投入後持有；回傳實質年化、最大跌幅、每年調整次數、期末第一項資產比例。"""
    first, target = np.arange(start, len(assets[0]) - months + 1), np.array(weights)
    hold = np.tile(target, (len(first), 1))
    peak, worst, count = np.ones(len(first)), np.zeros(len(first)), np.zeros(len(first))
    every = dict(monthly=1, quarterly=3, yearly=12, fiveyear=60)
    for t in range(1, months + 1):
        hold = hold * np.stack([1 + a[first + t - 1] for a in assets], 1)
        wealth = hold.sum(1)
        gap = np.abs(hold / wealth[:, None] - target)
        if rule in every:
            act = np.full(len(first), t % every[rule] == 0)
        else:
            act = {"never": gap.max(1) > 9, "band5": gap.max(1) >= .05,
                   "yearly5": (gap.max(1) >= .05) & (t % 12 == 0)}[rule]
        after = wealth * (1 - gap.sum(1) * act * TRADE_COST)
        hold, wealth = np.where(act[:, None], after[:, None] * target, hold), after
        count += act
        peak = np.maximum(peak, wealth)
        worst = np.minimum(worst, wealth / peak - 1)
    return wealth ** (12 / months) - 1, worst, count / months * 12, hold[:, 0] / wealth


def timing(up, ret, years, since, cost):
    """10 個月均線：站上持股，跌破持現金。"""
    pick = years[:len(ret["stock"])] >= since
    on = np.concatenate([[False, False], up[1:-1]])[:len(pick)][pick]
    switch = np.concatenate([[0], np.abs(np.diff(on.astype(int)))])
    out = []
    for r in (np.where(on, ret["stock"][pick], ret["cash"][pick]) - switch * cost, ret["stock"][pick]):
        w = np.cumprod(1 + r)
        out += [w[-1] ** (12 / len(w)) - 1, (w / np.maximum.accumulate(w) - 1).min()]
    return out


if __name__ == "__main__":
    years, ret = load(sys.argv[1])
    index, cape, cpi = load_signals(sys.argv[1])
    sig = signals(index, cape)
    total, n = len(ret["stock"]), 240

    base = accumulate("monthly", n, sig, ret, index)
    span = np.arange(START, total - n + 1)[:, None] + np.arange(n)
    exact = np.cumprod((1 + ret["stock"][span])[:, ::-1], 1).sum(1)
    assert np.abs(base / exact - 1).max() < 1e-9     # 定期定額與年金終值公式相符
    for since in (1891, 1950, 1980):
        keep = years[START:START + len(base)] >= since
        print(f"\n每月存 1 元、20 年，{since} 年後的 {keep.sum()} 個起點：與定期定額相比")
        for rule in ("yearly", "reserve", "dip10", "dip20", "cheap", "trend", "perfect"):
            ratio = (accumulate(rule, n, sig, ret, index) / base)[keep]
            print(f"  {rule:8} 中位數 {np.median(ratio) - 1:+.1%}  勝率 {(ratio > 1.0001).mean():.0%}")
    late = years >= 1990
    print(f"1990 年後 CAPE 低於當時歷史中位數的月份：{sig[2][late].mean():.0%}")
    for cost in (0, .002, .005):
        print("均線 1950 年後，換手成本 {:.1%}：均線 {:.1%}／{:.0%}，持有 {:.1%}／{:.0%}".format(
            cost, *timing(sig[1], ret, years, 1950, cost)))

    whole = lump_sum(1, 120, ret)
    print("\n一筆錢，10 年後：與一次買進相比")
    for spread in (6, 12, 24):
        ratio = lump_sum(spread, 120, ret) / whole
        print(f"  分 {spread} 個月 中位數 {np.median(ratio) - 1:+.1%}  勝率 {(ratio > 1.0001).mean():.0%}")

    def report(name, assets, weights, months, rule="yearly", start=0):
        cagr, worst, count, share = portfolio(assets, weights, months, rule, start)
        print(f"  {name} 年化中位數 {np.median(cagr):.1%} 最差 {cagr.min():.1%} 最大跌幅 {worst.min():.0%}"
              f" 每年調整 {count.mean():.2f} 次 期末股票 {np.median(share):.0%}", end="")

    retire = np.arange(total - 360 + 1)[:, None] + np.arange(360)
    print("\n配置：一次投入 20 年；提領倍數為退休 30 年固定支出的歷史最壞")
    for s in (1, .9, .8, .6, .4, 0):
        report(f"股 {s:.0%}", [ret["stock"], ret["bond"]], [s, 1 - s], n)
        need = required(retire, ret, dict(stock=s, bond=1 - s), "fixed", 0.)
        print(f" 提領倍數 {need.max():.1f}")

    if len(sys.argv) > 2:
        price = {r["Date"]: float(r["Price"]) for r in csv.DictReader(open(sys.argv[2]))}
        gold = np.array([price.get(f"{1871 + i // 12}-{i % 12 + 1:02d}", np.nan) for i in range(len(cpi))])
        ret["gold"] = (1 + gold[1:] / gold[:-1] / (cpi[1:] / cpi[:-1]) - 1) * (1 - .004 / 12) - 1
        since = (1972 - 1871) * 12
        print("\n1972 年起，加入黃金")
        for name, mix in {"80/20": dict(stock=.8, bond=.2), "75/15/金10": dict(stock=.75, bond=.15, gold=.1),
                          "股債金現金各 25%": dict(stock=.25, bond=.25, gold=.25, cash=.25),
                          "黃金 100%": dict(gold=1.)}.items():
            report(name, [ret[k] for k in mix], list(mix.values()), n, start=since)
            print(f" 提領倍數 {required(retire[since:], ret, mix, 'fixed', 0.).max():.1f}")

    print("\n再平衡：一次投入 30 年")
    for s in (.8, .6):
        for rule in ("never", "monthly", "quarterly", "yearly", "fiveyear", "band5", "yearly5"):
            report(f"股 {s:.0%} {rule}", [ret["stock"], ret["bond"]], [s, 1 - s], 360, rule)
            print()
