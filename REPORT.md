# REPORT.md — Çirkli datanın təmizlənməsi

| | |
|---|---|
| Ad, soyad | Amin İsmayılov |
| Tələbə ID | M2026201206 |
| Qrup | M656a2 |
| Data ID | `2026201206` (`python gen_w2.py 2026201206`) |
| Hesabat tarixi | 14.12.2026 |

---

## 1. Tanıma (10 dəq)

| Fayl | Ölçü |
|---|---|
| `orders_2026201206.csv` | **61 562 sətir × 5 sütun** (2.2 MB) |
| `customers_2026201206.jsonl` | **2 227 sətir × 4 sütun** (208 KB) |
| `orders` yaddaşda | 3.4 MB (`info()`, `memory_usage(deep=True)`) |

`orders.info()`: `order_id` və `customer_id` → `int64`, `order_date` və `status` → `str`,
`amount` → `float64` (61 398 non-null, **164 NaN**).

`isna().sum()`: `orders` → `amount` 164, qalan sütunlar 0.
`customers` → `email` 77, qalanlar 0.

`value_counts()`:
- `status` → `Completed` **15 590**, `completed` 15 346, `new` 15 343, `cancelled` 15 283.
- `city` (customers) → `Lənkəran` 280, `Sumqayıt` 280, `Sumgait` 274, `Lankaran` 269,
  `Gəncə` 200, `GANJA` 196, `Gence` 165, `Bakı` 143, `BAKU` 142, `baki` 139, `' Bakı '` 139.

### İlk baxışda gördüyüm şübhəli məqamlar

1. **`amount` sütununda gizli boşluq.** `isna().sum()` 164 göstərir, amma faylda sətir
   `'N/A'` mətnidir — pandas onu default `na_values` ilə səssizcə NaN-a çevirir.
   `keep_default_na=False` ilə oxuyanda 164 ədəd `'N/A'` görünür. Sübut:
   `reports/profile_2026201206.txt`.
2. **`status` iki fərqli yazılışda.** `Completed` (15 590) və `completed` (15 346) ayrı-ayrı
   dəyərlərdir; `value_counts()` onları bölür, `groupby` isə iki qrup yaradır.
3. **`city` sütununda 4 şəhər üçün 11 yazılış.** `BAKU`, `baki`, `' Bakı '` (boşluqlarla)
   eyni şəhərdir; `GANJA`/`Gence`, `Sumgait`, `Lankaran` da belə.
4. Əlavə: `order_id` üzrə 356 dublikat, `customer_id` üzrə 21 dublikat,
   `order_date`-də 118 sətir 2027-ci ildə, `amount`-da 312 mənfi dəyər və 223 915 AZN-lik
   maksimum (median 32.95 AZN-dir).

`head()` kifayət etməz — `df.sample(15, random_state=1)` ilə baxanda `'Completed'` və
`'N/A'` kimi sətirlər ortada aşkar görünür.

---

## 2. Təmizləmə jurnalı (35 dəq)

Tam jurnal: **`cleaning_log.csv`** (14 addım, `utf-8-sig`).

| # | Addım | Əvvəl | Sonra | Təsir |
|---|---|---|---|---|
| 1 | `amount` → `float64` (`errors="coerce"`) | 61 562 | 61 562 | 164 dəyər NaN |
| 2 | `order_date` → `datetime64` (`format="%d.%m.%Y"`) | 61 562 | 61 562 | 0 (hamısı uyğun) |
| 3 | `status` → kiçik hərf | 61 562 | 61 562 | 15 590 dəyər |
| 4 | `order_id` dublikatlarının silinməsi | 61 562 | 61 206 | −356 |
| 5 | mənfi `amount` silinməsi | 61 206 | 60 895 | −311 |
| 6 | boş `amount` silinməsi | 60 895 | 60 733 | −162 |
| 7 | gələcək tarixli sətirlər | 60 733 | 60 618 | −115 |
| 8 | IQR (1.5) bayrağı | 60 618 | 60 618 | 3 894 bayraq |
| 9 | ekstrem `amount > 10 000` bayrağı | 60 618 | 60 618 | 85 bayraq |
| 10 | `customers`: `customer_id` dublikatı | 2 227 | 2 206 | −21 |
| 11 | `city` → kanonik 4 şəhər | 2 206 | 2 206 | 1 310 dəyər |
| 12 | `phone` → `+994XXXXXXXXX` | 2 206 | 2 206 | 2 206 dəyər |
| 13 | `email` strip+lower, `email_missing` | 2 206 | 2 206 | 76 bayraq |
| 14 | LEFT JOIN (+`validate`, `indicator`) | 60 618 | 60 618 | 830 `Naməlum` |

