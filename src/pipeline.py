"""Həftə 2 fərdi tapşırıq — ortaq pandas emal modulu.

Bütün təmizləmə qaydaları bir yerdə saxlanılır ki, `scripts/` qovluğundaki
skriptlər (profil, təmizləmə, merge, analitika) eyni məntiqi işlətsin.
"""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- sabitlər
STUDENT_ID = "M2026201206"
SID = 2026201206  # gen_w2.py yalnız rəqəm qəbul edir -> ID-nin rəqəm hissəsi
PERIOD_END = pd.Timestamp("2026-12-31")  # datanın rəsmi dövrünün sonu

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
CLEAN = DATA / "clean"
ORDERS_RAW = DATA / f"orders_{SID}.csv"
CUSTOMERS_RAW = DATA / f"customers_{SID}.jsonl"

UNKNOWN_CITY = "Naməlum"

# 6.000 sifariş arasında 10.000 AZN-dən böyük sifariş 0.14%-dir; bu hədd
# medianın ~305 qatıdır, ona görə biznes qaydası kimi işlədilir (DECISIONS.md #3)
EXTREME_AMOUNT = 10_000.0

# 7 fərqli yazılış -> 4 kanonik şəhər (açarlar NFC + strip + lower sonrası)
CITY_MAP = {
    "bakı": "Bakı",
    "baku": "Bakı",
    "baki": "Bakı",
    "gəncə": "Gəncə",
    "gence": "Gəncə",
    "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt",
    "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran",
    "lankaran": "Lənkəran",
}

STATUS_MAP = {"completed": "completed", "new": "new", "cancelled": "cancelled"}


# ---------------------------------------------------------------- jurnal
@dataclass
class CleaningLog:
    """Hər təmizləmə addımını sətir sayı ilə qeyd edir."""

    rows: list[dict] = field(default_factory=list)

    def add(self, step: str, before: int, after: int, reason: str,
            affected: int | None = None) -> None:
        self.rows.append(
            {
                "addım": step,
                "əvvəl_sətir": before,
                "sonra_sətir": after,
                "təsir_edən_sətir": (before - after) if affected is None else affected,
                "səbəb": reason,
            }
        )

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            self.rows,
            columns=["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"],
        )


# ---------------------------------------------------------------- köməkçilər
def nfc(value: str) -> str:
    """Eyni görünən, fərqli baytlı hərfləri tək forma salır."""
    return unicodedata.normalize("NFC", value)


def normalize_city(series: pd.Series) -> pd.Series:
    key = series.dropna().map(lambda v: nfc(str(v)).strip().lower())
    mapped = key.map(CITY_MAP)
    # xəritədə olmayan dəyər varsa orijinalı (NFC + strip) saxlanılır
    return mapped.fillna(key).reindex(series.index)


def normalize_phone(series: pd.Series) -> pd.Series:
    """+994 50 6717911 / 050-2473180 / (055) 7500887 -> +994XXXXXXXXX"""
    digits = series.astype("string").str.replace(r"\D", "", regex=True)
    digits = digits.str[-9:]  # ölkə kodu və prefiksi at
    return "+994" + digits


def load_orders_raw() -> pd.DataFrame:
    # keep_default_na=False: 'N/A' kimi gizli boşluqlar mətn kimi qalsın,
    # gizlənmək yerinə sayıla bilsin
    return pd.read_csv(ORDERS_RAW, encoding="utf-8", keep_default_na=False, dtype=str)


def load_customers_raw() -> pd.DataFrame:
    return pd.read_json(CUSTOMERS_RAW, lines=True)


