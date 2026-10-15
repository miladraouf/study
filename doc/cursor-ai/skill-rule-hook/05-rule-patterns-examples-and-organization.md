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

# ۵. الگوهای Rule، مثال‌ها و سازمان‌دهی پوشه

**هدف یادگیری:** مجموعهٔ Rule را مثل کد ماژولار طراحی کنید، نه یک فایل غول‌آسا.

**پیش‌نیاز:** [فصل ۴](04-writing-rules-format-and-frontmatter.md)

**خروجی پایان فصل:** ساختار پوشهٔ پیشنهادی و چند الگوی محتوایی قابل‌کپی داشته باشید.

---

## ۵.۱ سازمان‌دهی پیشنهادی

```text
.cursor/rules/
  000-project-core.mdc          # alwaysApply: true
  010-typescript-style.mdc      # globs: **/*.{ts,tsx}
  020-react-ui.mdc              # globs: **/*.{tsx,jsx}
  030-api-backend.mdc           # globs: src/api/**
  040-testing.mdc
  050-security-secrets.mdc      # alwaysApply: true
  frontend/
    forms.mdc
```

شماره‌گذاری اختیاری است ولی برای انسان ترتیب ذهنی می‌سازد. یک دغدغه در هر فایل.

## ۵.۲ الگوی ❌/✅

```markdown
---
description: Error handling در TypeScript
globs: "**/*.{ts,tsx}"
alwaysApply: false
---

# Error Handling

```typescript
// ❌ BAD
try {
  await fetchData();
} catch (e) {}

// ✅ GOOD
try {
  await fetchData();
} catch (e) {
  logger.error("Failed to fetch", { error: e });
  throw new DataFetchError("Unable to retrieve data", { cause: e });
}
```
```

مثال کوتاه از توضیح طولانی مؤثرتر است.

## ۵.۳ الگوی ارجاع به Canonical File

به‌جای کپی Template:

```markdown
---
description: ساخت سرویس Express جدید
globs: src/services/**
alwaysApply: false
---

هنگام ساخت سرویس جدید از این الگو پیروی کن:

@src/services/_templates/express-service-template.ts

- یک فایل سرویس = یک مسئولیت
- اعتبارسنجی ورودی در مرز سرویس
- خطای ساختاریافته با `code` و `message`
```

با تغییر کد واقعی، Rule کهنه نمی‌شود.

## ۵.۴ الگوی لیست ممنوعیت‌ها

برای Always Rule امنیتی:

```markdown
---
description: ممنوعیت‌های امنیتی پروژه
alwaysApply: true
---

- Secret، کلید API و رمز را Commit نکن
- `.env` را چاپ یا در Markdown نگذار
- `eval` روی ورودی کاربر ممنوع
- Disable کردن TLS verification ممنوع مگر در تست ایزولهٔ صریح
```

## ۵.۵ الگوی Workflow کوتاه (مراقب باشید)

اگر Workflow از چند گام و شاخه فراتر رفت، آن را Skill کنید. Rule فقط برای Workflow خیلی کوتاه:

```markdown
---
description: تحلیل سریع اپ هنگام درخواست performance
alwaysApply: false
---

وقتی کاربر تحلیل performance می‌خواهد:

1. `npm run dev` را در نظر بگیر / اجرا کن
2. لاگ کنسول و Network را مرور کن
3. ۳ پیشنهاد مشخص با اولویت بده
```

## ۵.۶ جداسازی User و Project

| محتوا | محل |
|-------|-----|
| «پاسخ کوتاه بده» | User Rules |
| «Stack ما Nest + Prisma است» | Project |
| «هرگز force push به main» | Project (+ ترجیحاً Hook) |

ترجیحات شخصی را در Git تیم نریزید مگر توافق تیمی باشد.

## ۵.۷ نگهداری

- وقتی Agent یک اشتباه را ۳ بار تکرار کرد → همان را Rule کنید
- بعد از تغییر معماری بزرگ → Rules مرتبط را به‌روز یا حذف کنید
- Owner ذهنی برای هر فایل داشته باشید
- Rule مرده (دیگر درست نیست) را نگه ندارید؛ Context را آلوده می‌کند

## ۵.۸ هماهنگی با Linter

آنچه ESLint/Prettier/Ruff اجباری می‌کند را دوباره در Rule تکرار نکنید مگر:

- Agent مکرراً از ابزارها دور می‌زند؛ یا
- قانون معنایی است که Linter نمی‌فهمد (مثلاً مرز ماژول دامنه).

## ۵.۹ تمرین

برای یک Monorepo با `apps/web` و `apps/api` سه Rule طراحی کنید: هسته، UI، API. Frontmatter هر کدام را بنویسید.

## ۵.۱۰ جمع‌بندی و گام بعد

Rule خوب ماژولار، مثالی و ارجاع‌محور است. در فصل بعد اشتباهات رایج و AGENTS.md / Team Rules را می‌بینید.

**قبلی:** [فرمت Rule](04-writing-rules-format-and-frontmatter.md)  
**بعدی:** [اشتباهات، AGENTS.md و Team](06-rules-mistakes-agents-md-and-team.md)
