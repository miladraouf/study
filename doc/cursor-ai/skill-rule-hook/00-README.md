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

# راهنمای نوشتن Skill، Rule و Hook؛ از صفر تا Expert

این مجموعه آموزش می‌دهد چطور در Cursor سه لایهٔ سفارشی‌سازی پایدار بسازید: **Rule** (قواعد همیشگی یا شرطی)، **Skill** (گردش‌کار تخصصی بسته‌بندی‌شده)، و **Hook** (کنترل و اتوماسیون در چرخهٔ عمر Agent). تمرکز روی «چطور بنویسیم»، نه فقط «چیست».

> Rule به Agent می‌گوید **چه چیزی همیشه/در این فایل‌ها درست است**. Skill می‌گوید **این کار تخصصی را چطور انجام بده**. Hook می‌گوید **این رویداد را قبل/بعد از اجرا بررسی، مسدود، تغییر یا دنبال کن**.

برای تصویر کلی Cursor به مجموعهٔ [راهنمای Cursor](../cursor/00-README.md) مراجعه کنید؛ این مجموعه عمیق‌تر روی نوشتن همین سه سازوکار تمرکز دارد.

## ۱. در یک نگاه

در یک تیم بالغ معمولاً:

1. چند Rule کوتاه در `.cursor/rules/*.mdc` استاندارد کد و ممنوعیت‌ها را ثابت می‌کند.
2. چند Skill در `.cursor/skills/*/SKILL.md` (یا `.agents/skills/`) جریان‌هایی مثل Release، Review یا Incident را بسته‌بندی می‌کند.
3. یک یا چند Hook در `.cursor/hooks.json` کارهایی مثل Format بعد از Edit، Gate فرمان‌های خطرناک، یا Audit را اجرا می‌کند.
4. ترجیحات شخصی در User Rules می‌ماند؛ استاندارد محصول در Git نسخه‌بندی می‌شود.

سه پرسش قبل از هر فایل جدید:

- آیا این **قید پایدار** است (Rule)، **دستورالعمل چندمرحله‌ای گاه‌به‌گاه** است (Skill)، یا باید **اجباری و غیرقابل‌دور زدن** باشد (Hook)؟
- دامنهٔ آن **پروژه** است یا **کاربر**؟
- آیا باید **همیشه** در Context باشد، یا فقط وقتی مرتبط است؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی Rule / Skill / Hook و ماتریس انتخاب؛
- مسیرها، Scope (دامنه)، Discovery (کشف)، Frontmatter و قالب فایل؛
- الگوهای نگارش، مثال کامل، اشتباهات رایج؛
- Matchers، JSON I/O، Command Hook در برابر Prompt Hook؛
- ترکیب لایه‌ها، امنیت، توزیع تیمی، Cloud Agents، عیب‌یابی؛
- آزمایشگاه عملی و مرجع فشرده.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل Agent Mode، MCP، Subagents و Cloud Agents به‌عنوان محصول جدا؛
- Plugin Marketplace و ساخت `.cursor-plugin` کامل (جز اشاره به توزیع)؛
- سیاست‌های Enterprise Dashboard به‌جز آنچه برای Rule/Hook تیمی لازم است.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی: Rule، Skill و Hook چه نقشی دارند](01-mental-model-three-mechanisms.md)
2. [مسیرها، Scope و نحوهٔ کشف توسط Cursor](02-locations-scopes-and-discovery.md)
3. [ماتریس تصمیم: کدام سازوکار را انتخاب کنیم](03-decision-matrix-when-to-use-which.md)

خروجی این سطح: می‌توانید برای هر نیاز تیمی بگویید Rule است، Skill است، Hook است، یا ترکیب آن‌ها — و محل درست فایل را بدانید.

### سطح دوم: Daily Use — Rules

4. [نوشتن Rule: فرمت `.mdc` و Frontmatter](04-writing-rules-format-and-frontmatter.md)
5. [الگوهای Rule، مثال‌ها و سازمان‌دهی پوشه](05-rule-patterns-examples-and-organization.md)
6. [اشتباهات Rule، AGENTS.md و Team Rules](06-rules-mistakes-agents-md-and-team.md)

