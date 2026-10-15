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

# ۲. مسیرها، Scope و نحوهٔ کشف توسط Cursor

**هدف یادگیری:** بدانید هر فایل کجا باید باشد تا پروژه، کاربر، تیم یا Cloud آن را ببیند.

**پیش‌نیاز:** [فصل ۱](01-mental-model-three-mechanisms.md)

**خروجی پایان فصل:** برای هر Rule/Skill/Hook محل صحیح و دامنهٔ اثر را انتخاب کنید.

---

## ۲.۱ چهار سطح Scope

| Scope | معنی | اشتراک |
|-------|------|--------|
| User | فقط ماشین شما | معمولاً خیر |
| Project | داخل ریپو | با Git بله |
| Team | از Dashboard تیم | بله (سازمانی) |
| Enterprise | سیاست اجباری سازمان | بله |

ترجیح عملی: استاندارد محصول → Project؛ سلیقهٔ شخصی → User؛ Compliance → Team/Enterprise.

## ۲.۲ مسیرهای Rule

| نوع | مسیر / محل | یادداشت |
|-----|------------|---------|
| Project Rules | `.cursor/rules/*.mdc` | فقط `.mdc`؛ فایل `.md` معمولی نادیده گرفته می‌شود |
| پوشه‌بندی | `.cursor/rules/frontend/*.mdc` | مجاز |
| AGENTS.md | ریشه یا زیرپوشه‌ها | بدون Frontmatter؛ ساده |
| User Rules | Customize → Rules | برای همهٔ پروژه‌های شما در Agent Chat |
| Team Rules | Dashboard | Team/Enterprise |

نکته: User Rules روی Inline Edit (`Ctrl+K`) اعمال نمی‌شوند؛ روی Agent Chat اعمال می‌شوند. Rules روی Tab Completion اثر ندارند.

## ۲.۳ مسیرهای Skill

Cursor این مسیرها را کشف می‌کند:

| مسیر | دامنه |
|------|-------|
| `.cursor/skills/` | پروژه |
| `.agents/skills/` | پروژه |
| `~/.cursor/skills/` | کاربر |
| `~/.agents/skills/` | کاربر |
| `.claude/skills/`، `.codex/skills/` و معادل‌های home | سازگاری با ابزارهای دیگر |

هر Skill یک پوشه با `SKILL.md` است:

```text
.cursor/skills/
  deploy-app/
    SKILL.md
    scripts/
    references/
    assets/
```

### Monorepo و تودرتویی

- می‌توانید skills را در زیرپوشه دسته‌بندی کنید؛ هویت Skill از پوشه‌ای است که `SKILL.md` دارد.
- پوشهٔ `.cursor/skills/` داخل مثلاً `apps/web/` نیز کشف می‌شود و به‌طور خودکار به فایل‌های همان شاخه Scope می‌شود.

**مهم:** هرگز Skill شخصی را در `~/.cursor/skills-cursor/` نسازید؛ آن مسیر برای Skillهای داخلی Cursor است.

## ۲.۴ مسیرهای Hook

| نوع | پیکربندی | اسکریپت‌ها |
|-----|----------|------------|
| Project | `.cursor/hooks.json` | معمولاً `.cursor/hooks/*` |
| User | `~/.cursor/hooks.json` | معمولاً `~/.cursor/hooks/*` |

تفاوت مسیر نسبی حیاتی است:

- Project از ریشهٔ پروژه اجرا می‌شود → `"command": ".cursor/hooks/format.sh"`
- User از `~/.cursor/` اجرا می‌شود → `"command": "./hooks/format.sh"`

Cloud Agents هوک‌های **پروژه** (و در Enterprise، Team/Enterprise) را اجرا می‌کنند؛ هوک سطح User روی VM ابری در دسترس نیست.

## ۲.۵ نحوهٔ کشف و اعمال

### Rules

بر اساس Frontmatter:

| alwaysApply | description | globs | رفتار |
|-------------|-------------|-------|--------|
| true | — | — | همیشه |
| false | — | دارد | وقتی فایل مطابق در Context است |
| false | دارد | ندارد | Agent بر اساس Description می‌کشد |
| false | ندارد | ندارد | فقط با `@rule-name` دستی |

### Skills

- در شروع، فهرست Skillها با Description به Agent ارائه می‌شود.
- فراخوانی دستی: `/skill-name` در Chat.
- با `disable-model-invocation: true` فقط دستی.
- با `paths` فقط وقتی فایل‌های مطابق در کار هستند Surface می‌شود.
- می‌توان Skill را به‌عنوان Custom Mode برای کل Session نگه داشت (`Alt+Enter` در Windows).

### Hooks

- Cursor فایل `hooks.json` را Watch می‌کند و معمولاً با Save دوباره بارگذاری می‌کند.
- اگر بار نشد، Restart IDE.
- همهٔ منابع منطبق ممکن است اجرا شوند؛ در تعارض، منبع با اولویت بالاتر برندهٔ Merge است.

## ۲.۶ دیدن وضعیت در UI

در Sidebar بخش **Customize**:

- Rules: فهرست، نوع اعمال، وضعیت
- Skills: کشف‌شده از پروژه/پلاگین/کاربر
- برای Hook: تب/کانال **Hooks** در تنظیمات یا Output برای Debug

## ۲.۷ Sync و Cloud (خلاصه)

- Project Skills/Rules/Hooks که در Git هستند معمولاً با Cloud Agent پروژه می‌آیند (با محدودیت Eventها برای Hook).
- Personal skills در `~/.cursor/skills/` به‌صورت پیش‌فرض روی Cloud نیستند مگر Sync Skills for Cloud Agents را روشن کنید.
- `~/.agents/skills/` به Cloud کپی نمی‌شود.

جزئیات امنیتی در [فصل ۱۴](14-security-governance-and-team-distribution.md).

## ۲.۸ چک‌لیست انتخاب محل

- [ ] آیا تیم باید همان رفتار را ببیند؟ → Project + Git
- [ ] آیا سلیقهٔ شخصی است؟ → User
- [ ] آیا باید روی Cloud Agent هم باشد؟ → داخل ریپو (نه فقط home)
- [ ] آیا Windows و Linux هر دو کار می‌کنند؟ → برای Hook اسکریپت Cross-platform یا Node

## ۲.۹ جمع‌بندی و گام بعد

محل اشتباه = رفتار نامرئی. قبل از نوشتن محتوا، Scope و مسیر را قفل کنید.

**قبلی:** [مدل ذهنی](01-mental-model-three-mechanisms.md)  
**بعدی:** [ماتریس تصمیم](03-decision-matrix-when-to-use-which.md)
