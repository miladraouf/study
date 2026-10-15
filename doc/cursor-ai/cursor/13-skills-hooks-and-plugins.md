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

# ۱۳. Skills، Hooks و Plugins

**هدف یادگیری:** گردش‌کارهای تکراری را با Skills بسته‌بندی کنید، نقاط کنترل را با Hooks بگذارید، و اکوسیستم Plugins را بشناسید.

**پیش‌نیاز:** [فصل ۱۰](10-rules-and-project-conventions.md) و [فصل ۱۲](12-mcp-servers-and-external-tools.md)

**خروجی پایان فصل:** یک Skill پروژه بسازید و جای Hookهای حیاتی را بدانید.

---

## ۱۳.۱ Skills چیست؟

Agent Skills بسته‌های دانش و گردش‌کار قابل‌حمل هستند که به Agent یاد می‌دهند کار تخصصی را چطور انجام دهد. می‌توانند شامل `SKILL.md`، اسکریپت، مرجع و Asset باشند.

منبع: [Skills docs](https://cursor.com/docs/skills.md).

### کشف خودکار از مسیرها

| مسیر | دامنه |
|------|-------|
| `.agents/skills/` | پروژه |
| `.cursor/skills/` | پروژه |
| `~/.agents/skills/` | کاربر |
| `~/.cursor/skills/` | کاربر |

سازگاری با مسیرهای `.claude/skills` و `.codex/skills` نیز وجود دارد.

### فراخوانی

- خودکار وقتی Agent تشخیص دهد مرتبط است
- دستی با `/skill-name` در Chat

## ۱۳.۲ ساختار یک Skill

```text
.cursor/skills/deploy-app/
  SKILL.md
  scripts/
  references/
  assets/
```

نمونهٔ Frontmatter:

```markdown
---
name: deploy-app
description: استقرار اپ روی staging/production. وقتی کاربر از deploy می‌گوید استفاده کن.
paths:
  - "apps/web/**"
---

# Deploy App

1. ابتدا scripts/validate.py را اجرا کن
2. سپس scripts/deploy.sh <environment>
...
```

فیلدهای مهم: `name`، `description`، `paths`، `disable-model-invocation`.

## ۱۳.۳ Skills در مقابل Rules

| | Rules | Skills |
|--|-------|--------|
| نقش | قیود و استاندارد | گردش‌کار تخصصی |
| بارگذاری | اغلب شرطی/همیشگی | Progressive / در صورت نیاز |
| مناسب | «هرگز any ننویس» | «چطور Release کنیم» |

اگر چیزی همیشه باید اعمال شود → Rule  
اگر یک دستورالعمل چندمرحله‌ای گاه‌به‌گاه است → Skill

برای مهاجرت Rule/Commandهای قدیمی: `/migrate-to-skills`.

## ۱۳.۴ Skills توکار Cursor (نمونه)

مثال‌ها: `/create-rule`، `/create-skill`، `/create-hook`، `/canvas`، `/babysit`، `/loop`، `/review-bugbot`، `/review-security`، `/sdk` و غیره. فهرست کامل در مستند Skills به‌روز می‌شود.

## ۱۳.۵ Hooks

Hooks نقاط قلاب روی چرخهٔ عمر Agent هستند؛ مثلاً قبل از اجرای Shell، بعد از ویرایش فایل، یا رویدادهای Conversation.

پیکربندی رایج: `.cursor/hooks.json` در ریپو.

کاربردها:

- Formatter اجباری بعد از Edit
- Block کردن فرمان‌های خطرناک
- Audit و لاگ سیاستی
- حلقه‌های خوداصلاح بعد از پاسخ

Cloud Agents هوک‌های command-based ریپو را اجرا می‌کنند؛ هوک سطح User روی ماشین شما لزوماً به VM ابری نمی‌رود. جزئیات ماتریس پشتیبانی را در [Hooks docs](https://cursor.com/docs/hooks.md) ببینید.

ساخت اولیه: `/create-hook`.

## ۱۳.۶ Plugins و Marketplace

از طریق Customize / Marketplace می‌توان Plugin و MCP رسمی را نصب کرد. تیم‌ها می‌توانند Team Marketplace برای توزیع داخلی داشته باشند.

قبل از نصب سازمانی:

- منبع را بررسی کنید
- مجوز داده را بسنجید
- با سیاست MCP Allowlist هماهنگ کنید

## ۱۳.۷ الگوی عملی تیم

1. Rules هسته برای استاندارد همیشگی
2. Skills برای Release، Incident، Review تخصصی
3. Hooks برای Guardrailهای غیرقابل‌دور زدن
4. MCP برای دادهٔ زنده
5. Plugin فقط وقتی ارزش نگهداری دارد

## ۱۳.۸ تمرین

یک Skill به نام `add-api-endpoint` بسازید که:

- محل Controller/Route/Test را بداند
- قالب نام‌گذاری پروژه را اعمال کند
- فرمان تست را اجرا کند

سپس یک بار با `/add-api-endpoint` و یک بار با توصیف طبیعی امتحان کنید.

## ۱۳.۹ جمع‌بندی و گام بعد

Skills دانش اجرایی را بسته‌بندی می‌کنند؛ Hooks آن را مهار می‌کنند؛ Plugins توزیع می‌کنند. با این سه، Cursor از «چت شخصی» به «پلتفرم تیمی» نزدیک می‌شود.

**قبلی:** [MCP](12-mcp-servers-and-external-tools.md)  
**بعدی:** [Git، PR و Bugbot](14-git-pr-and-bugbot.md)
