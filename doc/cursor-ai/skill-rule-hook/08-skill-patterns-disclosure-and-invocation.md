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

# ۸. الگوهای Skill، Progressive Disclosure و فراخوانی

**هدف یادگیری:** محتوای Skill را با الگوهای اثبات‌شده بنویسید و Context را بهینه نگه دارید.

**پیش‌نیاز:** [فصل ۷](07-writing-skills-structure-and-description.md)

**خروجی پایان فصل:** بتوانید Template، Workflow، Examples و Feedback Loop را در Skill پیاده کنید.

---

## ۸.۱ Progressive Disclosure

```text
SKILL.md          → همیشه (وقتی Skill انتخاب شد)
references/*.md   → فقط وقتی Agent لینک را دنبال کرد
scripts/*         → وقتی اجرا لازم شد
assets/*          → وقتی کپی/استفاده لازم شد
```

لینک‌ها را یک سطح نگه دارید؛ زنجیرهٔ تودرتوی عمیق ممکن است ناقص خوانده شود.

```markdown
## Additional resources
- API کامل: [references/api.md](references/api.md)
- مثال‌ها: [references/examples.md](references/examples.md)
```

## ۸.۲ الگوی Template

وقتی فرمت خروجی ثابت است:

```markdown
## Report structure

Use this template:

# [Analysis Title]

## Executive summary
[One paragraph]

## Key findings
- Finding with evidence

## Recommendations
1. Actionable item
```

## ۸.۳ الگوی Examples

وقتی کیفیت به دیدن نمونه وابسته است (مثل Commit Message):

```markdown
## Commit message format

**Example 1**
Input: Added user authentication with JWT
Output:
feat(auth): implement JWT-based authentication

Add login endpoint and token validation middleware
```

## ۸.۴ الگوی Workflow + Checklist

```markdown
## Form filling workflow

Copy and track:

- [ ] Analyze the form
- [ ] Create field mapping
- [ ] Validate mapping
- [ ] Fill the form
- [ ] Verify output

### Step 1 — Analyze
Run: `python scripts/analyze_form.py input.pdf`
```

## ۸.۵ الگوی Conditional

```markdown
1. Determine modification type:
   - Creating new content? → Creation workflow
   - Editing existing? → Editing workflow
```

شاخه‌ها را واضح بنویسید تا Agent مسیر اشتباه نرود.

## ۸.۶ الگوی Feedback Loop

برای کارهای کیفیت‌حساس:

```markdown
1. Make edits
2. Validate: `python scripts/validate.py output/`
3. If validation fails, fix and re-run
4. Only proceed when validation passes
```

## ۸.۷ اصطلاحات یکدست و گزینه‌های کم

- یک واژه را در کل Skill ثابت نگه دارید (مثلاً همیشه «API endpoint»).
- به‌جای فهرست طولانی ابزارها، یک پیش‌فرض + یک Escape Hatch بدهید:

```markdown
Use pdfplumber for text extraction.
For scanned PDFs needing OCR, use pdf2image with pytesseract instead.
```

## ۸.۸ نام‌گذاری

| خوب | بد |
|-----|-----|
| `processing-pdfs` | `helper` |
| `analyzing-spreadsheets` | `utils` |
| `add-api-endpoint` | `tools` |

## ۸.۹ Anti-Patternهای محتوا

- توضیح چیزهایی که Agent از قبل می‌داند (توکن‌سوز)
- اطلاعات تاریخ‌مصرف‌دار بدون بخش Legacy
- مسیر Windows با بک‌اسلش در دستورات (`scripts\a.py`)؛ از `/` استفاده کنید
- کپی کامل Reference داخل SKILL.md

## ۸.۱۰ تمرین

Skill `code-review` را طوری اسکلت کنید که Checklist در SKILL.md باشد و استانداردهای طولانی در `STANDARDS.md` لینک شوند.

## ۸.۱۱ جمع‌بندی و گام بعد

الگو درست = تکرارپذیری. فصل بعد Scripts، Assets و مهاجرت را پوشش می‌دهد.

**قبلی:** [ساختار Skill](07-writing-skills-structure-and-description.md)  
**بعدی:** [Scripts، Assets و Migration](09-skills-scripts-assets-and-migration.md)