### Sətir balansı: 61 562 → 60 618 (−944)

| Atılan qrup | Sətir | Səbəb | Qərar |
|---|---|---|---|
| `order_id` dublikatı | **356** | eyni sətir iki dəfə yazılıb (pipeline idempotent deyil) | ilk sətir saxlanıldı |
| mənfi məbləğ | **311** | `completed` sifarişdə mənfi məbləğ mümkün deyil; qaytarılma statusu yoxdur | silindi |
| boş məbləğ (`'N/A'`) | **162** | məbləğ bərpa olunmaz; doldurmaq 5 338 AZN uydurma gəlir yaradır | silindi |
| gələcək tarix (2027) | **115** | dövr 01.01.2026 – 31.12.2026 | silindi |
| **cəmi** | **944** | | |

Qeyd: 356 + 311 + 162 + 115 = 944 — hər sətirin səbəbi bilinir, "itən" sətir yoxdur.
(Xam saylar 312 / 164 / 118-dir; fərq əvvəlki addımlarda silinən dublikatlardır.)

### Altı keyfiyyət ölçüsü — problem var, sayı ilə

| Ölçü | Problem | Say |
|---|---|---|
| **Tamlıq** | `customers.email` boş | 77 / 2 227 (3.46%) |
| **Tamlıq** | `orders.amount = 'N/A'` | 164 |
| **Unikallıq** | `orders.order_id` təkrarı | 356 |
| **Unikallıq** | `customers.customer_id` təkrarı | 21 |
| **Düzgünlük** | `amount < 0` | 312 |
| **Düzgünlük** | `order_date > 2026-12-31` | 118 |
| **Ardıcıllıq** | `city` 11 yazılış → 4 şəhər | 1 185 sətir |
| **Ardıcıllıq** | `status` `Completed`/`completed` | 15 590 |
| **Vaxtında olma** | maksimum tarix 2027-03-15 (dövr sonu 2026-12-31) | 118 |
| **Dəqiqlik** | `amount` IQR sərhədindən yuxarı (113.34 AZN) | 3 894 (6.4%) |
| **Dəqiqlik** | `amount > 10 000 AZN` (medianın 303x-i) | 85 (0.14%) |

Hamısı tapıldı — "tapılmayan ölçü" yoxdur. **Dəqiqliyi** necə yoxladım: real mənbə
sistemi olmadığı üçün iki yolla — (a) IQR sərhədləri, (b) biznes qaydası
(`> 10 000 AZN`), və hər ikisinin bağlandığı sətirləri 4(c) nəticəsinin dəyişib-dəyişməməsi
ilə tutuşdurdum (bax §5). Ətraflı cədvəl: `reports/quality_metrics.md`.

---

## 3. Birləşdirmə (25 dəq)

- `orders.merge(customers, on="customer_id", how="left", validate="many_to_one",
  indicator=True)` → **60 618 → 60 618 sətir (+0)**; `validate` sətir şişməsini tutdu.
- **Müştərisi tapılmayan sifariş: 830** (`left_only`), yəni 1.37%.
  Bu sifarişlər `2207–2236` aralığında 30 fərqli `customer_id`-yə aiddir, customers
  cədvəlində isə maksimum ID **2206**-dır.
- Gəlirləri **78 161.02 AZN** = ümumi gəlirin **1.51%**-i.
- **Nə etdim:** sətirləri silmədim, `city = 'Naməlum'` verdim. Səbəb: məbləğ real puldur;
  silmək hesabatı səssizcə kiçildərdi, "Naməlum" isə pivotda açıq görünür və süzgəclənə bilər.
- **customers-də problem əvvəl həll olundu:** 21 dublikat sətir silinməsəydi
  `MergeError: Merge keys are not unique in right dataset` alınırdı. `validate` söndürülsəydi
  merge 61 185 sətir (+567) qaytarar və gəlir 5 178 156.48 AZN əvəzinə **5 275 077.38 AZN**
  (+96 920.90 AZN, +1.87%) görünərdi. Detallar: `reports/merge_check.md`.

