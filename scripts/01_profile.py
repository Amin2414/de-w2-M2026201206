"""01 — Tanıma: faylları oxu, ölç, şübhəli yerləri ekrana çıxar.

İşə salmaq:  python scripts/01_profile.py
Nəticə:      reports/profile_M2026201206.txt  (ekranda da göstərilir)
"""
from __future__ import annotations

import io
import sys
from contextlib import redirect_stdout

import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))
sys.stdout.reconfigure(encoding="utf-8")

from pipeline import (  # noqa: E402
    CUSTOMERS_RAW, ORDERS_RAW, REPORTS, SID,
)

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 30)


def section(out: io.StringIO, title: str) -> None:
    out.write(f"\n{'=' * 78}\n{title}\n{'=' * 78}\n")


def main() -> None:
    out = io.StringIO()

    # Təbii oxuma: pandas tipləri özü təxmin edir (hesabatdaki info() məhz budur).
    # 'N/A' default na_values ilə NaN olur -> 164 boşluq; gizli mətni isə
    # aşağıda keep_default_na=False ilə ayrıca sayırıq.
    orders = pd.read_csv(ORDERS_RAW, encoding="utf-8")
    customers = pd.read_json(CUSTOMERS_RAW, lines=True)

    section(out, f"FƏRDİ DATA — ID {SID}")
    out.write(f"orders_{SID}.csv     : {orders.shape}\n")
    out.write(f"customers_{SID}.jsonl: {customers.shape}\n")

    section(out, "orders.info()")
    out.write(_info(orders))
    section(out, "customers.info()")
    out.write(_info(customers))

    section(out, "orders.isna().sum()")
    out.write(orders.isna().sum().to_string() + "\n")

    section(out, "customers.isna().sum()")
    out.write(customers.isna().sum().to_string() + "\n")

    section(out, "orders['status'].value_counts(dropna=False)")
    out.write(orders["status"].value_counts(dropna=False).to_string() + "\n")

    section(out, "customers['city'].value_counts(dropna=False)")
    out.write(customers["city"].value_counts(dropna=False).to_string() + "\n")

    section(out, "customers['phone'] — unikal formatlar (ilk 5)")
    out.write(customers["phone"].head(5).to_string() + "\n")

    section(out, "orders.sample(15, random_state=1)  # head() aldadır")
    out.write(orders.sample(15, random_state=1).to_string() + "\n")

    section(out, "ŞÜBHƏLİ MƏQAMLAR (ilk baxış)")
    hidden_na = pd.read_csv(ORDERS_RAW, encoding="utf-8", dtype=str,
                            keep_default_na=False)["amount"]
    n_hidden = int((hidden_na == "N/A").sum())
    findings = [
        f"1) amount sütununda {n_hidden} sətir 'N/A' mətnidir; pandas onu default na_values "
        f"siyahısı ilə səssizcə NaN-a çevirdi (isna().sum() = {int(orders['amount'].isna().sum())}). "
        f"Sütun rəqəm görünür, amma gizli boşluq var — keep_default_na=False ilə {n_hidden} 'N/A' görünür.",
        f"2) status sütununda 'Completed' ({int((orders['status'] == 'Completed').sum())} sətir) və "
        f"'completed' ({int((orders['status'] == 'completed').sum())} sətir) ayrı-ayrı dəyərlərdir — "
        f"eyni statusun iki yazılışı.",
        f"3) customers.city sütununda 4 şəhər üçün {customers['city'].nunique()} fərqli yazılış var "
        f"(BAKU, baki, ' Bakı ', GANJA, Gence, Sumgait, Lankaran) — ardıcıllıq pozuntusu.",
        f"4) order_id üzrə {int(orders['order_id'].duplicated().sum())} dublikat, "
        f"customer_id üzrə {int(customers['customer_id'].duplicated().sum())} dublikat sətir var.",
        f"5) order_date sütununda {int((orders['order_date'].str[-4:] == '2027').sum())} sətir 2027-ci ilə "
        f"aiddir (dövr 2026-cı ildir) — gələcək tarix.",
        f"6) amount-da {int((pd.to_numeric(orders['amount'], errors='coerce') < 0).sum())} mənfi dəyər var; "
        f"maksimum {pd.to_numeric(orders['amount'], errors='coerce').max():,.0f} AZN medianla "
        f"({pd.to_numeric(orders['amount'], errors='coerce').median():.2f} AZN) müqayisədə 500x böyükdür.",
    ]
    out.write("\n".join(findings) + "\n")

    text = out.getvalue()
    print(text)
    (REPORTS / f"profile_{SID}.txt").write_text(text, encoding="utf-8")


def _info(df: pd.DataFrame) -> str:
    buf = io.StringIO()
    with redirect_stdout(buf):
        df.info()
    return buf.getvalue()


if __name__ == "__main__":
    main()
