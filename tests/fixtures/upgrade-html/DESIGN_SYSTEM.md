# نظام التصميم — بوابة قديمة

هذا المشروع مبني وفق معايير هيئة الحكومة الرقمية (DGA) — «كود المنصات»، بواسطة dga-design-system-builder v0.9.0 بتاريخ 2026-06-01.
المصدر: https://github.com/ab-haridy/dga-design-system-builder

## الملفات

| الملف | المحتوى |
| --- | --- |
| `assets/dga/css/dga.css` | الخطوط والرموز (tokens) والمكونات في ملف واحد |
| `assets/dga/fonts/` | IBM Plex Sans Arabic وIBM Plex Sans (رخصة OFL) |
| `index.html` | الصفحة الرئيسية |

لا تعدّل `dga.css` مباشرة؛ أعد تشغيل المهارة للترقية.

## الرموز (Tokens)

كل القيم متغيرات CSS تبدأ بـ `--dga-`. استعمل رموز الأدوار لا الألوان الخام، ليعمل الوضع الداكن:

```css
color: var(--dga-text-default);
background: var(--dga-background-card);
border: 1px solid var(--dga-border-neutral-primary);
padding: var(--dga-spacing-xl);
border-radius: var(--dga-radius-md);
```

- الألوان: `--dga-text-*`، `--dga-background-*`، `--dga-border-*`، `--dga-icon-*`
- المسافات: `--dga-spacing-none` … `--dga-spacing-11xl` (تتغير على الجهاز اللوحي والجوال)
- الزوايا: `--dga-radius-none` … `--dga-radius-full`
- الطباعة: `--dga-text-{xs…xl}-font-size` / `-line-height`، `--dga-display-{xs…2xl}-*`
- الظلال: `--dga-shadow-xs` … `--dga-shadow-3xl`

## الوضع الداكن

يتبع إعداد النظام تلقائيًا. لفرضه: `data-theme="dark"` أو `data-theme="light"` على `<html>`.

## الاتجاه واللغة

`<html lang="ar" dir="rtl">` للعربية و`lang="en" dir="ltr"` للإنجليزية. استعمل الخصائص المنطقية (`margin-inline-start` بدل `margin-left`).

## المكونات المستعملة

الزر، والبطاقة، والتنبيه، والترويسة، والتذييل.

## الصفحة التجريبية

`assets/dga/dga-demo.html`