---

## 4. Analitik cədvəllər (20 dəq)

### 4(a) Şəhər × ay gəliri (yalnız `completed`, AZN)

| Şəhər | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | Cəmi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bakı | 29 461 | 27 039 | 27 456 | 26 917 | 31 414 | 29 062 | 29 331 | 28 340 | 28 089 | 29 147 | 29 119 | 24 227 | 339 602 |
| Gəncə | 26 020 | 30 434 | 28 347 | 28 280 | 28 182 | 28 016 | 28 297 | 47 457 | 30 016 | 28 466 | 27 132 | 39 191 | 369 836 |
| Lənkəran | 28 504 | 27 042 | 46 917 | 26 895 | 28 655 | 27 500 | 37 196 | 35 044 | 36 761 | 37 189 | 34 408 | 27 335 | 393 446 |
| Naməlum | 825 | 2 202 | 1 462 | 1 709 | 10 734 | 1 717 | 1 121 | 1 380 | 2 127 | 2 271 | 1 700 | 1 399 | 28 648 |
| Sumqayıt | 35 037 | 30 722 | 29 802 | 29 647 | 31 825 | 37 134 | 30 859 | 31 003 | 29 479 | 25 775 | 26 184 | 28 096 | 365 562 |

Baza gəlir: **1 497 094.89 AZN**, 30 418 tamamlanmış sifariş (ekstremlər çıxarılaraq; §5).
Tam cədvəl: `reports/pivot_city_month.csv`.

### 4(b) 1-ci və 2-ci sifariş arasındakı günlərin medianası

**Mediana = 18 gün** (orta 26.4, maksimum 228, 25%-lik 11, 75%-lik 34).
Ən azı 2 tamamlanmış sifarişi olan müştəri: **2 236**.

### 4(c) Gəlirin ən çox olduğu ay və şəhər

| | Cavab | Gəlir |
|---|---|---|
| Ay | **2026-08** | 143 224.87 AZN |
| Şəhər | **Lənkəran** | 393 445.99 AZN |
| Ay + şəhər | **2026-08 / Gəncə** | 47 457.41 AZN |

**Diqqət:** fərqlər kiçikdir və davamlı tendensiya deyil — şəhərlər arasında fərq cəmi 6.4%,
aylar arasında 19%-dir, tipik pivot xanası isə ~25 000 AZN-dir. Data təsadüfi generasiya
olunduğu üçün "ən gəlirli" hüceyrələr bir neçə böyük sifarişin nəticəsidir, mövsümilik deyil.

---

## 5. Outlier-ləri silmiş, yoxsa saxlamışam? (əsaslandırma)

**Qərar: sətirləri silmədim — bayraqla saxladım, gəlir bazasından çıxardım.**

| Ssenari | Tamamlanmış | Gəlir | Ən gəlirli ay+şəhər |
|---|---|---|---|
| Hamısı daxil | 30 459 | 2 654 809.89 AZN | 2026-03 / Sumqayıt (266 901.73) |
| `is_extreme` çıxarılaraq (**baza**) | 30 418 | 1 497 094.89 AZN | 2026-08 / Gəncə (47 457.41) |

- 85 sətir (`> 10 000 AZN`) tamamlanmış gəlirin **43.61%-ini** (1 157 715 AZN) verir.
- Median 32.95 AZN, maksimum 223 915 AZN → **6 795x**; 1 000 AZN-dən böyük sətir cəmi 107-dir.
- 0.14% sətir 44% gəlir yaradırsa, bu paylanma deyil, **data xətasıdır** (500x artefakt).
- IQR (1.5) qaydası bu loqnormal datada sətirlərin **6.4%-ini** bayraqlayır (sərhəd 113 AZN) —
  buna görə IQR yalnız diaqnostik bayraq kimi saxlanıldı, silmə meyarı kimi işlədilmədi.

### Niyə iki rəqəm?

Çünki qərar nəticəni **tamamilə dəyişir** (mart/Sumqayıt ↔ avqust/Gəncə). Bir rəqəmi seçib
digərini gizlətmək manipulyasiya olardı; hər ikisi `reports/analytics.md`-də açıq göstərilib.
Baza kimi ekstremlər çıxarılmış ssenari seçildi, çünki 500x şişirdilmiş 85 sətir real
gəlir strukturu deyil.

