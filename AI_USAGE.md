# AI_USAGE.md — süni intellektin istifadəsi

ID: **M2026201206**. Tapşırıq qaydası: istifadə olunubsa, harada və necə yazılmalıdır;
izah edə bilmədiyim kod mənim işim sayılmır.

## Nə üçün istifadə olundu

| Mərhələ | AI nə etdi | Mən nə etdim |
|---|---|---|
| Quraşdırma | `polars`, `pyarrow` quraşdırılması, qovluq strukturu | işə saldım, nəticəni yoxladım |
| `src/pipeline.py` | təmizləmə qaydalarının ilk variantı (tiplər, dublikat, şəhər xəritəsi) | hər addımı öz datamda işə saldım, sətir saylarını əl ilə yoxladım |
| `scripts/01–05` | skript skeleti, `merge(validate=..., indicator=True)` nümunəsi, Polars lazy zənciri | rəqəmləri yoxladım, səhv addımları düzəltdim |
| `REPORT.md`, `DECISIONS.md` | mətnin strukturu və redaktəsi | bütün rəqəmlər mənim datamdan, qərarlar mənim |
| Sənədləşmə | `README.md`, `screenshots/README.md` | — |
| Ekran görüntüləri | `scripts/capture_shots.ps1`, `scripts/proof_output.py` — real terminal pəncərəsini açıb çəkir (`whoami`, `date`, ID həmin pəncərədədir) | 12 şəklin hər birini açıb yoxladım, kəsilən/xətalı olanları yenidən çəkdirdim |

## AI-ın səhvləri və mənim düzəlişlərim

1. **`cleaning_log.csv`-də boş addım.** İlk variantda boş `amount` addımı `0` sətir
   göstərirdi, çünki mənfi məbləğ filtri (`df["amount"] >= 0`) NaN-ları da gizlicə atırdı.
   Düzəltdim: filtr `~(df["amount"] < 0)` oldu, boş məbləğ ayrıca addımda silinir
   (311 + 162 = 473, əvvəl isə 473 tək addımda idi).
2. **"`amount` sütunu `object` tipindədir" iddiası yanlış idi.** `'N/A'` default `na_values`-ə
   düşdüyü üçün pandas sütunu `float64` oxuyur. Profil skriptini düzəltdim: gizli boşluq
   `keep_default_na=False` ilə sayılır (164 sətir).
3. **Outlier qərarı.** AI əvvəlcə "outlier-ləri sadəcə sil" təklif etdi. Rəqəmlərə baxdım:
   85 sətir gəlirin 43.61%-ini verir və 4(c)-nin cavabını dəyişir — buna görə sətirləri
   silmədim, `is_extreme` bayrağı + iki ssenarili hesabat etdim (`DECISIONS.md` #3).
4. **Benchmark mətnində səhv.** Hesabatda sətir sayı əvəzinə yanlış ifadə çap olunurdu;
   düzəltdim və ölçməni 3 dəfə təkrarladım.

## Nəyi izah edə bilirəm (şifahi müdafiəyə hazırlıq)

- Hər təmizləmə addımının sətir sayı və səbəbi (`cleaning_log.csv`-dəki 14 sətir).
- Niyə `many_to_one` + `indicator`, və `validate` söndürülsə nə olur (+567 sətir, +96 920.90 AZN).
- Niyə IQR bu datada silmə meyarı deyil (6.4% bayraq, sərhəd 113 AZN).
- Niyə `days_between_first_two` yalnız `completed` üzərində işləyir.
- Polars planında `explain(optimized=True)` nəyi dəyişir (filtr birləşməsi, projection pushdown).

## Bilmədiyim / kömək aldığım yerlər

- `replace_strict(..., default=...)` sintaksisini və `pivot(aggregate_function=...)`
  imzasını AI ilə yoxladım (Polars sənədləşməsində tapmaq üçün).
- Şəhər adlarının NFC normalizasiyası fikri AI-dan gəldi, amma `s.encode()` ilə fərqi
  özüm yoxladım.
