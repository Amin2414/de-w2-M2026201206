# DECISIONS.md — qərar jurnalı

ID: **M2026201206** (data ID `2026201206`). Hər qərar üçün rədd edilən alternativ və səbəb var.

---

## 1. `amount = "N/A"` olan 162 sətir: silmək, yoxsa doldurmaq?

**Qərar:** sətirlər silinir (addım 1 → 6, `cleaning_log.csv`).

**Səbəb:** məbləğ sonradan bərpa oluna bilən dəyər deyil. 162 sətir bütün datanın
0.27%-idir; onları medyanla doldursaq, olmayan 162 sifariş üçün
162 × 32.95 ≈ **5 338 AZN** gəlir uydurmuş olarıq və heç bir auditdə bunu sübut edə bilmərik.

**Rədd edilən alternativlər:**
- *Qrup üzrə medyanla doldurmaq* (`groupby("city").transform("median")`) — cəlbedici görünür,
  amma məbləğ şəhərdən çox sifarişin məzmunundan asılıdır; üstəlik süni dəyər real pul kimi
  toplanır.
- *0 ilə doldurmaq* — orta çek məbləğini aşağı çəkir, mənası yoxdur ("məbləğ 0" ≠ "məbləğ yoxdur").
- *Bayraqla saxlamaq* — məbləğsiz sifariş heç bir gəlir analizində iştirak edə bilməz, yəni
  cədvəldə yer tutmaqdan başqa faydası yoxdur. Ona görə bayraq yalnız **e-poçt** kimi atribut
  sütunlarında məntiqlidir (bax qərar 8), məbləğdə deyil.

---

## 2. Mənfi məbləğli 311 sətir: qaytarılma kimi saxlamaq?

**Qərar:** silinir (addım 5).

**Səbəb:** cədvəldə `status` yalnız `completed` / `new` / `cancelled`-dir, qaytarılma
(`refund` / `returned`) statusu yoxdur və ayrıca `parent_order_id` sütunu da yoxdur.
Yəni bu mənfi dəyərlər heç bir sənədləşdirilmiş biznes prosesinə bağlanmır — bunlar
düzgünlük (validity) pozuntusudur, məzmunu məlum olan qaytarılma deyil.

**Rədd edilən alternativlər:**
- *Saxlamaq və gəlirdən çıxmaq* — biznes məntiqi olmadan (hansı sifarişin qaytarılmasıdır?)
  gəliri səhv istiqamətdə dəyişir.
- *`abs()` ilə müsbətə çevirmək* — ən təhlükəli variant: uydurma gəlir yaradır və
  "mənfi məbləğ" siqnalını tamamilə gizlədir.
- *Sıfırla əvəz etmək* — orta çek hesablamasını korlayır.

---

## 3. Ekstrem məbləğlər (`> 10 000 AZN`, 85 sətir): silmək, clip etmək, yoxsa saxlamaq?

**Qərar:** sətirlər **silinmir**, `is_extreme` bayrağı verilir (addım 9) və gəlir
hesabatlarının bazasından çıxarılır (`revenue_base()`); hər iki rəqəm hesabatda göstərilir.

**Səbəb (rəqəmlərlə):**
- Median məbləğ 32.95 AZN, 75%-lik 56.83 AZN, maksimum **223 915 AZN** — yəni 6 795x.
- 1 000 AZN-dən böyük sətir cəmi 107 ədəddir; 10 000 AZN-dən böyük 85 sətir
  tamamlanmış gəlirin **43.61%-ini** (1 157 715 AZN) verir.
- 0.14% sətir gəlirin 44%-ini verirsə, bu paylanma deyil, **data xətasıdır**
  (generatorda `amt * 500` artefaktı).
- Ən vacibi: bu sətirlər olmadan ən gəlirli ay+şəhər **2026-08 / Gəncə**, onlarla birlikdə
  **2026-03 / Sumqayıt**. Yəni qərar 4(c)-nin cavabını tamamilə dəyişir — buna görə
  qərar sənədləşdirilməli və hər iki ssenari göstərilməlidir.

**Rədd edilən alternativlər:**
- *Sətirləri silmək* — məlumat itkisi və audit izinin itməsi; sətir "şübhəli" olduqda
  silmək əvəzinə işarələmək peşəkar yanaşmadır (tutorial: "outlier həmişə səhv deyil").
- *`clip(upper=p99)`* — real dəyəri dəyişdirir və yenə də uydurma rəqəm yaradır (korporativ
  sifariş 10 000 AZN ola bilər).
- *Heç nə etməmək* — 4(c) cavabı 223 915 AZN-lik bir sətir tərəfindən müəyyənləşərdi.

---

## 4. IQR (1.5) qaydası niyə əsas silmə meyarı seçilmədi?

**Qərar:** IQR yalnız `is_outlier_iqr` bayrağı kimi hesablanır (addım 8), heç bir sətir
bu səbəbdən silinmir.

**Səbəb:** məbləğ loqnormal paylanır (median 32.95, orta 85.42). IQR sərhədi **113 AZN**
alınır və sətirlərin **6.4%-i (3 894 sətir)** "outlier" olur. 113 AZN-lik sifariş heç bir
biznes məntiqində anomaliya deyil — bu, metodun paylanmaya uyğun olmadığını göstərir.

**Rədd edilən alternativ:** IQR-ı birbaşa silmə qaydası kimi işlətmək — 3 894 real sifarişi
(yəni 6.4% gəliri) məhv edərdi.

---

## 5. customers dublikatları: "ilk" yoxsa "son" sətri saxlamaq?

