# Birləşdirmə yoxlaması — ID 2026201206

## Addımlar

| Mərhələ | Sətir sayı |
|---|---|
| orders (təmiz) | 60,618 |
| customers (təmiz) | 2,206 |
| LEFT JOIN sonrası | 60,618 |
| artım | +0 |

- `validate="many_to_one"` — hər sifariş ən çox bir müştəriyə bağlanır; sətir sayı artmadı.
- `indicator=True` — `left_only` = 830.

## Tapılmayan müştərilər

- 830 sifarişin `customer_id`-si customers cədvəlində yoxdur
  (2207–2236 aralığında 30 fərqli ID;
  customers maksimum ID = 2206).
- Gəlirləri 78,161.02 AZN, ümumi gəlirin 1.51%-i.
- **Qərar:** sətirlər silinmədi, `city='Naməlum'` verildi. Səbəb: məbləğ real
  puldur, silmək ümumi gəliri aşağı salardı; şəhər analizində isə bu sətirlər ayrıca
  sətirdə görünür və ya süzgəclənir.

## customers dublikatı gəlirə necə təsir edir? (maraqlı sual)

customers cədvəlində 21 dublikat sətir silinməsəydi:

- `validate="many_to_one"` xəta verir: `Merge keys are not unique in right dataset; not a many-to-one merge`
- validate olmadan birləşdirmə 61,185 sətir qaytarır
  (+567 sətir) və gəlir 5,275,077.38 AZN olur —
  düzgün 5,178,156.48 AZN əvəzinə
  +96,920.90 AZN şişmə.
- Nəticə: bir dublikat müştəri sətri həmin müştərinin bütün sifarişlərini ikiqat sayır.
