"""04 — Analitik cədvəllər (4a, 4b, 4c).

İşə salmaq:  python scripts/04_analytics.py
Nəticə:      reports/pivot_city_month.csv, reports/analytics.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

from pipeline import (  # noqa: E402
    EXTREME_AMOUNT, REPORTS, SID, CleaningLog, city_month_revenue, clean_customers,
    clean_orders, days_between_first_two, load_customers_raw, load_orders_raw,
    merge_orders, revenue_base, top_month_city,
)

pd.set_option("display.width", 160)


def build() -> pd.DataFrame:
    log = CleaningLog()
    orders = clean_orders(load_orders_raw(), log)
    customers = clean_customers(load_customers_raw(), log)
    return merge_orders(orders, customers, log)


def summarise(mc: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    by_month = mc.groupby("month", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    by_city = mc.groupby("city", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    best = mc.sort_values("amount", ascending=False).head(1).iloc[0]
    return by_month, by_city, best


def main() -> None:
    merged = build()
    completed = merged[merged["status"] == "completed"]
    base = revenue_base(merged)                       # ekstremlər çıxarılır
    alt = revenue_base(merged, with_extreme=True)     # hamısı ilə

    print(f"tamamlanmış sifariş        : {len(completed):,} / {len(merged):,}")
    print(f"ekstrem sətir ({EXTREME_AMOUNT:,.0f}+ AZN): {int(merged['is_extreme'].sum())}, "
          f"gəlirin {completed.loc[completed['is_extreme'], 'amount'].sum() / completed['amount'].sum():.2%}-i")
    print(f"gəlir — ekstremlərlə       : {alt['amount'].sum():,.2f} AZN")
    print(f"gəlir — ekstremlər olmadan : {base['amount'].sum():,.2f} AZN  (baza hesabat)")

    # ---- 4(a) şəhər × ay pivot -------------------------------------------
    pivot = city_month_revenue(merged)
    pivot.to_csv(REPORTS / "pivot_city_month.csv", encoding="utf-8-sig")
    pivot_alt = city_month_revenue(merged, with_extreme=True)
    print("\n4(a) Şəhər × ay gəliri (AZN, completed, ekstremlər çıxarılaraq):")
    print(pivot.to_string())

    # ---- 4(b) 1-ci və 2-ci sifariş arası günlərin medianası --------------
    gaps = days_between_first_two(merged)
    print(f"\n4(b) 2+ tamamlanmış sifarişi olan müştəri: {len(gaps):,}")
    print(f"     mediana = {gaps.median():.1f} gün · orta = {gaps.mean():.1f} · maks = {gaps.max():.0f}")

    # ---- 4(c) ən çox gəlir gətirən ay və şəhər ---------------------------
    by_month, by_city, best = summarise(top_month_city(merged))
    by_month_alt, by_city_alt, best_alt = summarise(top_month_city(merged, with_extreme=True))
    print(f"\n4(c) [baza]   ay: {best['month']} · şəhər: {by_city.iloc[0]['city']} · "
          f"ay+şəhər: {best['month']}/{best['city']} — {best['amount']:,.2f} AZN")
    print(f"4(c) [hamısı] ay: {best_alt['month']} · şəhər: {by_city_alt.iloc[0]['city']} · "
          f"ay+şəhər: {best_alt['month']}/{best_alt['city']} — {best_alt['amount']:,.2f} AZN")

    write_report(merged, completed, pivot, pivot_alt, gaps, by_month, by_city, best,
                 by_month_alt, best_alt)


def write_report(merged, completed, pivot, pivot_alt, gaps, by_month, by_city, best,
                 by_month_alt, best_alt) -> None:
    city_tot = pivot.sum(axis=1).sort_values(ascending=False)
    extreme = completed[completed["is_extreme"]]
    text = f"""# Analitik cədvəllər — ID {SID}

Baza: `completed` sifarişlər. `is_extreme` ({EXTREME_AMOUNT:,.0f} AZN-dən böyük,
{len(extreme)} sətir) gəlir hesabatından çıxarılır — səbəb `DECISIONS.md` #3-də.

| Ssenari | Sifariş | Gəlir |
|---|---|---|
| `completed`, hamısı | {len(completed):,} | {completed['amount'].sum():,.2f} AZN |
| `completed`, ekstremlər çıxarılaraq (**baza**) | {len(completed) - len(extreme):,} | {pivot.values.sum():,.2f} AZN |

## 4(a) Şəhər × ay gəliri pivot (baza)

```
{pivot.to_string()}
```

Sətir cəmi: {', '.join(f'{k} — {v:,.0f} AZN' for k, v in city_tot.items())}

<details><summary>Eyni pivot, ekstrem məbləğlər daxil (müqayisə üçün)</summary>

```
{pivot_alt.to_string()}
```
</details>

## 4(b) Müştərinin 1-ci və 2-ci sifarişi arasındakı günlər

- Ən azı 2 tamamlanmış sifarişi olan müştəri: **{len(gaps):,}**
- **Mediana: {gaps.median():.1f} gün** · orta: {gaps.mean():.1f} gün · maksimum: {gaps.max():.0f} gün
- 25%-lik: {gaps.quantile(.25):.1f} gün · 75%-lik: {gaps.quantile(.75):.1f} gün

Hesablama: `groupby("customer_id").cumcount()+1` ilə sifariş nömrəsi verildi,
`order_no <= 2` süzgəcləndi, sonra tarix fərqi (`.dt.days`) götürüldü.

## 4(c) Gəlirin ən çox olduğu ay və şəhər

| Səviyyə | Dəyər | Gəlir |
|---|---|---|
| Ay | **{by_month.iloc[0]['month']}** | {by_month.iloc[0]['amount']:,.2f} AZN |
| Şəhər | **{by_city.iloc[0]['city']}** | {by_city.iloc[0]['amount']:,.2f} AZN |
| Ay + şəhər | **{best['month']} / {best['city']}** | {best['amount']:,.2f} AZN |

⚠️ Şəhərlər arasında fərq kiçikdir: birinci ({city_tot.index[0]}) ilə ikinci
({city_tot.index[1]}) arasında cəmi {city_tot.iloc[0] / city_tot.iloc[1] - 1:.1%} fərq var,
tipki hüceyrə isə ~{pivot.values.mean():,.0f} AZN-dir. Yəni generasiya təsadüfi olduğu üçün
"ən gəlirli" ay/şəhər davamlı tendensiya deyil, bir neçə böyük sifarişin nəticəsidir —
bunu hesabatda olduğu kimi qeyd etmək lazımdır.

### Ay üzrə (baza, azalan)

{by_month.to_string(index=False)}

### Şəhər üzrə (baza, azalan)

{by_city.to_string(index=False)}

## Həssaslıq: ekstrem məbləğlər daxil edilərsə

{len(extreme)} ekstrem sətir gəlirin
{extreme['amount'].sum() / completed['amount'].sum():.2%}-ini verir və mənzərəni tamamilə
dəyişir: ay **{by_month_alt.iloc[0]['month']}**, ay+şəhər **{best_alt['month']} / {best_alt['city']}**
({best_alt['amount']:,.2f} AZN). Bu, məhz {len(extreme)} sətrin 500x şişirdilmiş olmasının
sübutudur: 0.14% sətir 44% gəlir yarada bilməz. Ona görə baza hesabat ekstremlər
çıxarılaraq verilir, hər iki rəqəm isə hesabatda açıq göstərilir.
"""
    (REPORTS / "analytics.md").write_text(text, encoding="utf-8")
    print("\nreports/analytics.md və reports/pivot_city_month.csv yazıldı")


if __name__ == "__main__":
    main()
