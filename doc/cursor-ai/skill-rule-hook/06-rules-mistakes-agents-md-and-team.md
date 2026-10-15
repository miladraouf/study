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

# ۶. اشتباهات Rule، AGENTS.md و Team Rules

**هدف یادگیری:** دام‌های رایج Rule را بشناسید و جایگزین‌های AGENTS.md / Team را درست به‌کار ببرید.

**پیش‌نیاز:** [فصل ۵](05-rule-patterns-examples-and-organization.md)

**خروجی پایان فصل:** بتوانید مجموعهٔ Rule را Critic کنید و بین `.mdc`، `AGENTS.md` و Team Rule انتخاب کنید.

---

## ۶.۱ اشتباهات رایج

### ۱) فایل `.md` به‌جای `.mdc`

در `.cursor/rules/` فایل بدون Frontmatter معتبر (پسوند `.md`) توسط سیستم Rules نادیده گرفته می‌شود. یا `.mdc` بسازید یا از `AGENTS.md` استفاده کنید.

### ۲) Always Apply برای همه‌چیز

همه چیز Always = Context پر از نویز = مدل بخش‌ها را نادیده می‌گیرد. Always را برای هسته و امنیت نگه دارید.

### ۳) Intelligent بدون Description

بدون `description`، حالت Intelligent درست کار نمی‌کند؛ عملاً Manual می‌شود.

### ۴) Glob غلط

`*.ts` فقط ریشه را می‌گیرد؛ معمولاً `**/*.ts` می‌خواهید. بعد از افزودن Rule، با باز کردن فایل مطابق تست کنید.

### ۵) تناقض بین Rules

یک Rule می‌گوید «کامنت زیاد بنویس»، دیگری «کامنت ننویس». Precedence ذهنی تعریف کنید یا یکی را حذف کنید. در سطح سازمانی: Team → Project → User (در تعارض، منبع زودتر اولویت دارد).

### ۶) Secret داخل Rule

Rule در Git می‌رود. توکن نگذارید.

### ۷) انتظار اطاعت ۱۰۰٪

Rule راهنماست. برای کنترل سخت، Hook اضافه کنید.

### ۸) کپی Style Guide کامل

Linter را منبع حقیقت سبک بگذارید؛ Rule را برای معنای دامنه نگه دارید.

## ۶.۲ AGENTS.md چه وقت؟

`AGENTS.md` در ریشه (و زیرپوشه‌ها) راهنمای ساده بدون Frontmatter است. برای:

- پروژه‌های کوچک
- تیم‌های چندابزاری (ابزارهای مختلف Agent)
- دستورالعمل لایه‌لایه در Monorepo

```markdown
# Project Instructions

## Stack
- TypeScript، NestJS، Prisma

## Never
- Commit secrets
- Force-push to main
```

Nested: `frontend/AGENTS.md` وقتی روی فایل‌های آن شاخه کار می‌کنید با والد ترکیب می‌شود؛ خاص‌تر اولویت دارد.

### AGENTS.md در برابر `.mdc`

| | AGENTS.md | `.mdc` |
|--|-----------|--------|
| Metadata | خیر | بله |
| Glob دقیق | خیر (با مسیر تودرتو تقریبی) | بله |
| سادگی | بالا | متوسط |
| کنترل اعمال | کمتر | بیشتر |

می‌توانند مکمل هم باشند: AGENTS برای نمای کلی؛ `.mdc` برای Scope دقیق.

## ۶.۳ Team Rules

در پلن Team/Enterprise از Dashboard:

- متن آزاد؛ می‌تواند Glob داشته باشد
- قابل Enforce (کاربر نتواند خاموش کند)
- قابل Draft قبل از فعال‌سازی
- برای Compliance و استاندارد سازمانی

AI Rule جایگزین کنترل امنیتی واقعی (CI، Secret scanning، IAM) نیست.

## ۶.۴ مهاجرت به Skill

قواعدی که فقط «Apply Intelligently» هستند (بدون globs و بدون always) اغلب به Skill نزدیک‌ترند. از `/migrate-to-skills` می‌توان برای تبدیل استفاده کرد.

مهاجرت نمی‌شوند:

- `alwaysApply: true`
- دارای `globs`
- User Rules (روی فایل‌سیستم پروژه نیستند)

## ۶.۵ چک‌لیست Critic یک Rule

- [ ] پسوند `.mdc` و Frontmatter درست؟
- [ ] Scope با نیاز واقعی می‌خواند؟
- [ ] زیر حدود معقول طول و یک دغدغه؟
- [ ] مثال یا `@file` دارد؟
- [ ] با Rule دیگر تناقض ندارد؟
- [ ] Secret ندارد؟
- [ ] چیزی که Linter باید بگیرد را تکرار نمی‌کند؟

## ۶.۶ تمرین

این Rule را Critic و بازنویسی کنید:

```markdown
---
alwaysApply: true
---

کد تمیز بنویس و بهترین practices را رعایت کن و اگر لازم بود هر چیزی را تغییر بده.
```

مشکل: مبهم، Always بی‌فایده، مجوز Refactor بی‌مهار. آن را به ۳ گلولهٔ مشخص و Scope درست بشکنید.

## ۶.۷ جمع‌بندی و گام بعد

Rule خوب محدود، صریح و بدون تناقض است. از اینجا وارد Skills می‌شوید: بسته‌بندی Workflow.

**قبلی:** [الگوهای Rule](05-rule-patterns-examples-and-organization.md)  
**بعدی:** [نوشتن Skill](07-writing-skills-structure-and-description.md)