خروجی این سطح: یک مجموعهٔ Rule کوتاه، scoped و قابل‌نگهداری برای پروژه می‌نویسید.

### سطح سوم: Intermediate — Skills

7. [نوشتن Skill: ساختار پوشه، `SKILL.md` و Description](07-writing-skills-structure-and-description.md)
8. [الگوهای Skill، Progressive Disclosure و فراخوانی](08-skill-patterns-disclosure-and-invocation.md)
9. [Scripts، Assets، Paths و مهاجرت از Rule/Command](09-skills-scripts-assets-and-migration.md)

خروجی این سطح: یک Skill پروژه با Description خوب، بدنهٔ مختصر و در صورت نیاز فایل‌های جانبی می‌سازید.

### سطح چهارم: Intermediate — Hooks

10. [نوشتن Hook: رویدادها و `hooks.json`](10-writing-hooks-events-and-hooks-json.md)
11. [Command در برابر Prompt، Matcher و JSON I/O](11-command-prompt-matchers-and-io.md)
12. [دستورهای عملی Hook، Windows و Cloud](12-hook-recipes-windows-and-cloud.md)

خروجی این سطح: یک Hook واقعی می‌نویسید، تست می‌کنید و می‌دانید کدام Event و کدام فیلد خروجی درست است.

### سطح پنجم: Advanced و Expert

13. [ترکیب Rule + Skill + Hook در معماری تیم](13-composing-rules-skills-hooks.md)
14. [امنیت، Governance و توزیع تیمی](14-security-governance-and-team-distribution.md)
15. [عیب‌یابی، Performance و Anti-Patternها](15-debugging-performance-anti-patterns.md)
16. [آزمایشگاه‌های عملی و پروژه‌های Expert](16-hands-on-labs-and-expert-projects.md)
17. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](17-reference-glossary-and-checklists.md)

خروجی این سطح: یک پشتهٔ سفارشی‌سازی پایدار برای تیم طراحی، امن‌سازی و نگهداری می‌کنید.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۱۷ را به‌ترتیب بخوانید. بعد از فصل ۶، ۹ و ۱۲ حتماً فایل واقعی بسازید؛ فصل ۱۶ را بدون تمرین رد نکنید.

### مسیر سریع «فقط Rule»

`01 → 02 → 03 → 04 → 05 → 06 → 17`

### مسیر سریع «فقط Skill»

`01 → 02 → 03 → 07 → 08 → 09 → 17`

### مسیر سریع «فقط Hook»

`01 → 02 → 03 → 10 → 11 → 12 → 17`

### مسیر Team Lead / Platform

`01 → 03 → 05 → 08 → 12 → 13 → 14 → 16`

## ۵. پیش‌نیازها

- Cursor نصب‌شده و دسترسی به Agent Chat؛
- آشنایی ابتدایی با Markdown و YAML Frontmatter؛
- برای Hook: توانایی اجرای اسکریپت Shell یا PowerShell/Node روی سیستم خود؛
- ترجیحاً یک ریپوی واقعی برای تمرین (نه فقط خواندن).

## ۶. قراردادهای این مجموعه

- اصطلاحات فنی انگلیسی می‌مانند و معنی فارسی در پرانتز می‌آید: Rule (قاعده)، Skill (مهارت/بستهٔ گردش‌کار)، Hook (قلاب رویداد).
- مسیرها و بلوک‌های کد LTR هستند.
- مثال‌ها عمداً کوتاه و قابل‌کپی‌اند؛ جزئیات عمیق در همان فصل سرفصل است.
- ابزارهای کمکی Cursor: `/create-rule`، `/create-skill`، `/create-hook`، `/migrate-to-skills`.

## ۷. مراجع رسمی

- [Rules](https://cursor.com/docs/rules.md)
- [Skills](https://cursor.com/docs/skills.md)
- [Hooks](https://cursor.com/docs/hooks.md)
- [Skills help](https://cursor.com/help/customization/skills.md)

---

**شروع یادگیری:** [فصل ۱ — مدل ذهنی](01-mental-model-three-mechanisms.md)
