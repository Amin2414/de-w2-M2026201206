"""Sübut (ekran görüntüsü) üçün qısa çıxışlar.

Bu skript təqdimat/sübut üçün nəzərdə tutulub: hər çağırış bir konkret nəticəni
kompakt şəkildə çap edir ki, ekran görüntüsünə sığsın.

    python scripts/proof_output.py value_counts
    python scripts/proof_output.py hidden_na
    python scripts/proof_output.py pivot
    python scripts/proof_output.py median
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

from pipeline import (  # noqa: E402
    CUSTOMERS_RAW, ORDERS_RAW, SID, CleaningLog, city_month_revenue,
    clean_customers, clean_orders, days_between_first_two, load_customers_raw,
    load_orders_raw, merge_orders,
)


def build():
    log = CleaningLog()
    orders = clean_orders(load_orders_raw(), log)
    customers = clean_customers(load_customers_raw(), log)
    return orders, customers, merge_orders(orders, customers, log)


def value_counts() -> None:
    customers = load_customers_raw()
    orders = load_orders_raw()
    print("orders['status'].value_counts()")
    print(orders["status"].value_counts().to_string())
    print("\ncustomers['city'].value_counts()   # 4 şəhər, 11 yazılış")
    print(customers["city"].value_counts().to_string())
    print(f"\nunikal yazılış: {customers['city'].nunique()}  ->  kanonik şəhər: 4")


def hidden_na() -> None:
    default = load_orders_raw  # noqa: F841  (istinad üçün)
    with_na = pd.read_csv(ORDERS_RAW, encoding="utf-8")
    literal = pd.read_csv(ORDERS_RAW, encoding="utf-8", keep_default_na=False, dtype=str)
    print("pandas default oxuma (na_values 'N/A'-nı udur):")
    print(f"  amount dtype = {with_na['amount'].dtype}, isna().sum() = {int(with_na['amount'].isna().sum())}")
    print("\nkeep_default_na=False ilə oxuma:")
    print(f"  amount dtype = {literal['amount'].dtype}, 'N/A' sayı = {int((literal['amount'] == 'N/A').sum())}")
    print("\n-> gizli boşluq: 164 sətir 'N/A' mətnidir, NaN kimi gizlədilib")


def pivot() -> None:
    orders, customers, merged = build()
    wide = city_month_revenue(merged)
    print(f"tamamlanmış sifariş: {int((merged['status'] == 'completed').sum()):,} · "
          f"baza gəlir: {wide.values.sum():,.2f} AZN")
    print("\n4(a) Şəhər × ay gəliri — köçürülmüş görünüş (AZN):\n")
    print(wide.T.round(0).astype("int64").to_string())
    print(f"\nən gəlirli ay+şəhər: {wide.stack().idxmax()[1]} / {wide.stack().idxmax()[0]} — "
          f"{wide.stack().max():,.2f} AZN")


def median() -> None:
    _orders, _customers, merged = build()
    gaps = days_between_first_two(merged)
    print("4(b) Müştərinin 1-ci və 2-ci tamamlanmış sifarişi arasındaki günlər\n")
    print(f"  müştəri sayı (>=2 sifariş) : {len(gaps):,}")
    print(f"  mediana                    : {gaps.median():.1f} gün")
    print(f"  orta                       : {gaps.mean():.1f} gün")
    print(f"  25%-lik / 75%-lik          : {gaps.quantile(.25):.0f} / {gaps.quantile(.75):.0f} gün")
    print(f"  maksimum                   : {gaps.max():.0f} gün")
    print("\n  paylanma (gün aralığı üzrə müştəri sayı):")
    bins = pd.cut(gaps, bins=[0, 7, 14, 21, 30, 60, 120, 400],
                  labels=["0-7", "8-14", "15-21", "22-30", "31-60", "61-120", "120+"])
    for label, count in bins.value_counts().sort_index().items():
        print(f"    {str(label):>6} : {'#' * max(1, count // 40)} {count}")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "value_counts"
    {"value_counts": value_counts, "hidden_na": hidden_na,
     "pivot": pivot, "median": median}[command]()
