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

# ۹. Scripts، Assets و مهاجرت از Rule/Command

**هدف یادگیری:** Skill را با اسکریپت و دارایی تکمیل کنید و Rule/Commandهای قدیمی را درست مهاجرت دهید.

**پیش‌نیاز:** [فصل ۸](08-skill-patterns-disclosure-and-invocation.md)

**خروجی پایان فصل:** یک Skill با `scripts/` کارا و آگاهی از `/migrate-to-skills` داشته باشید.

---

## ۹.۱ چرا Script داخل Skill؟

- قطعی‌تر از کد تولیدشدهٔ لحظه‌ای
- صرفه‌جویی توکن (کد در Context تکرار نمی‌شود)
- یکسان‌سازی بین اعضا و Sessionها

در `SKILL.md` روشن کنید Agent باید Script را **اجرا** کند یا فقط به‌عنوان مرجع **بخواند**.

```markdown
## Utility scripts

**validate.py**: check package layout
`python scripts/validate.py`

**deploy.sh**: deploy to an environment
`scripts/deploy.sh staging`
```

مسیرها نسبی از ریشهٔ Skill و با `/`.

## ۹.۲ پوشه‌های اختیاری

| پوشه | کاربرد |
|------|--------|
| `scripts/` | کد اجرایی |
| `references/` | مستند عمیق on-demand |
| `assets/` | Template، JSON نمونه، تصویر |

اسکریپت باید پیام خطای مفید بدهد و Dependencyها را در متن Skill ذکر کند (`python3`، `jq`، …).

## ۹.۳ مثال کامل کوچک

```text
code-review/
  SKILL.md
  STANDARDS.md
  examples.md
```

```markdown
---
name: code-review
description: Review code for quality, security, and maintainability following team standards. Use when reviewing pull requests, examining code changes, or when the user asks for a code review.
---

# Code Review

1. Check correctness and edge cases
2. Verify security basics for this stack
3. Assess readability and tests

## Feedback format
- Critical: must fix before merge
- Suggestion: consider improving
- Nice to have: optional

## Additional resources
- [STANDARDS.md](STANDARDS.md)
- [examples.md](examples.md)
```

## ۹.۴ مهاجرت با `/migrate-to-skills`

در Agent Chat: `/migrate-to-skills`

تبدیل می‌شود:

- Dynamic rules (بدون always و بدون globs) → Skill معمولی
- Slash commands → Skill با `disable-model-invocation: true`

تبدیل نمی‌شود:

- Always rules و Glob rules
- User Rules

بعد از مهاجرت، فایل‌های تولیدشده در `.cursor/skills/` را بازبینی کنید؛ Description و نام را بهبود دهید.

## ۹.۵ Personal Skills و Cloud

- `~/.cursor/skills/` محلی است مگر Sync Skills for Cloud Agents.
- برای اشتراک تیمی: Plugin / Team Marketplace؛ Sync شخصی ≠ اشتراک تیمی.
- Project skills داخل Git بهترین گزینه برای تیم و Cloud Agent پروژه است.

## ۹.۶ چک‌لیست نهایی Skill

### کیفیت هسته

- [ ] Description مشخص با WHAT + WHEN و سوم‌شخص
- [ ] `name` = نام پوشه
- [ ] بدنه مختصر؛ جزئیات در references
- [ ] اصطلاحات یکدست؛ مثال عینی

### ساختار

- [ ] لینک‌ها یک‌سطح
- [ ] مسیرها با `/`
- [ ] در صورت Script: وابستگی‌ها و خطای واضح

### فراخوانی

- [ ] آیا auto-invoke مطلوب است یا باید disable شود؟
- [ ] آیا `paths` لازم است؟

## ۹.۷ تمرین

Skill `deploy-app` بسازید با `scripts/validate.py` فرضی (حتی Stub که `OK` چاپ کند) و در SKILL.md قبل از deploy اجبار به validate بگذارید.

## ۹.۸ جمع‌بندی و گام بعد

Skill بدون Script هم مفید است؛ با Script برای کارهای شکننده قدرتمند می‌شود. از اینجا وارد Hooks می‌شوید: لایهٔ اجبار و رویداد.

**قبلی:** [الگوهای Skill](08-skill-patterns-disclosure-and-invocation.md)  
**بعدی:** [نوشتن Hook](10-writing-hooks-events-and-hooks-json.md)
