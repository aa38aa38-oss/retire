"""找出各情境下，達到指定成功率的最早退休年齡。金額均為今日幣值。

範例人物為虛構；報酬率是假設，不是預測。未計稅、健保、國民年金與長照。
執行：python3 sim/retirement_age.py
"""
import numpy as np

AGE, START_WORK, END = 40, 25, 95
ASSETS, SAVE, SPEND = 300e4, 30e4, 45_000          # 投資資產、年投入、退休後月支出
WAGE, PENSION = 60_000, 60e4                       # 月薪、勞退專戶現值
LI_WAGE = 45_800                                   # 勞保平均月投保薪資
INFLATION = 0.018                                  # 離職後、請領前，勞保金額不隨物價調整
PENSION_RETURN = 0.02                              # 勞退實質報酬
MEAN, VOL = 0.036, 0.11                            # 股60債40 實質算術平均報酬、波動
Z = np.random.default_rng(1).standard_normal((20_000, END - AGE))


def labor_insurance(retire, claim):
    """請領當年的實質年領金額；提前或延後每年減增 4%，離職到請領之間被通膨侵蝕。"""
    years = retire - START_WORK
    monthly = max(LI_WAGE * years * .00775 + 3000, LI_WAGE * years * .0155)
    return monthly * 12 * (1 + .04 * (claim - 65)) / (1 + INFLATION) ** (claim - retire)


def success(retire, spend=SPEND, save=SAVE, li_cut=1.0, mean=MEAN, claim=None):
    """claim=None 表示離職後最早可領時就領（最早 60 歲）。"""
    claim = max(retire, 60, claim or 0)
    returns = np.exp(np.log(1 + mean) - VOL**2 / 2 + VOL * Z)
    annuity = labor_insurance(retire, claim) * li_cut
    pension, pension_age = PENSION, max(retire, 60)
    for age in range(AGE, pension_age):
        pension = pension * (1 + PENSION_RETURN) + (WAGE * 12 * .06 if age < retire else 0)
    wealth, ok = np.full(len(Z), ASSETS), np.ones(len(Z), bool)
    for t, age in enumerate(range(AGE, END)):
        if age == pension_age:
            wealth = wealth + pension
        if age < retire:
            wealth = wealth + save
        else:
            wealth = wealth - spend * 12 + (annuity if age >= claim else 0)
        ok &= wealth >= 0
        wealth = np.maximum(wealth, 0) * returns[:, t]
    return ok.mean()


SCENARIOS = {
    "基準（勞保全額）": {},
    "規劃基準：勞保 75 折": dict(li_cut=.75),
    "75 折，但等到 65 歲才領": dict(li_cut=.75, claim=65),
    "75 折＋月支出 4 萬": dict(li_cut=.75, spend=40_000),
    "75 折＋月支出 5 萬": dict(li_cut=.75, spend=50_000),
    "75 折＋年投入 42 萬": dict(li_cut=.75, save=42e4),
    "75 折＋年投入 18 萬": dict(li_cut=.75, save=18e4),
    "75 折＋報酬少 1 個百分點": dict(li_cut=.75, mean=MEAN - .01),
    "勞保完全領不到": dict(li_cut=0),
}

if __name__ == "__main__":
    print("情境 | 80% | 90% | 95%")
    for name, kw in SCENARIOS.items():
        probs = {age: success(age, **kw) for age in range(50, 71)}
        cells = [next((str(a) for a, p in probs.items() if p >= target), ">70") for target in (.8, .9, .95)]
        print(name, *cells, sep=" | ")
