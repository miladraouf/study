<style>
 * {
 direction: rtl;
 text-align: right;
 }

 h1, h2, h3, h4, h5, h6,
 p, li, ul, ol, blockquote,
 table, thead, tbody, tr, th, td,
 hr, strong, em, a, span, div {
 direction: rtl;
 text-align: right;
 }

 code, pre, kbd, samp {
 direction: ltr;
 text-align: left;
 unicode-bidi: isolate;
 }

 blockquote {
 border-right: 4px solid #ccc;
 border-left: none;
 padding-right: 1em;
 padding-left: 0;
 }
</style>

# ۴. نوشتن Rule: فرمت `.mdc` و Frontmatter

**هدف یادگیری:** یک فایل Rule معتبر با Frontmatter درست بسازید و نوع اعمال را آگاهانه انتخاب کنید.

**پیش‌نیاز:** [فصل ۳](03-decision-matrix-when-to-use-which.md)

**خروجی پایان فصل:** بتوانید چهار نوع اعمال Rule را پیکربندی و تفاوتشان را توضیح دهید.

---

## ۴.۱ قالب پایه

فایل باید در `.cursor/rules/` باشد و پسوند `.mdc` داشته باشد:

```markdown
---
description: استانداردهای TypeScript این سرویس
globs: "**/*.{ts,tsx}"
alwaysApply: false
---

# TypeScript

- از `any` استفاده نکن؛ `unknown` + narrow
- خطاها را خام بلع نکن؛ لاگ ساختاریافته و throw مجدد با cause
- تست‌ها کنار سورس با پسوند `.test.ts`
```

| فیلد | نوع | نقش |
|------|-----|-----|
| `description` | string | کشف هوشمند و نمایش در UI |
| `globs` | string (الگوها با ویرگول) | اتصال به فایل‌های مطابق |
| `alwaysApply` | boolean | اگر true تقریباً همیشه |

## ۴.۲ چهار حالت اعمال

| نوع در UI | Frontmatter | رفتار |
|-----------|-------------|--------|
| Always Apply | `alwaysApply: true` | همیشه؛ globs/description نادیده |
| Apply to Specific Files | `globs` + `alwaysApply: false` | وقتی فایل مطابق در Context است |
| Apply Intelligently | `description` بدون globs | Agent وقتی مرتبط دید می‌کشد |
| Apply Manually | بدون description و بدون globs | فقط با `@rule-name` |

## ۴.۳ نوشتن Description خوب برای Rule

برای حالت Intelligent:

- سوم‌شخص و مشخص: چه دامنه‌ای را پوشش می‌دهد
- واژه‌های Trigger: «RPC»، «migration»، «React form»
- مبهم ننویسید: «کمک به کدنویسی» بی‌فایده است

```yaml
description: قراردادهای سرویس‌های RPC بک‌اند و قالب خطاهای ساختاریافته
```

## ۴.۴ Globهای رایج

| الگو | معنی |
|------|------|
| `**/*.ts` | همهٔ TypeScriptها |
| `src/**/*.tsx` | TSX زیر src |
| `docs/**/*.md, docs/**/*.mdx` | چند الگو با ویرگول |
| `tailwind.config.*` | هر پسوندی برای آن نام |

Glob را بعد از ساخت با یک فایل واقعی تست کنید؛ الگوی اشتباه = Rule هرگز attach نمی‌شود.

## ۴.۵ محتوای بدنه: چطور بنویسید

خوب:

- imperatives کوتاه: «نکن»، «بکن»، «استفاده کن از …»
- مثال ❌/✅ کوتاه
- ارجاع با `@path/to/canonical.ts` به‌جای کپی کل فایل

بد:

- کپی Style Guide پنجاه صفحه‌ای
- دستورهای متناقض در یک فایل
- Secret، توکن، جزئیات یک Issue موقت

حد رسمی مستندات: زیر حدود ۵۰۰ خط. در عمل برای نگهداری، Ruleهای خیلی کوتاه‌تر (ده‌ها خط) بهترند؛ یک دغدغه در هر فایل.

## ۴.۶ ساخت سریع

1. در Agent بنویسید: `/create-rule` و نیاز را توصیف کنید.
2. یا از Customize → Rules → Add Rule.
3. Frontmatter را در Diff بررسی کنید؛ Scope را خودتان تأیید کنید.

## ۴.۷ نمونهٔ Always Apply هسته

```markdown
---
description: قواعد هستهٔ پروژه
alwaysApply: true
---

- زبان پاسخ به کاربر: فارسی؛ اصطلاحات فنی انگلیسی با توضیح فارسی
- Secret را در کد، لاگ یا Markdown ننویس
- بدون درخواست صریح کاربر Commit یا Push نکن
- تغییرات را به حداقل فایل لازم محدود کن
- بعد از تغییر رفتاری، تست مرتبط را اجرا کن یا فرمانش را بده
```

## ۴.۸ نمونهٔ Manual

برای دستورالعمل‌های نادر که نباید خودکار بیایند:

```markdown
---
alwaysApply: false
---

# Migration Playbook (دستی)

- هر migration باید up و down داشته باشد
- تغییر نوع ستون in-place ممنوع؛ ستون جدید + backfill + drop جدا

@db/migration-template.sql
```

در Chat: `@migration-playbook` (نام فایل Rule).

## ۴.۹ تمرین

یک Rule برای `**/*.py` بنویسید که:

- type hint اجباری کند
- `print` برای لاگ production را منع کند
- به یک فایل نمونهٔ logging اشاره کند

## ۴.۱۰ جمع‌بندی و گام بعد

Frontmatter = سیاست اعمال؛ بدنه = سیاست محتوا. هر دو باید کوتاه و بدون ابهام باشند.

**قبلی:** [ماتریس تصمیم](03-decision-matrix-when-to-use-which.md)  
**بعدی:** [الگوها و سازمان‌دهی Rule](05-rule-patterns-examples-and-organization.md)