# ---------------------------------------------------------------- sifarişlər
def clean_orders(raw: pd.DataFrame, log: CleaningLog | None = None) -> pd.DataFrame:
    """Sifariş cədvəlini təmizləyir; hər addım jurnala yazılır."""
    df = raw.copy()
    before = len(df)

    # 1. məbləğ: "N/A" kimi gizli boşluqlar rəqəmə çevrilmir, NaN olur
    numeric = pd.to_numeric(df["amount"], errors="coerce")
    bad_amount = int(numeric.isna().sum() - df["amount"].isna().sum())
    df["amount"] = numeric
    if log:
        log.add(
            "1. amount -> float64 (errors='coerce')",
            before, len(df),
            "'N/A' mətn dəyərləri NaN-a çevrildi; sütun object idi",
            affected=max(bad_amount, 0),
        )

    # 2. tarix: açıq format, gün-əvvəl (03/04/2026 qarışıqlığının qarşısı)
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d.%m.%Y", errors="coerce")
    if log:
        log.add(
            "2. order_date -> datetime64 (format='%d.%m.%Y')",
            len(df), len(df),
            "tarix mətn kimi oxunurdu; format açıq göstərildi",
            affected=int(df["order_date"].isna().sum()),
        )

    # 3. status: böyük/kiçik hərf fərqi
    df["status"] = df["status"].astype("string").str.strip().str.lower()
    bad_status = int((raw["status"].astype("string").str.strip().str.lower()
                      != raw["status"].astype("string")).sum())
    if log:
        log.add(
            "3. status -> kiçik hərf",
            len(df), len(df),
            "'Completed' və 'completed' eyni statusun iki yazılışı idi",
            affected=bad_status,
        )

    # 4. order_id üzrə dublikat (eyni sətir iki dəfə yüklənib)
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    if log:
        log.add("4. order_id dublikatlarının silinməsi", before, len(df),
                "eyni sifariş iki dəfə yazılıb (pipeline idempotent deyil)")

    # 5. mənfi məbləğ — qaytarılma kimi işarələnməyib, düzgünlük pozuntusudur
    before = len(df)
    df = df[~(df["amount"] < 0)]
    if log:
        log.add("5. mənfi amount sətirlərinin silinməsi", before, len(df),
                "mənfi məbləğ statusu 'completed' olan sifarişdə mümkün deyil")

    # 6. boş məbləğ — doldurmaq gəliri uydurmaq olardı
    before = len(df)
    df = df[df["amount"].notna()]
    if log:
        log.add("6. boş amount sətirlərinin silinməsi", before, len(df),
                "'N/A' məbləğ sonradan bərpa oluna bilməz, medyanla doldurmaq uydurma olar")

    # 7. dövr xaricində tarix (gələcək tarix)
    before = len(df)
    df = df[df["order_date"].notna() & (df["order_date"] <= PERIOD_END)]
    if log:
        log.add("7. gələcək tarixli sətirlərin silinməsi", before, len(df),
                f"order_date {PERIOD_END.date()} tarixindən sonradır (2027 sətirləri)")

    # 8. outlier: IQR yalnız statistik bayraq kimi hesablanır (loqnormal data)
    q1, q3 = df["amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["is_outlier_iqr"] = (df["amount"] < low) | (df["amount"] > high)
    if log:
        log.add("8. IQR (1.5) bayrağı — sətir silinmir", len(df), len(df),
                f"loqnormal paylanmada həssasdır: sərhəd {high:,.0f} AZN, "
                f"sətirlərin {(df['is_outlier_iqr']).mean():.1%}-i bayraqlanır",
                affected=int(df["is_outlier_iqr"].sum()))

    # 9. ekstrem məbləğ: biznes qaydası ilə aşkar data xətası
    df["is_extreme"] = df["amount"] > EXTREME_AMOUNT
    if log:
        log.add("9. ekstrem amount bayrağı (biznes qaydası)", len(df), len(df),
                f"{EXTREME_AMOUNT:,.0f} AZN-dən böyük {int(df['is_extreme'].sum())} sətir — "
                f"medianın {EXTREME_AMOUNT / df['amount'].median():.0f}x-i; gəlir hesabatından çıxarılır",
                affected=int(df["is_extreme"].sum()))

    df["customer_id"] = df["customer_id"].astype("int64")
    df["order_id"] = df["order_id"].astype("int64")
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- müştərilər
def clean_customers(raw: pd.DataFrame, log: CleaningLog | None = None) -> pd.DataFrame:
    df = raw.copy()

    before = len(df)
    df = df.drop_duplicates(subset=["customer_id"], keep="first")
    if log:
        log.add("10. customers: customer_id dublikatlarının silinməsi", before, len(df),
                "təkrar yükləmə; many_to_one merge-i pozurdu")

    before_city = df["city"].astype("string")
    df["city"] = normalize_city(df["city"]).astype("string")
    changed_city = int((before_city != df["city"]).sum())
    if log:
        log.add("11. city -> kanonik 4 şəhər", len(df), len(df),
                "BAKU/baki/' Bakı ' və GANJA/Gence eyni şəhərdir (ardıcıllıq)",
                affected=changed_city)

    before_phone = df["phone"].astype("string")
    df["phone"] = normalize_phone(df["phone"]).astype("string")
    changed_phone = int((before_phone != df["phone"]).sum())
    if log:
        log.add("12. phone -> +994XXXXXXXXX", len(df), len(df),
                "üç fərqli format ('+994 50 ', '050-', '(055) ') bir formaya salındı",
                affected=changed_phone)

    df["email"] = df["email"].astype("string").str.strip().str.lower()
    df["email_missing"] = df["email"].isna()
    if log:
        log.add("13. email: strip + lower, email_missing bayrağı", len(df), len(df),
                "boş e-poçt silinmir, bayraqla işarələnir (4% boşluq)",
                affected=int(df["email_missing"].sum()))

    df["customer_id"] = df["customer_id"].astype("int64")
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- merge
def merge_orders(orders: pd.DataFrame, customers: pd.DataFrame,
                 log: CleaningLog | None = None) -> pd.DataFrame:
    """validate + indicator: sətir sayı artmır, tapılmayan müştəri görünür."""
    before = len(orders)
    merged = orders.merge(
        customers[["customer_id", "city", "phone", "email", "email_missing"]],
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    orphans = int((merged["_merge"] == "left_only").sum())
    merged["city"] = merged["city"].fillna(UNKNOWN_CITY).astype("string")
    if log:
        log.add("14. orders LEFT JOIN customers (validate, indicator)",
                before, len(merged),
                f"{orphans} sifarişin müştərisi tapılmadı -> city='{UNKNOWN_CITY}'",
                affected=orphans)
    return merged.drop(columns="_merge")


# ---------------------------------------------------------------- analitika
def revenue_base(merged: pd.DataFrame, with_extreme: bool = False) -> pd.DataFrame:
    """Gəlir analitikası üçün baza: yalnız `completed` (+ ekstremlər çıxarılır)."""
    base = merged[merged["status"] == "completed"]
    if not with_extreme:
        base = base[~base["is_extreme"]]
    return base.assign(month=base["order_date"].dt.to_period("M").astype("string"))


def city_month_revenue(merged: pd.DataFrame, with_extreme: bool = False) -> pd.DataFrame:
    """4(a): yalnız tamamlanmış sifarişlər üzrə şəhər × ay gəliri."""
    base = revenue_base(merged, with_extreme)
    return base.pivot_table(
        index="city", columns="month", values="amount", aggfunc="sum", fill_value=0
    ).round(2)


def days_between_first_two(merged: pd.DataFrame) -> pd.Series:
    """4(b): müştərinin 1-ci və 2-ci sifarişi arasındaki günlər."""
    completed = (merged.loc[merged["status"] == "completed"]
                 .sort_values(["customer_id", "order_date"]))
    completed = completed.assign(order_no=completed.groupby("customer_id").cumcount() + 1)
    first_two = completed[completed["order_no"] <= 2]
    gaps = (first_two.groupby("customer_id")
            .filter(lambda g: len(g) == 2)
            .groupby("customer_id")["order_date"]
            .agg(lambda d: (d.max() - d.min()).days))
    return gaps


def top_month_city(merged: pd.DataFrame, with_extreme: bool = False) -> pd.DataFrame:
    """4(c): gəlirin ən çox olduğu ay və şəhər."""
    base = revenue_base(merged, with_extreme)
    return base.groupby(["month", "city"], observed=True)["amount"].sum().reset_index()
