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

# ۷. نوشتن Skill: ساختار پوشه، `SKILL.md` و Description

**هدف یادگیری:** یک Skill معتبر با Frontmatter درست و Description قابل‌کشف بسازید.

**پیش‌نیاز:** [فصل ۳](03-decision-matrix-when-to-use-which.md) و آشنایی با Rules از فصل‌های ۴–۶

**خروجی پایان فصل:** پوشهٔ Skill + `SKILL.md` با `name`/`description` استاندارد داشته باشید.

---

## ۷.۱ ساختار پوشه

```text
.cursor/skills/deploy-app/
  SKILL.md                 # الزامی
  scripts/                 # اختیاری
  references/              # اختیاری
  assets/                  # اختیاری
```

مسیرهای جایگزین: `.agents/skills/`، یا سطح کاربر `~/.cursor/skills/`.

`name` در Frontmatter باید با نام پوشهٔ حاوی `SKILL.md` یکی باشد: حروف کوچک، عدد، خط تیره؛ حداکثر ۶۴ کاراکتر.

## ۷.۲ اسکلت `SKILL.md`

```markdown
---
name: deploy-app
description: Deploy the application to staging or production. Use when the user mentions deploy, release, or environments.
---

# Deploy App

## Instructions

1. Run `python scripts/validate.py`
2. Run `scripts/deploy.sh <environment>` where environment is `staging` or `production`
3. Report the deployment URL and any errors

## Additional resources

- Details: [references/REFERENCE.md](references/REFERENCE.md)
```

## ۷.۳ فیلدهای Frontmatter

| فیلد | الزامی | نقش |
|------|--------|-----|
| `name` | بله | شناسه؛ برابر نام پوشه |
| `description` | بله | کشف خودکار؛ WHAT + WHEN |
| `paths` | خیر | محدودسازی به Glob فایل‌ها |
| `disable-model-invocation` | خیر | اگر true فقط با `/name` |
| `icon` / `color` | خیر | ظاهر Custom Mode |
| `metadata` | خیر | کلید-مقدار آزاد |

فیلد قدیمی `globs` هنوز ممکن است کار کند؛ برای Skill جدید از `paths` استفاده کنید.

## ۷.۴ هنر Description

Description به System Prompt تزریق می‌شود؛ کیفیت کشف Skill به آن وابسته است.

قوانین:

1. سوم‌شخص بنویسید («Extracts PDF…» نه «I can…»).
2. WHAT و WHEN را هر دو بیاورید.
3. واژه‌های Trigger کاربر را بگنجانید.
4. مبهم ننویسید.

```yaml
# خوب
description: Extract text and tables from PDF files, fill forms, merge documents. Use when working with PDFs, forms, or document extraction.

# بد
description: Helps with documents
```

نمونه‌های بیشتر:

```yaml
description: Generate descriptive commit messages by analyzing git diffs. Use when the user asks for commit message help or reviewing staged changes.

description: Review code for quality, security, and maintainability following team standards. Use when reviewing PRs, code changes, or when the user asks for a code review.
```

## ۷.۵ اصول نگارش بدنه

1. **مختصر:** Agent از قبل هوشمند است؛ فقط دانش اختصاصی پروژه را بنویسید.
2. **زیر حدود معقول طول** برای `SKILL.md` (هدف عملی: خیلی کوتاه‌تر از ۵۰۰ خط؛ جزئیات را به `references/` ببرید).
3. Progressive Disclosure: لینک یک‌سطحی از SKILL.md به فایل‌های جانبی.
4. درجهٔ آزادی را با شکنندگی کار تنظیم کنید:
   - بالا: راهنمای متنی (Code Review)
   - متوسط: Template
   - پایین: اسکریپت اجباری (Migration)

## ۷.۶ `paths` و Scope

```markdown
---
name: react-component-patterns
description: Conventions for React components in this codebase. Use when editing React components or TSX files.
paths:
  - "**/*.tsx"
  - "packages/ui/**/*.ts"
---
```

یا رشتهٔ ویرگول‌دار. Skillهای داخل `apps/web/.cursor/skills/` بدون `paths` هم به همان شاخه Scope می‌شوند.

## ۷.۷ فراخوانی دستی در برابر خودکار

| حالت | تنظیم |
|------|--------|
| خودکار وقتی مرتبط است | پیش‌فرض |
| فقط `/skill-name` | `disable-model-invocation: true` |
| کل Session | Custom Mode از روی Skill (`Alt+Enter`) |

برای عملیات خطرناک یا نادر، disable-model-invocation منطقی است.

## ۷.۸ ساخت با `/create-skill`

در Chat: `/create-skill` و هدف، محل (personal/project)، Triggerها و قالب خروجی را بگویید. خروجی را Critic کنید؛ Description را خودتان سخت‌گیرانه بازبینی کنید.

## ۷.۹ تمرین

Skill به نام `add-api-endpoint` با Description انگلیسی سوم‌شخص بنویسید که Triggerهای «endpoint»، «route»، «controller» را داشته باشد و سه گام سطح‌بالا در بدنه بیاورد.

## ۷.۱۰ جمع‌بندی و گام بعد

پوشه + name هم‌نام + Description غنی = کشف‌پذیری. فصل بعد الگوهای محتوایی Skill را عمیق می‌کند.

**قبلی:** [اشتباهات Rule](06-rules-mistakes-agents-md-and-team.md)  
**بعدی:** [الگوهای Skill](08-skill-patterns-disclosure-and-invocation.md)
