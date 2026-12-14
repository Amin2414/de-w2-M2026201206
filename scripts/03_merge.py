"""03 — Birləşdirmə: validate + indicator, tapılmayan müştərilər, dublikat təsiri.

İşə salmaq:  python scripts/03_merge.py
Nəticə:      reports/merge_check.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

from pipeline import (  # noqa: E402
    REPORTS, SID, UNKNOWN_CITY, CleaningLog, clean_customers, clean_orders,
    load_customers_raw, load_orders_raw, merge_orders,
)


def main() -> None:
    log = CleaningLog()
    orders = clean_orders(load_orders_raw(), log)
    customers_dirty = load_customers_raw()
    customers = clean_customers(customers_dirty, log)

    print(f"orders (təmiz)      : {len(orders):,} sətir")
    print(f"customers (təmiz)   : {len(customers):,} sətir / "
          f"{customers['customer_id'].nunique():,} unikal ID")

    # --- 1) düzgün merge: validate many_to_one + indicator -----------------
    merged = merge_orders(orders, customers, log)
    left_only = int((merged["city"] == UNKNOWN_CITY).sum())
    orphan_ids = sorted(set(merged.loc[merged["city"] == UNKNOWN_CITY, "customer_id"]))
    orphan_revenue = merged.loc[merged["city"] == UNKNOWN_CITY, "amount"].sum()
    total_revenue = merged["amount"].sum()

    print(f"merge sonrası       : {len(merged):,} sətir (artım: {len(merged) - len(orders):+,})")
    print(f"müştərisi tapılmadı : {left_only:,} sifariş "
          f"({orphan_ids[0]}–{orphan_ids[-1]} aralığında {len(orphan_ids)} ID)")
    print(f"onların gəliri      : {orphan_revenue:,.2f} AZN "
          f"(ümumi gəlirin {orphan_revenue / total_revenue:.2%}-i)")

    # --- 2) təmizlənməmiş customers ilə nə olardı? ------------------------
    try:
        orders.merge(customers_dirty, on="customer_id", how="left",
                     validate="many_to_one")
        validate_msg = "XƏTA GÖZLƏNİRDİ, amma xəta çıxmadı"
    except pd.errors.MergeError as exc:
        validate_msg = str(exc).strip()

    naive = orders.merge(customers_dirty, on="customer_id", how="left")
    naive_revenue = naive["amount"].sum()
    print(f"\nvalidate olmadan    : {len(naive):,} sətir "
          f"(+{len(naive) - len(orders):,} şişmə), gəlir {naive_revenue:,.2f} AZN")
    print(f"validate xətası     : {validate_msg.splitlines()[0]}")

    # --- 3) hesabat --------------------------------------------------------
    text = f"""# Birləşdirmə yoxlaması — ID {SID}

## Addımlar

| Mərhələ | Sətir sayı |
|---|---|
| orders (təmiz) | {len(orders):,} |
| customers (təmiz) | {len(customers):,} |
| LEFT JOIN sonrası | {len(merged):,} |
| artım | {len(merged) - len(orders):+,} |

- `validate="many_to_one"` — hər sifariş ən çox bir müştəriyə bağlanır; sətir sayı artmadı.
- `indicator=True` — `left_only` = {left_only:,}.

## Tapılmayan müştərilər

- {left_only:,} sifarişin `customer_id`-si customers cədvəlində yoxdur
  ({orphan_ids[0]}–{orphan_ids[-1]} aralığında {len(orphan_ids)} fərqli ID;
  customers maksimum ID = {int(customers['customer_id'].max())}).
- Gəlirləri {orphan_revenue:,.2f} AZN, ümumi gəlirin {orphan_revenue / total_revenue:.2%}-i.
- **Qərar:** sətirlər silinmədi, `city='{UNKNOWN_CITY}'` verildi. Səbəb: məbləğ real
  puldur, silmək ümumi gəliri aşağı salardı; şəhər analizində isə bu sətirlər ayrıca
  sətirdə görünür və ya süzgəclənir.

## customers dublikatı gəlirə necə təsir edir? (maraqlı sual)

customers cədvəlində {len(customers_dirty) - len(customers):,} dublikat sətir silinməsəydi:

- `validate="many_to_one"` xəta verir: `{validate_msg.splitlines()[0]}`
- validate olmadan birləşdirmə {len(naive):,} sətir qaytarır
  (+{len(naive) - len(orders):,} sətir) və gəlir {naive_revenue:,.2f} AZN olur —
  düzgün {merged['amount'].sum():,.2f} AZN əvəzinə
  {naive_revenue - merged['amount'].sum():+,.2f} AZN şişmə.
- Nəticə: bir dublikat müştəri sətri həmin müştərinin bütün sifarişlərini ikiqat sayır.
"""
    (REPORTS / "merge_check.md").write_text(text, encoding="utf-8")
    print("\nreports/merge_check.md yazıldı")


if __name__ == "__main__":
    main()
