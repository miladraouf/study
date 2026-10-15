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

# ۱۰. Rules، AGENTS.md و قراردادهای پروژه

**هدف یادگیری:** رفتار Agent را با Rules نسخه‌شده پایدار و تیمی کنید.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md)

**خروجی پایان فصل:** بتوانید یک مجموعهٔ Rule کوتاه، scoped و قابل‌نگهداری برای پروژه بنویسید.

---

## ۱۰.۱ Rule چیست؟

Rule دستورالعمل پایداری است که به Context Agent اضافه می‌شود تا استاندارد پروژه را هر بار تکرار نکنید: سبک کد، معماری، ممنوعیت‌ها، نحوهٔ تست، قوانین Commit و غیره.

انواع رایج:

- **User Rules:** برای همهٔ پروژه‌های شما
- **Project Rules:** داخل ریپو، معمولاً `.cursor/rules/*.mdc`
- **Team Rules:** مدیریت‌شده در سطح تیم/سازمان
- **AGENTS.md:** فایل استاندارد بین‌ابزاری در ریشه یا زیرپوشه‌ها

فرمت قدیمی `.cursorrules` هنوز ممکن است کار کند، اما فرمت مدرن `.mdc` با Frontmatter ترجیح دارد.

مرجع: [Rules docs](https://cursor.com/docs/rules.md)، [Rules help](https://cursor.com/help/customization/rules.md).

## ۱۰.۲ ساختار فایل `.mdc`

```markdown
---
description: استانداردهای TypeScript این سرویس
globs: "**/*.{ts,tsx}"
alwaysApply: false
---

- از any استفاده نکن؛ unknown + narrow
- تست‌ها کنار سورس با پسوند .test.ts
- لاگ ساختاریافته؛ پیام خام کاربر را لاگ نکن
```

| فیلد | نقش |
|------|-----|
| `description` | توضیح کوتاه برای کشف/اعمال هوشمند |
| `globs` | محدودسازی به الگوی فایل |
| `alwaysApply` | اگر true، تقریباً همیشه در Context |

## ۱۰.۳ چه چیزی را در Rules بگذارید؟

مناسب:

- Stack و نسخهٔ حداقل
- قرارداد نام‌گذاری و ساختار پوشه
- الگوهای اجباری (Error Handling، Auth، i18n)
- کارهایی که نباید بکند (Deploy مستقیم، Commit بدون درخواست، لمس secrets)
- فرمان تست/لینت استاندارد

نامناسب:

- کتاب راهنمای ۵۰ صفحه‌ای داخل یک Rule
- دستورهای متناقض
- Secret و توکن
- جزئیات موقتی یک Issue خاص (آن را در Prompt بگذارید)

## ۱۰.۴ الگوی سازمان‌دهی پیشنهادی

```text
.cursor/rules/
  000-project-core.mdc          # alwaysApply: true
  010-typescript-style.mdc      # globs: **/*.{ts,tsx}
  020-react-ui.mdc              # globs: **/*.{tsx,jsx}
  030-api-backend.mdc           # globs: src/api/**
  040-testing.mdc
  050-security-secrets.mdc      # alwaysApply: true
```

قواعد کوتاه و جدا بهتر از یک فایل غول‌آسا نگهداری می‌شوند.

## ۱۰.۵ نمونهٔ Rule هسته

```markdown
---
description: قواعد هستهٔ پروژه
alwaysApply: true
---

- زبان پاسخ به کاربر: فارسی؛ اصطلاحات فنی انگلیسی با توضیح
- قبل از Refactor بزرگ، طرح کوتاه بده مگر کاربر خلافش را بخواهد
- Secret را در کد، لاگ یا Markdown ننویس
- بدون درخواست صریح کاربر Commit/Push نکن
- تغییرات را به حداقل فایل لازم محدود کن
- پس از تغییر رفتاری، تست مرتبط را اجرا یا فرمان آن را بده
```

## ۱۰.۶ AGENTS.md

بسیاری از ابزارها `AGENTS.md` را به‌عنوان راهنمای Agent در ریشه می‌خوانند. برای تیم‌های چندابزاری مفید است. می‌تواند مکمل Rules باشد، نه لزوماً جایگزین scoped rules.

محتوای پیشنهادی ریشه:

- معماری یک‌صفحه‌ای
- فرمان‌های dev/test/lint
- مرزهای ماژول
- «هرگز این کارها را نکن»

## ۱۰.۷ User Rules در مقابل Project Rules

| | User | Project |
|--|------|---------|
| محل | تنظیمات کاربر | ریپو |
| اشتراک تیمی | خیر | بله (Git) |
| مناسب برای | ترجیحات شخصی | استاندارد محصول |

ترجیحات شخصی (مثل «پاسخ کوتاه بده») را User نگه دارید؛ استاندارد کد را Project.

## ۱۰.۸ نگهداری Rules

- هر Rule باید Owner ذهنی داشته باشد
- وقتی Agent مکرر اشتباه تکراری می‌کند، همان را Rule کنید
- Rules مرده را حذف کنید
- بعد از تغییر بزرگ معماری، Rules را به‌روز کنید
- از `/create-rule` می‌توان برای پیش‌نویس کمک گرفت

## ۱۰.۹ ارتباط با Skills

Rules = قیود و استانداردهای همیشگی/شرطی  
Skills = گردش‌کار تخصصی که در زمان نیاز لود می‌شود

جزئیات Skills در [فصل ۱۳](13-skills-hooks-and-plugins.md).

## ۱۰.۱۰ جمع‌بندی و گام بعد

Rules حافظهٔ تیمی Agent است. کوتاه، نسخه‌شده، بدون تناقض و بدون Secret بنویسید.

**قبلی:** [مدل‌ها و Usage](09-models-pricing-and-usage.md)  
**بعدی:** [Context پیشرفته و Ignore](11-context-mentions-docs-and-ignore.md)