---

## 6. pandas vs Polars (20 dəq)

Polars ilə təmizləmə + 4(a) **tamamilə lazy API** ilə yazıldı (`scan_csv`, `scan_ndjson`,
`join(validate="m:1")`, `group_by/agg`, sonra `collect()` + `pivot`).
`scripts/05_polars.py`.

**Nəticələr eynidir:**

| Yoxlama | Nəticə |
|---|---|
| Pivot ölçüsü | 5 × 12 xana |
| Maksimum xana fərqi | **0.000000 AZN** |
| Ümumi gəlir (hər iki alət) | 1 497 094.89 AZN |

**İcra müddətləri** (bütün zəncir: oxuma + təmizləmə + join + aqreqasiya + pivot, 3 ölçmənin ortası):

| Alət | Ölçmələr (san) | Orta |
|---|---|---|
| pandas (eager) | 0.138 · 0.135 · 0.141 | **0.138 san** |
| Polars (lazy + `collect()`) | 0.030 · 0.027 · 0.028 | **0.028 san** |

**Fərq: Polars təxminən 4.9x sürətlidir** (4.87x).

**Ölçmə qeydi:** rəqəmlər maşından və əməliyyat sisteminin fayl keşindən asılıdır.
Soyuq keşlə eyni skript pandas üçün 0.268 san, Polars üçün 0.059 san verirdi — mütləq
rəqəmlər dəyişir, **nisbət isə ~4.5–5x aralığında sabit qalır**. Ona görə yuxarıdaki
cədvəl son (isti keş) ölçmədir, `reports/benchmark.md` isə həmin ölçməni saxlayır. Səbəb: çoxnüvəli icra + Arrow yaddaş formatı;
`explain(optimized=True)` çıxışında optimallaşdırıcı 7 ayrı `FILTER` addımını **bir**
predikata birləşdirir, həmçinin projection pushdown edir (`simple π 2/2` — yalnız
lazım olan sütunlar oxunur). Çıxış: `reports/polars_plan.txt`, müqayisə: `reports/benchmark.md`.

**Nəticə:** bu həcmdə (60 618 sətir) fərq kiçikdir, çünki data yaddaşa rahat sığır;
Polars-ın üstünlüyü 10–100 milyon sətirdə və streaming rejimində kritik olur.

---

## 7. Maraqlı məsləhətlərdən nə sınadım

1. **`df.sample(15, random_state=1)`** — `head()` yalnız düzgün sətirləri göstərirdi; təsadüfi
   seçmədə `'Completed'` və yüksək məbləğlər dərhal göründü.
2. **`unicodedata.normalize("NFC", s)`** — `'Bakı'` və `' Bakı '` ekranda eyni görünür, baytları
   fərqlidir (`s.encode()` ilə yoxlanıldı: `b'Bak\xc4\xb1'` vs `b' Bak\xc4\xb1 '`). Şəhər
   xəritəsi NFC + `strip()` + `lower()` üzərində quruldu; bu olmadan 11 yazılış 4 şəhərə enməzdi.
3. **`lf.explain(optimized=True)`** — optimallaşdırıcının filtrləri birləşdirdiyini və
   sütun seçimini aşağı itələdiyini (projection pushdown) gördüm: `6.4` bölməsindəki sürət
   fərqinin bir hissəsi məhz budur.

**Öyrəndiyim bir cümlə:** çirkli datada ən bahalı səhv sətri silmək deyil, onu görməməkdir —
`head()` və `isna().sum()` "təmiz" görünən datada 44% gəliri gizlədə bilir.

---

## 8. Təkrar istehsal və sübut

```bash
python -m pip install -r requirements.txt
mkdir data && cd data && python ../scripts/gen_w2.py 2026201206 && cd ..
python scripts/01_profile.py
python scripts/02_clean.py
python scripts/03_merge.py
python scripts/04_analytics.py
python scripts/05_polars.py
```

- Ekran görüntüləri: `screenshots/` (hər birində `whoami`, `date` və ID görünür —
  siyahı `screenshots/README.md`-də).
- Git: ən azı 6 mənalı commit, hər təmizləmə addımı ayrıca commit (`git log --oneline`).
- Süni intellekt: `AI_USAGE.md`.
- Qərar jurnalı: `DECISIONS.md` (11 qərar, hər biri rədd edilən alternativlə).
