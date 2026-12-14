# Altı keyfiyyət ölçüsü — fərdi data üzrə nəticələr

ID: 2026201206 · xam sətir: 61,562 · təmiz sətir: 60,618

| Ölçü | Problem | Say | Qərar |
|---|---|---|---|
| Tamlıq (completeness) | customers.email boş | 77 / 2,227 sətir (3.46%) | Silinmədi, `email_missing` bayrağı verildi |
| Tamlıq (completeness) | orders.amount 'N/A' (gizli boşluq) | 164 sətir | Məbləğ bərpa olunmaz -> sətir silindi |
| Unikallıq (uniqueness) | orders.order_id təkrarı | 356 sətir | İlk sətir saxlanıldı |
| Unikallıq (uniqueness) | customers.customer_id təkrarı | 21 sətir | Silindi (many_to_one merge-i pozurdu) |
| Düzgünlük (validity) | amount < 0 | 312 sətir | Silindi: 'completed' sifarişdə mənfi məbləğ mümkün deyil |
| Düzgünlük (validity) | order_date dövr xaricində (2027) | 118 sətir | Silindi: dövr 2026-cı ildir |
| Ardıcıllıq (consistency) | customers.city kanonik olmayan yazılış | 1185 sətir, 11 fərqli dəyər -> 4 şəhər | Xəritə ilə kanonik formaya gətirildi |
| Ardıcıllıq (consistency) | orders.status 'Completed' vs 'completed' | 15590 sətir böyük hərflə | Kiçik hərfə salındı |
| Vaxtında olma (timeliness) | order_date maksimum tarix | max = 2027-03-15, dövr sonu = 2026-12-31 → 118 sətir | Gələcək tarixli sətirlər silindi (dublikat/boş məbləğlə üst-üstə düşənlər çıxılmaqla 115) |
| Dəqiqlik (accuracy) | amount IQR (1.5) sərhədindən yuxarı — statistik bayraq | 3894 sətir (6.4%), sərhəd 113.34 AZN | Silinmədi: loqnormal paylanmada IQR həssasdır |
| Dəqiqlik (accuracy) | amount > 10,000 AZN — biznes qaydası | 85 sətir (0.14%), medianın 303x-i | Silinmədi, `is_extreme` bayrağı verildi və gəlir bazasından çıxarıldı |
| Bütövlük (referential) | sifarişin müştərisi customers-də yoxdur | 830 sətir | LEFT JOIN saxlanıldı, city='Naməlum' |

## Yoxlama üsulları

- Tamlıq: `isna().sum()`, `isna().mean()`
- Unikallıq: `duplicated(subset=[...])`
- Düzgünlük: mənfi məbləğ, dövr xarici tarix, telefon/email regex
- Ardıcıllıq: `unique()` + NFC normalizasiyası (`unicodedata.normalize`)
- Vaxtında olma: `order_date.max()` dövr sonu ilə müqayisə
- Dəqiqlik: IQR sərhədləri (`q3 + 1.5*IQR`) və biznes məntiqi
- Bütövlük: `merge(validate=..., indicator=True)` -> `left_only`
