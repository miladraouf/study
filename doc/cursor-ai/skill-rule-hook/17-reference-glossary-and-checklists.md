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

# ۱۷. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مراجعهٔ سریع هنگام نوشتن یا Debug بدون مرور همهٔ فصل‌ها.

**پیش‌نیاز:** هیچ؛ برای یادگیری مفهومی از [فهرست](00-README.md) شروع کنید.

**خروجی پایان فصل:** چک‌لیست‌های قابل‌چاپ برای Rule، Skill و Hook.

---

## ۱۷.۱ واژه‌نامه

| اصطلاح | معنی کوتاه |
|--------|------------|
| Rule | دستورالعمل Context پایدار برای Agent |
| Skill | بستهٔ Workflow با `SKILL.md` |
| Hook | قلاب رویداد با JSON stdin/stdout |
| Frontmatter | متادیتای YAML بالای فایل |
| Glob / paths | الگوی مسیر فایل برای Scope |
| alwaysApply | اعمال همیشگی Rule |
| disable-model-invocation | Skill فقط با `/name` |
| matcher | Regex فیلتر Event هوک |
| failClosed | Block در صورت شکست Hook |
| AGENTS.md | راهنمای ساده بدون Metadata |
| Progressive Disclosure | بارگذاری تدریجی جزئیات Skill |
| Team Rules | قواعد سازمانی از Dashboard |
| Custom Mode | نگه‌داشتن Skill برای کل Session |

## ۱۷.۲ مسیرها یک‌نگاه

```text
Rules:   .cursor/rules/*.mdc
Skills:  .cursor/skills/<name>/SKILL.md
         .agents/skills/<name>/SKILL.md
         ~/.cursor/skills/<name>/SKILL.md
Hooks:   .cursor/hooks.json + .cursor/hooks/*
         ~/.cursor/hooks.json + ~/.cursor/hooks/*
```

هرگز Skill شخصی در `~/.cursor/skills-cursor/`.

## ۱۷.۳ ماتریس انتخاب ۳۰ ثانیه‌ای

```text
اجبار اجرایی قبل/بعد Tool؟ → Hook
چک‌لیست چندمرحله‌ای گاه‌به‌گاه؟ → Skill
قید پایدار/فایلی؟ → Rule
```

## ۱۷.۴ چک‌لیست Rule

- [ ] `.mdc` در `.cursor/rules/`
- [ ] Frontmatter با حالت اعمال درست
- [ ] یک دغدغه؛ کوتاه؛ مثال یا `@file`
- [ ] بدون Secret؛ بدون تناقض
- [ ] Always فقط برای هسته/امنیت

## ۱۷.۵ چک‌لیست Skill

- [ ] پوشه + `name` هم‌نام
- [ ] Description سوم‌شخص WHAT+WHEN
- [ ] بدنه مختصر؛ references یک‌سطح
- [ ] تصمیم auto در برابر `/only`
- [ ] `paths` در صورت نیاز
- [ ] Scriptها با `/` و خطای واضح

## ۱۷.۶ چک‌لیست Hook

- [ ] مسیر Project/User درست
- [ ] Event باریک
- [ ] JSON معتبر روی stdout
- [ ] Exit ۰/۲ درست؛ failClosed آگاهانه
- [ ] Matcher ساده یا فیلتر اسکریپت
- [ ] Runtime روی PATH
- [ ] برای Cloud: Command + در ریپو
- [ ] تست با Trigger واقعی

## ۱۷.۷ فرمان‌ها / Skillهای کمکی Cursor

| دستور | کار |
|-------|-----|
| `/create-rule` | ساخت Rule |
| `/create-skill` | ساخت Skill |
| `/create-hook` | ساخت Hook |
| `/migrate-to-skills` | مهاجرت Dynamic Rule و Slash Command |

## ۱۷.۸ Exit Code و permission

| مقدار | معنی |
|-------|------|
| exit `0` | موفق |
| exit `2` | Block |
| دیگر غیرصفر | شکست؛ پیش‌فرض fail-open |
| `allow` / `ask` / `deny` | تصمیم دسترسی |

## ۱۷.۹ لینک مستندات رسمی

- [Rules](https://cursor.com/docs/rules.md)
- [Skills](https://cursor.com/docs/skills.md)
- [Hooks](https://cursor.com/docs/hooks.md)
- [Skills help](https://cursor.com/help/customization/skills.md)

## ۱۷.۱۰ نقشهٔ برگشت به فصل‌ها

| موضوع | فصل |
|-------|-----|
| مدل ذهنی | [۱](01-mental-model-three-mechanisms.md) |
| مسیرها | [۲](02-locations-scopes-and-discovery.md) |
| انتخاب سازوکار | [۳](03-decision-matrix-when-to-use-which.md) |
| نوشتن Rule | [۴](04-writing-rules-format-and-frontmatter.md)–[۶](06-rules-mistakes-agents-md-and-team.md) |
| نوشتن Skill | [۷](07-writing-skills-structure-and-description.md)–[۹](09-skills-scripts-assets-and-migration.md) |
| نوشتن Hook | [۱۰](10-writing-hooks-events-and-hooks-json.md)–[۱۲](12-hook-recipes-windows-and-cloud.md) |
| معماری و امنیت | [۱۳](13-composing-rules-skills-hooks.md)–[۱۴](14-security-governance-and-team-distribution.md) |
| Debug | [۱۵](15-debugging-performance-anti-patterns.md) |
| تمرین | [۱۶](16-hands-on-labs-and-expert-projects.md) |

---

**قبلی:** [آزمایشگاه‌ها](16-hands-on-labs-and-expert-projects.md)  
**فهرست:** [00-README](00-README.md)
