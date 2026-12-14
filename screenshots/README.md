# screenshots/

Hər ekran görüntüsündə **`whoami`**, **`date`** və **tələbə ID-si** görünməlidir.
Windows-da `whoami; date` əvəzinə:

```powershell
whoami; Get-Date -Format "dd.MM.yyyy HH:mm"; echo "ID: M2026201206"
```

## Lazım olan görüntülər

| Fayl | Nə göstərilməlidir |
|---|---|
| `01_whoami_date_id.png` | `whoami` + `date` + ID (bütün digər görüntülərdə fon kimi görünür) |
| `02_profile_shape_info.png` | `01_profile.py` çıxışı: `shape`, `info()`, `isna().sum()` |
| `03_value_counts.png` | `status` və `city` üzrə `value_counts()` — 11 şəhər yazılışı görünür |
| `04_hidden_na.png` | `'N/A'` gizli boşluğunun sübutu (`keep_default_na=False` ilə 164 sətir) |
| `05_cleaning_log.png` | `02_clean.py` çıxışı: 61 562 → 60 618 və `cleaning_log.csv` |
| `06_cleaning_log_excel.png` | `cleaning_log.csv` Excel-də açılmış (Azərbaycan hərfləri düzgün) |
| `07_merge_indicator.png` | `03_merge.py`: 830 tapılmayan müştəri, `validate` xətası |
| `08_pivot.png` | `04_analytics.py`: şəhər × ay pivot |
| `09_median_days.png` | 4(b) mediana = 18 gün |
| `10_polars_benchmark.png` | `05_polars.py`: pandas 0.293 san vs Polars 0.058 san |
| `11_explain.png` | `lf.explain(optimized=True)` çıxışı |
| `12_git_log.png` | `git log --oneline` (≥6 commit) |

## Şifahi müdafiə üçün hazırlıq

Müəllim təmizləmə qaydalarından birini dəyişməyi istəyəcək. Hazır cavablar:

| Dəyişiklik | Yeni sətir sayı |
|---|---|
| Boş məbləği silmək yerinə medyanla doldurmaq | 60 618 + 162 = **60 780** |
| Mənfi məbləği saxlamaq | 60 618 + 311 = **60 929** |
| Dublikatları silməmək | 60 618 + 356 = **60 974** |
| 2027 tarixlərini saxlamaq | 60 618 + 115 = **60 733** |
| `inner join` (müştərisi tapılmayanları silmək) | 60 618 − 830 = **59 788** |
| Hamısını geri qaytarmaq (heç təmizləməmək) | **61 562** |
