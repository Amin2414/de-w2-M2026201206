# Analitik cədvəllər — ID 2026201206

Baza: `completed` sifarişlər. `is_extreme` (10,000 AZN-dən böyük,
41 sətir) gəlir hesabatından çıxarılır — səbəb `DECISIONS.md` #3-də.

| Ssenari | Sifariş | Gəlir |
|---|---|---|
| `completed`, hamısı | 30,459 | 2,654,809.89 AZN |
| `completed`, ekstremlər çıxarılaraq (**baza**) | 30,418 | 1,497,094.89 AZN |

## 4(a) Şəhər × ay gəliri pivot (baza)

```
month      2026-01   2026-02   2026-03   2026-04   2026-05   2026-06   2026-07   2026-08   2026-09   2026-10   2026-11   2026-12
city                                                                                                                            
Bakı      29461.27  27039.30  27455.54  26917.15  31413.87  29061.77  29330.73  28340.09  28089.04  29146.61  29119.14  24227.44
Gəncə     26019.74  30433.83  28346.72  28279.54  28181.94  28015.80  28297.26  47457.41  30015.54  28466.26  27131.50  39190.81
Lənkəran  28503.78  27042.23  46917.29  26894.89  28654.58  27500.14  37196.05  35044.10  36761.03  37188.67  34408.28  27334.95
Naməlum     825.07   2202.49   1462.12   1709.03  10734.41   1716.93   1121.36   1380.42   2127.37   2270.54   1699.79   1398.86
Sumqayıt  35037.32  30721.70  29801.73  29646.97  31824.53  37133.85  30858.93  31002.85  29479.38  25774.67  26184.04  28096.24
```

Sətir cəmi: Lənkəran — 393,446 AZN, Gəncə — 369,836 AZN, Sumqayıt — 365,562 AZN, Bakı — 339,602 AZN, Naməlum — 28,648 AZN

<details><summary>Eyni pivot, ekstrem məbləğlər daxil (müqayisə üçün)</summary>

```
month      2026-01   2026-02    2026-03   2026-04   2026-05   2026-06    2026-07   2026-08    2026-09   2026-10   2026-11   2026-12
city                                                                                                                               
Bakı      46591.27  40139.30   45640.54  54732.15  31413.87  29061.77   46115.73  52600.09   28089.04  29146.61  29119.14  42517.44
Gəncə     63654.74  30433.83   81086.72  54624.54  47856.94  28015.80   62792.26  64552.41   61270.54  28466.26  27131.50  77670.81
Lənkəran  71173.78  27042.23   63737.29  43354.89  76179.58  52895.14   37196.05  35044.10  113546.03  82223.67  46468.28  27334.95
Naməlum   17090.07   2202.49    1462.12   1709.03  10734.41  16036.93    1121.36   1380.42    2127.37   2270.54   1699.79   1398.86
Sumqayıt  72472.32  30721.70  266901.73  29646.97  31824.53  37133.85  127123.93  31002.85   68479.38  25774.67  42119.04  53456.24
```
</details>

## 4(b) Müştərinin 1-ci və 2-ci sifarişi arasındakı günlər

- Ən azı 2 tamamlanmış sifarişi olan müştəri: **2,236**
- **Mediana: 18.0 gün** · orta: 26.4 gün · maksimum: 228 gün
- 25%-lik: 8.0 gün · 75%-lik: 38.0 gün

Hesablama: `groupby("customer_id").cumcount()+1` ilə sifariş nömrəsi verildi,
`order_no <= 2` süzgəcləndi, sonra tarix fərqi (`.dt.days`) götürüldü.

## 4(c) Gəlirin ən çox olduğu ay və şəhər

| Səviyyə | Dəyər | Gəlir |
|---|---|---|
| Ay | **2026-08** | 143,224.87 AZN |
| Şəhər | **Lənkəran** | 393,445.99 AZN |
| Ay + şəhər | **2026-08 / Gəncə** | 47,457.41 AZN |

⚠️ Şəhərlər arasında fərq kiçikdir: birinci (Lənkəran) ilə ikinci
(Gəncə) arasında cəmi 6.4% fərq var,
tipki hüceyrə isə ~24,952 AZN-dir. Yəni generasiya təsadüfi olduğu üçün
"ən gəlirli" ay/şəhər davamlı tendensiya deyil, bir neçə böyük sifarişin nəticəsidir —
bunu hesabatda olduğu kimi qeyd etmək lazımdır.

### Ay üzrə (baza, azalan)

  month    amount
2026-08 143224.87
2026-03 133983.40
2026-05 130809.33
2026-07 126804.33
2026-09 126472.36
2026-06 123428.49
2026-10 122846.75
2026-12 120248.30
2026-01 119847.18
2026-11 118542.75
2026-02 117439.55
2026-04 113447.58

### Şəhər üzrə (baza, azalan)

    city    amount
Lənkəran 393445.99
   Gəncə 369836.35
Sumqayıt 365562.21
    Bakı 339601.95
 Naməlum  28648.39

## Həssaslıq: ekstrem məbləğlər daxil edilərsə

41 ekstrem sətir gəlirin
43.61%-ini verir və mənzərəni tamamilə
dəyişir: ay **2026-03**, ay+şəhər **2026-03 / Sumqayıt**
(266,901.73 AZN). Bu, məhz 41 sətrin 500x şişirdilmiş olmasının
sübutudur: 0.14% sətir 44% gəlir yarada bilməz. Ona görə baza hesabat ekstremlər
çıxarılaraq verilir, hər iki rəqəm isə hesabatda açıq göstərilir.
