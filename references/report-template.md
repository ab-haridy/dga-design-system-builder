# Change report template (existing project)

Write the report in the user's language (Arabic by default). Keep each section short; put detail in tables. Nothing in the project changes until the user answers the last section.

```markdown
# تقرير تطبيق نظام التصميم الحكومي (كود المنصات) — <project name>

التاريخ: <YYYY-MM-DD> · التقنية: <stack> <version> · Tailwind: <none | 3 | 4> · مكتبات CSS: <list or none>
حالة البناء قبل أي تعديل: <ينجح | يفشل: سبب مختصر>

## الملخص
<3–5 lines: what will be added, what will be restyled, what is risky, how many phases>

## الملفات
| الملف | إضافة / تعديل | السبب |
| --- | --- | --- |
| assets/dga/dga.css | إضافة | الخطوط والرموز والمكونات |
| <entry stylesheet> | تعديل | ربط dga.css |
| <layout / head file> | تعديل | lang/dir، والتوثيق في head |

## تحويل الألوان
| اللون الحالي | مواضع الاستعمال | الرمز المقابل | التطابق |
| --- | --- | --- | --- |
| #1b8354 | 14 | --dga-button-background-primary-default | تام |
| #0e7a4b | 3 | --dga-colors-primary-sa-flag-700 | تقريبي (ΔE 3.1) |
| #ff6600 | 2 | — | لا مقابل: يُستبدل بـ … أو يبقى |

## الخطوط وأحجام النص
| الحالي | المقابل |
| --- | --- |

## المكونات
| المكون الحالي | مكون النظام | النوع |
| --- | --- | --- |
| .btn-primary | dga-btn dga-btn--primary | إعادة تنسيق (فئات) |
| بطاقة الخدمة | dga-card | تعديل البنية (HTML) |

## التعارضات
<frameworks, global selectors, specific selectors, existing dark mode — each with how it will be handled>

## المخاطر
<what could look or behave differently, and how it is checked>

## المراحل المقترحة
1. الأساس: الخطوط والرموز وdir/lang والتوثيق في head — بلا تغيير مرئي كبير
2. المكونات الأساسية: الأزرار والروابط والحقول
3. <…>
بعد كل مرحلة: تشغيل البناء، ولقطات بعرض 1280 و390.

## ما لن يتغير
<content, routes, business logic, back end, anything out of scope>

## الموافقة
هل أبدأ؟
- كل المراحل
- مراحل محددة: <أرقام>
- لا
```