**Qərar:** `drop_duplicates(subset="customer_id", keep="first")` — 21 sətir silinir.

**Səbəb:** dublikat sətirlər **tam eynidir** (eyni şəhər, e-poçt, telefon), yəni hansını
saxladığımızın fərqi yoxdur. `keep="last"` yalnız fərqli versiyalar olduqda və `updated_at`
kimi sütun mövcud olduqda məntiqlidir — burada belə sütun yoxdur.

**Nə üçün bu qərar vacibdir (rəqəmlə):** təmizləməsəydik `validate="many_to_one"`
`MergeError` verirdi. `validate` söndürülsəydi merge 61 185 sətir qaytarardı (+567 şişmə) və
gəlir 5 178 156.48 AZN əvəzinə **5 275 077.38 AZN** (+96 920.90 AZN, +1.87%) görünərdi.
Detallar: `reports/merge_check.md`.

---

## 6. Müştərisi tapılmayan 830 sifariş: silmək, yoxsa saxlamaq?

**Qərar:** saxlanılır, `city = "Naməlum"` verilir (addım 13).

**Səbəb:** 830 sifariş 78 161.02 AZN gəlir deməkdir — ümumi gəlirin 1.51%-i. `inner join`
ilə silmək hesabatı səssizcə kiçiltmək olardı. `"Naməlum"` sətri pivotda açıq görünür,
istənilən vaxt süzgəclənə bilər.

**Rədd edilən alternativlər:**
- *Silmək (`how="inner"`)* — 78 161 AZN itir, səbəb heç yerdə görünmür.
- *Şəhəri rejimlə (mode) doldurmaq* — 830 sifarişin şəhərini uydurmaq olar; "Bakı" yazsaq,
  Bakı gəliri süni şəkildə artardı.
- *`customer_id`-ni ən yaxın mövcud ID ilə əvəzləmək* — tamamilə yanlış məlumat yaradır.

---

## 7. 2027-ci il tarixli 115 sətir: silmək, yoxsa gələcəyə buraxmaq?

**Qərar:** silinir (addım 7). Dövr sərhədi `2026-12-31`.

**Səbəb:** data dövrü 01.01.2026 – 31.12.2026-dır. 15.03.2027 gələcək tarixdir, yəni
vaxtında olma (timeliness) pozuntusudur.

**Rədd edilən alternativlər:**
- *Saxlamaq* — 2027 ayları üçün boş "gələcək" sütunları yaranır və cədvəl natamam görünür.
- *2026-12-31-ə `clip` etmək* — 115 sifarişin hamısını dekabra yığmaq dekabr gəlirini
  süni şəkildə şişirdərdi.
- *Bugünkü tarixə (14.12.2026) görə kəsmək* — 15–28 dekabr sifarişləri də itərdi; sərhəd
  dövrün sonuna qoyulmalıdır, hesabat tarixinə yox.

---

## 8. Boş e-poçt (76 sətir): müştərini silmək, yoxsa bayraq?

**Qərar:** saxlanılır, `email_missing = True` bayrağı verilir (addım 12).

**Səbəb:** e-poçt olmaması müştərinin sifarişlərini ləğv etmir. Müştəri sətrini silmək
830 müştərinin sifarişini "müştərisi tapılmayan" kateqoriyasına atardı — yəni bir boş
sahə səbəbindən gəlir itkisi yaranardı.

**Rədd edilən alternativ:** `dropna(subset=["email"])` — 76 müştərinin tarixçəsini məhv edir.

---

## 9. Telefon nömrələri: üç formatı necə birləşdirmək?

**Qərar:** `+994 50 6717911`, `050-2473180`, `(055) 7500887` → `+994XXXXXXXXX`
(`str.replace(r"\D", "")` + son 9 rəqəm). 2 206 sətrin hamısı dəyişdi.

**Səbəb:** eyni nömrə üç fərqli yazılışda ola bilər; `value_counts()` və `drop_duplicates()`
onları ayrı dəyərlər kimi sayır. Kanonik format olmadan müştəri deduplikasiyası etibarsızdır.

**Rədd edilən alternativ:** formatı olduğu kimi saxlayıb yalnız `+994` ilə başlayanları
düzgün saymaq — 2/3 nömrə yoxlanışdan kənarda qalır.

---

## 10. 4(b) medianası hansı sifarişlər üzərində?

**Qərar:** yalnız `completed` sifarişlər, `new` və `cancelled` çıxarılır.

**Səbəb:** ləğv edilmiş sifariş "ikinci alış" deyil; onu saysaq "1-ci və 2-ci sifariş
arasındaki gün" süni şəkildə kiçilir.

**Rədd edilən alternativ:** bütün statuslarla hesablamaq — nəticə müqayisə olunan
"təkrar alış" metriki olmazdı.

---

## 11. `cleaning_log.csv` niyə `utf-8-sig` ilə yazılır?

**Qərar:** `encoding="utf-8-sig"`.

**Səbəb:** sütun adları Azərbaycan hərfləri ilədir (`əvvəl_sətir`, `təsir_edən_sətir`).
Excel BOM olmadan UTF-8-i tanımır və `É™vvÉ™l` kimi göstərir. BOM əlavə etdikdə jurnal
birbaşa Excel-də açılır — müəllimin yoxlaması üçün vacibdir.

**Rədd edilən alternativ:** sütun adlarını ASCII-yə çevirmək (`evvel_setir`) — tapşırıqda
tələb olunan adlardan kənara çıxmaq olardı.
