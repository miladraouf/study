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

# ۱۵. عیب‌یابی، Performance و Anti-Patternها

**هدف یادگیری:** بفهمید چرا Rule/Skill/Hook اعمال نمی‌شود یا سیستم را کند می‌کند، و ضدالگوها را حذف کنید.

**پیش‌نیاز:** فصل‌های ۴ تا ۱۴

**خروجی پایان فصل:** یک درخت عیب‌یابی عملی برای هر سه سازوکار داشته باشید.

---

## ۱۵.۱ Rule اعمال نمی‌شود

| بررسی | اقدام |
|-------|--------|
| پسوند `.md` به‌جای `.mdc` | تغییر به `.mdc` |
| `alwaysApply: false` بدون globs و بدون description | یا Description بگذارید یا دستی `@` کنید |
| Glob اشتباه | با فایل واقعی تست کنید؛ اغلب `**/*` لازم است |
| انتظار اثر روی Tab یا Ctrl+K | Rules برای Agent Chat‌اند؛ User Rules روی Inline Edit نه |
| تناقض با Team Rule | Team اولویت دارد |
| فایل خارج از `.cursor/rules` | جابه‌جا کنید |

در Customize → Rules وضعیت را ببینید.

## ۱۵.۲ Skill کشف یا اجرا نمی‌شود

| بررسی | اقدام |
|-------|--------|
| مسیر اشتباه (`skills-cursor`) | به `.cursor/skills` یا `.agents/skills` بروید |
| `name` ≠ نام پوشه | یکسان‌سازی |
| Description ضعیف | WHAT+WHEN و Triggerها را غنی کنید |
| `disable-model-invocation: true` | باید با `/name` صدا بزنید |
| `paths` خیلی تنگ | موقتاً بردارید و تست کنید |
| فقط روی Cloud می‌خواهید ولی personal است | Sync یا به Project منتقل کنید |

## ۱۵.۳ Hook اجرا نمی‌شود / اشتباه عمل می‌کند

| بررسی | اقدام |
|-------|--------|
| مسیر نسبی Project در برابر User | جدول فصل ۲ را دوباره ببینید |
| Matcher بیش‌ازحد سخت | Matcher را حذف و دوباره اضافه کنید |
| JSON روی stdout با لاگ قاطی شده | لاگ → stderr/فایل |
| وابستگی (`jq`) نیست | نصب یا به Node بدون jq مهاجرت |
| Exit غیر ۰ باعث fail-open | منطق Exit را درست کنید؛ برای امنیت failClosed |
| Prompt hook روی Cloud | به Command تبدیل کنید |
| روی Cloud انتظار User hook | به Project منتقل کنید |

کانال Hooks Output بهترین دوست شماست.

## ۱۵.۴ مشکلات Performance

علائم: تأخیر قبل از هر Tool، هنگ بعد از هر Edit.

علل رایج:

- Hook سنگین روی Event پرتکرار بدون Matcher
- Format کل ریپو در `afterFileEdit`
- Always Rules بسیار حجیم
- تعداد زیاد Skill با بدنهٔ عظیم بدون Progressive Disclosure

درمان:

- Matcher تنگ‌تر
- کار را Async/سبک کنید یا به CI ببرید
- Rules را بشکنید و کوتاه کنید
- جزئیات Skill را به `references/` ببرید

## ۱۵.۵ Anti-Patternهای مشترک

1. **یک فایل برای همه‌چیز** — Rule+Skill+Hook در ذهن قاطی؛ در دیسک هم یک غول  
2. **Always برای سلیقهٔ شخصی** — User Rule کنید  
3. **امنیت فقط با متن** — بدون Hook/CI  
4. **ده Prompt Hook روی هر Shell** — کند، غیرقطعی، روی Cloud نیست  
5. **Description تبلیغاتی** — کشف خراب می‌شود  
6. **کپی Style Guide** — توکن می‌سوزد؛ Linter بگذارید  
7. **Hook با Side-effect مخرب بدون Review** — exfil/حذف فایل  
8. **نسخه‌بندی نکردن `.cursor/`** — تیم رفتارهای متفاوت می‌بیند  

## ۱۵.۶ حلقهٔ بهبود مستمر

```text
Agent اشتباه تکراری کرد
  → آیا قید است؟ Rule
  → آیا Workflow است؟ Skill
  → آیا باید اجبار شود؟ Hook
  → یک هفته بعد: آیا هنوز لازم است؟ حذف یا ساده‌سازی
```

هر دارایی سفارشی هزینهٔ نگهداری دارد؛ حذف شجاعت است.

## ۱۵.۷ تمرین

عمداً یک Rule با Glob غلط و یک Hook با مسیر User-style در Project بسازید، علائم را مشاهده کنید، سپس درستشان کنید و تفاوت را یادداشت کنید.

## ۱۵.۸ جمع‌بندی و گام بعد

بیشتر شکست‌ها از Scope، مسیر، Matcher یا حجم Context است نه از «مدل بد». فصل بعد آزمایشگاه عملی است.

**قبلی:** [امنیت و Governance](14-security-governance-and-team-distribution.md)  
**بعدی:** [آزمایشگاه‌ها](16-hands-on-labs-and-expert-projects.md)
