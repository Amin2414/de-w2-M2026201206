# de-w2-M2026201206

Python ilə Data Mühəndisliyi · AzTU · Magistratura · Həftə 2 fərdi tapşırıq:
**çirkli datanın təmizlənməsi, birləşdirilməsi və pandas / Polars ilə analizi.**

| | |
|---|---|
| Ad, soyad | Amin İsmayılov |
| Tələbə ID | M2026201206 |
| Qrup | M656a2 |
| Data ID (generator) | `2026201206` |
| Ölçmə tarixi | 14.12.2026 |

> **Qeyd.** `gen_w2.py` yalnız tam ədəd qəbul edir (`int(sys.argv[1])`), ona görə
> ID-nin **rəqəm hissəsi** verilir: `python gen_w2.py 2026201206`.
> Müəllim eyni ID ilə datanı yenidən yaradıb rəqəmləri yoxlaya bilər.

## Nəticə bir baxışda

| | |
|---|---|
| Xam sifariş sətri | 61 562 |
| Təmiz sifariş sətri | 60 618 (−944) |
| Xam müştəri sətri | 2 227 |
| Təmiz müştəri sətri | 2 206 (−21 dublikat) |
| Müştərisi tapılmayan sifariş | 830 (1.51% gəlir) |
| Tamamlanmış sifariş | 30 459 |
| Gəlir (baza, ekstremlər çıxarılaraq) | 1 497 094.89 AZN |
| 1-ci və 2-ci sifariş arası mediana | 18 gün |
| pandas / Polars | 0.138 san / 0.028 san → **Polars ~4.9x sürətli** |

## Struktur

```
.
├── cleaning_log.csv            # 14 addım: addım, əvvəl_sətir, sonra_sətir, təsir_edən_sətir, səbəb
├── DECISIONS.md                # qərar jurnalı (rədd edilən alternativlərlə)
├── REPORT.md                   # hesabat
├── AI_USAGE.md                 # süni intellektin harada istifadə olunduğu
├── requirements.txt
├── src/pipeline.py             # bütün təmizləmə qaydaları bir yerdə
├── scripts/
│   ├── gen_w2.py               # müəllimin generatoru (data yaratmaq üçün)
│   ├── 01_profile.py           # tanıma: shape, info, isna, value_counts, şübhəli məqamlar
│   ├── 02_clean.py             # təmizləmə + cleaning_log.csv + keyfiyyət ölçüləri
│   ├── 03_merge.py             # validate + indicator, dublikat təsiri
│   ├── 04_analytics.py         # 4(a) pivot, 4(b) mediana, 4(c) top ay/şəhər
│   ├── 05_polars.py            # Polars lazy API + benchmark + explain()
│   ├── proof_output.py         # ekran görüntüsü üçün qısa çıxışlar
│   └── capture_shots.ps1       # 12 ekran görüntüsünü avtomatik çəkir
├── reports/                    # skriptlərin yaratdığı hesabatlar
└── screenshots/                # 12 PNG: whoami + tarix + ID görünür
```

Xam data (`data/`) repozitoriyaya yüklənmir — `.gitignore`-dadır.

## İşə salma

```bash
python -m pip install -r requirements.txt

mkdir data
cd data && python ../scripts/gen_w2.py 2026201206 && cd ..

python scripts/01_profile.py     # reports/profile_2026201206.txt
python scripts/02_clean.py       # cleaning_log.csv + reports/quality_metrics.md
python scripts/03_merge.py       # reports/merge_check.md
python scripts/04_analytics.py   # reports/analytics.md + reports/pivot_city_month.csv
python scripts/05_polars.py      # reports/benchmark.md + reports/polars_plan.txt
```

Bütün skriptlər idempotentdir: eyni ID ilə təkrar işə salındıqda eyni rəqəmləri verir.

## Təmizləmə qaydaları (qısa)

1. `amount`: `'N/A'` → `NaN` (164 sətir), sütun `object` idi → `float64`.
2. `order_date`: `format="%d.%m.%Y"` ilə açıq parse.
3. `status`: `'Completed'` (15 590 sətir) → `completed`.
4. `order_id` dublikatı → 356 sətir silindi.
5. Mənfi məbləğ → 311 sətir silindi.
6. Boş məbləğ → 162 sətir silindi.
7. Dövr xarici tarix (2027) → 115 sətir silindi.
8. IQR bayrağı (3 894 sətir) — silinmir, yalnız statistik bayraq.
9. Ekstrem məbləğ `> 10 000 AZN` (85 sətir) — silinmir, gəlir hesabatından çıxarılır.
10. `customers`: 21 dublikat silindi, şəhər 4 kanonik ada, telefon `+994XXXXXXXXX`-ə salındı.

Ətraflı: `cleaning_log.csv`, `reports/quality_metrics.md`, `DECISIONS.md`.
