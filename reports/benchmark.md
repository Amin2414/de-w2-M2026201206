# pandas vs Polars — ID 2026201206

## Nəticələrin eyniliyi

| Yoxlama | Nəticə |
|---|---|
| Pivot ölçüsü | 5 şəhər × 12 ay = 60 xana |
| Maksimum xana fərqi | 0.000000 AZN |
| Ümumi gəlir (pandas) | 1,497,094.89 AZN |
| Ümumi gəlir (Polars) | 1,497,094.89 AZN |

Fərq yoxdur: eyni təmizləmə qaydaları, eyni sıra, eyni pivot.

## İcra müddətləri (3 ölçmənin ortası)

| Alət | Ölçmələr (san) | Orta (san) |
|---|---|---|
| pandas (eager, bütün pipeline) | 0.274, 0.265, 0.264 | **0.268** |
| Polars (lazy plan + `collect()`) | 0.063, 0.052, 0.063 | **0.059** |

Nisbət: **4.52x** — bu datada Polars daha sürətli.

## Nəticə

- Ölçmə bütün zənciri əhatə edir: faylın oxunması, təmizləmə, join, aqreqasiya, pivot.
- Polars `scan_*` + `collect()` modeli ilə planı əvvəl qurur, sonra optimallaşdırıb icra edir;
  `explain(optimized=True)` çıxışında predicate/projection pushdown görünür
  (`reports/polars_plan.txt`).
- Bu həcmdə (60 618 sətir / 2.2 MB) fərq kiçikdir, çünki data yaddaşa rahat sığır və
  pandas da vektorlaşdırılmış yolla işləyir. Polars-ın üstünlüyü 10-100 milyon sətirdə və
  çoxnüvəli icrada ortaya çıxır.
