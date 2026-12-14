"""02 — Təmizləmə: qaydaları tətbiq et, hər addımı cleaning_log.csv-ə yaz.

İşə salmaq:  python scripts/02_clean.py
Nəticə:      cleaning_log.csv (repo kökündə), data/clean/*.parquet,
             reports/quality_metrics.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

from pipeline import (  # noqa: E402
    CLEAN, EXTREME_AMOUNT, PERIOD_END, REPORTS, SID, UNKNOWN_CITY, CleaningLog,
    clean_customers, clean_orders, load_customers_raw, load_orders_raw,
    merge_orders, nfc, normalize_city,
)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)


def main() -> None:
    log = CleaningLog()
    orders_raw = load_orders_raw()
    customers_raw = load_customers_raw()
    start_rows = len(orders_raw)

    orders = clean_orders(orders_raw, log)
    customers = clean_customers(customers_raw, log)
    merged = merge_orders(orders, customers, log)

    CLEAN.mkdir(parents=True, exist_ok=True)
    orders.to_parquet(CLEAN / f"orders_clean_{SID}.parquet", index=False)
    merged.to_parquet(CLEAN / f"orders_merged_{SID}.parquet", index=False)
    customers.to_parquet(CLEAN / f"customers_clean_{SID}.parquet", index=False)

    journal = log.frame()
    journal.to_csv(ROOT / "cleaning_log.csv", index=False, encoding="utf-8-sig")

    print(journal.drop(columns=["səbəb"]).to_string(index=False))
    print("(hər addımın səbəbi: cleaning_log.csv -> 'səbəb' sütunu)")
    print(f"\nBaşlanğıc: {start_rows:,} sətir  ->  Son: {len(orders):,} sətir "
          f"({start_rows - len(orders):,} sətir atıldı)")
    print(f"cleaning_log.csv yazıldı ({len(journal)} addım)")

    (REPORTS / "quality_metrics.md").write_text(
        quality_report(orders_raw, customers_raw, orders, customers, merged),
        encoding="utf-8",
    )
    print("reports/quality_metrics.md yazıldı")


def quality_report(orders_raw, customers_raw, orders, customers, merged) -> str:
    """Altı keyfiyyət ölçüsü üzrə datadakı konkret problemlər və sayları."""
    amount_raw = pd.to_numeric(orders_raw["amount"], errors="coerce")
    q1, q3 = orders["amount"].quantile([0.25, 0.75])
    high = q3 + 1.5 * (q3 - q1)
    orphans = int((merged["city"] == UNKNOWN_CITY).sum())

    # ardıcıllıq: kanonik olmayan yazılışlar
    city_norm = normalize_city(customers_raw["city"])
    bad_city = int((city_norm.values != customers_raw["city"].map(lambda s: nfc(str(s)).strip()).values).sum())

    rows = [
        ("Tamlıq (completeness)", "customers.email boş",
         f"{int(customers_raw['email'].isna().sum())} / {len(customers_raw):,} sətir "
         f"({customers_raw['email'].isna().mean():.2%})", "Silinmədi, `email_missing` bayrağı verildi"),
        ("Tamlıq (completeness)", "orders.amount 'N/A' (gizli boşluq)",
         f"{int(amount_raw.isna().sum())} sətir", "Məbləğ bərpa olunmaz -> sətir silindi"),
        ("Unikallıq (uniqueness)", "orders.order_id təkrarı",
         f"{int(orders_raw['order_id'].duplicated().sum())} sətir", "İlk sətir saxlanıldı"),
        ("Unikallıq (uniqueness)", "customers.customer_id təkrarı",
         f"{int(customers_raw['customer_id'].duplicated().sum())} sətir",
         "Silindi (many_to_one merge-i pozurdu)"),
        ("Düzgünlük (validity)", "amount < 0",
         f"{int((amount_raw < 0).sum())} sətir", "Silindi: 'completed' sifarişdə mənfi məbləğ mümkün deyil"),
        ("Düzgünlük (validity)", "order_date dövr xaricində (2027)",
         f"{int((pd.to_datetime(orders_raw['order_date'], format='%d.%m.%Y') > PERIOD_END).sum())} sətir",
         "Silindi: dövr 2026-cı ildir"),
        ("Ardıcıllıq (consistency)", "customers.city kanonik olmayan yazılış",
         f"{bad_city} sətir, {customers_raw['city'].nunique()} fərqli dəyər -> 4 şəhər",
         "Xəritə ilə kanonik formaya gətirildi"),
        ("Ardıcıllıq (consistency)", "orders.status 'Completed' vs 'completed'",
         f"{int((orders_raw['status'] == 'Completed').sum())} sətir böyük hərflə",
         "Kiçik hərfə salındı"),
        ("Vaxtında olma (timeliness)", "order_date maksimum tarix",
         f"max = {pd.to_datetime(orders_raw['order_date'], format='%d.%m.%Y').max().date()}, "
         f"dövr sonu = {PERIOD_END.date()} → "
         f"{int((pd.to_datetime(orders_raw['order_date'], format='%d.%m.%Y') > PERIOD_END).sum())} sətir",
         "Gələcək tarixli sətirlər silindi (dublikat/boş məbləğlə üst-üstə düşənlər çıxılmaqla 115)"),
        ("Dəqiqlik (accuracy)", "amount IQR (1.5) sərhədindən yuxarı — statistik bayraq",
         f"{int(orders['is_outlier_iqr'].sum())} sətir ({orders['is_outlier_iqr'].mean():.1%}), "
         f"sərhəd {high:,.2f} AZN", "Silinmədi: loqnormal paylanmada IQR həssasdır"),
        ("Dəqiqlik (accuracy)", f"amount > {EXTREME_AMOUNT:,.0f} AZN — biznes qaydası",
         f"{int(orders['is_extreme'].sum())} sətir ({orders['is_extreme'].mean():.2%}), "
         f"medianın {EXTREME_AMOUNT / orders['amount'].median():.0f}x-i",
         "Silinmədi, `is_extreme` bayrağı verildi və gəlir bazasından çıxarıldı"),
        ("Bütövlük (referential)", "sifarişin müştərisi customers-də yoxdur",
         f"{orphans} sətir", f"LEFT JOIN saxlanıldı, city='{UNKNOWN_CITY}'"),
    ]

    out = ["# Altı keyfiyyət ölçüsü — fərdi data üzrə nəticələr", "",
           f"ID: {SID} · xam sətir: {len(orders_raw):,} · təmiz sətir: {len(orders):,}", "",
           "| Ölçü | Problem | Say | Qərar |", "|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in rows]
    out += ["", "## Yoxlama üsulları", "",
            "- Tamlıq: `isna().sum()`, `isna().mean()`",
            "- Unikallıq: `duplicated(subset=[...])`",
            "- Düzgünlük: mənfi məbləğ, dövr xarici tarix, telefon/email regex",
            "- Ardıcıllıq: `unique()` + NFC normalizasiyası (`unicodedata.normalize`)",
            "- Vaxtında olma: `order_date.max()` dövr sonu ilə müqayisə",
            "- Dəqiqlik: IQR sərhədləri (`q3 + 1.5*IQR`) və biznes məntiqi",
            "- Bütövlük: `merge(validate=..., indicator=True)` -> `left_only`",
            ""]
    return "\n".join(out)


if __name__ == "__main__":
    main()
