# screenshots/

12 ekran görüntüsü — real Windows Terminal pəncərələrindən avtomatik çəkilib.
Hər görüntüdə `whoami`, tarix və **ID M2026201206** görünür (yuxarıda və aşağıda).

Yenidən çəkmək üçün:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\capture_shots.ps1
# yalnız birini:  ... -Filter "08_pivot"
```

## Fayllar

| Fayl | Nə göstərir |
|---|---|
| `01_whoami_date_id.png` | `whoami` = `enleul001\amin`, tarix, ID, qovluq — əsas sübut |
| `02_profile_shape_info.png` | `01_profile.py`: shape (61 562 × 5), `info()` → `amount` 61 398 non-null (164 boş) |
| `03_value_counts.png` | `status` üzrə `Completed` 15 590 / `completed` 15 346; `city` üzrə 11 yazılış → 4 şəhər |
| `04_hidden_na.png` | Gizli boşluq: default oxuma `float64` + 164 NaN, `keep_default_na=False` ilə 164 ədəd `N/A` |
| `05_cleaning_log.png` | `02_clean.py`: 14 addım, **61 562 → 60 618 (−944)** |
| `06_cleaning_log_csv.png` | `cleaning_log.csv` `Import-Csv` ilə — Azərbaycan hərfləri düzgün oxunur |
| `07_merge_indicator.png` | `03_merge.py`: +0 sətir, 830 tapılmayan müştəri, `validate` xətası, +567 şişmə |
| `08_pivot.png` | 4(a) şəhər × ay pivotu (baza gəlir 1 497 094.89 AZN) |
| `09_median_days.png` | 4(b) mediana **18 gün**, 2 236 müştəri, paylanma |
| `10_polars_benchmark.png` | pandas 0.138 san vs Polars 0.028 san (4.87x), nəticələr eyni |
| `11_explain.png` | `explain(optimized=True)`: filtrlərin birləşməsi və `π 2/2` projection pushdown |
| `12_git_log.png` | `git log --oneline` və təmiz `git status` |

## Şifahi müdafiə üçün hazırlıq

Müəllim təmizləmə qaydalarından birini dəyişməyi istəyəcək. Hazır cavablar
(başlanğıc 61 562, təmiz 60 618):

| Dəyişiklik | Yeni sətir sayı |
|---|---|
| Boş məbləği silmək yerinə medyanla doldurmaq | 60 618 + 162 = **60 780** |
| Mənfi məbləği saxlamaq | 60 618 + 311 = **60 929** |
| Dublikatları silməmək | 60 618 + 356 = **60 974** |
| 2027 tarixlərini saxlamaq | 60 618 + 115 = **60 733** |
| `inner join` (müştərisi tapılmayanları silmək) | 60 618 − 830 = **59 788** |
| Hamısını geri qaytarmaq (heç təmizləməmək) | **61 562** |
