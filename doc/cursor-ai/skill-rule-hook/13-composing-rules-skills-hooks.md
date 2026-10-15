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

# ۱۳. ترکیب Rule + Skill + Hook در معماری تیم

**هدف یادگیری:** یک پشتهٔ سفارشی‌سازی لایه‌لایه طراحی کنید بدون تکرار و تناقض.

**پیش‌نیاز:** فصل‌های ۴ تا ۱۲

**خروجی پایان فصل:** برای یک سناریوی تیمی، نقشهٔ فایل‌های Rule/Skill/Hook را بنویسید.

---

## ۱۳.۱ اصل لایه‌بندی

```text
Intent & Standards     → Rules (+ AGENTS.md)
How-to Workflows       → Skills (+ scripts)
Hard Guards & Automation → Hooks
Live Data/Tools        → MCP (خارج از این مجموعه، ولی در معماری کنارشان است)
```

هر لایه یک سؤال را جواب می‌دهد. کپی همان جمله در هر سه لایه نکنید.

## ۱۳.۲ الگوی مرجع: سرویس Backend

فرض: NestJS API با Deploy به staging/production.

| لایه | فایل | محتوا |
|------|------|--------|
| Rule always | `000-project-core.mdc` | زبان پاسخ، ممنوعیت Secret، ممنوعیت Commit خودسر |
| Rule globs | `030-api-backend.mdc` | قرارداد Controller/DTO/Test |
| Skill | `add-api-endpoint/SKILL.md` | مراحل ساخت Endpoint + فرمان تست |
| Skill | `deploy-app/SKILL.md` | validate → deploy → گزارش URL |
| Hook | `beforeShellExecution` | Ask/Deny برای deploy واقعی و force-push |
| Hook | `afterFileEdit` | Format فقط روی فایل‌های تغییرکرده |

Skill می‌گوید چطور Deploy کن؛ Hook جلوی Deploy تصادفی بدون تأیید را می‌گیرد؛ Rule یادآوری می‌کند Secret نگذار.

## ۱۳.۳ ترتیب اولویت در تعارض

وقتی راهنماها تعارض دارند:

1. Team/Enterprise (اگر Enforce شده)
2. Project Rules / Project Hooks
3. User Rules / User Hooks
4. Skill انتخاب‌شده در همان نوبت

برای تعارض محتوایی داخل پروژه: Always هسته را منبع حقیقت بگذارید و Ruleهای فرعی را اصلاح کنید؛ به Agent نگویید «هر دو را رعایت کن» وقتی متناقض‌اند.

## ۱۳.۴ چه چیز را تکرار نکنید

| تکرار بد | جایگزین |
|----------|---------|
| کل چک‌لیست Deploy در Always Rule | Skill |
| «force push نکن» فقط در Rule بدون Hook | Hook + Rule کوتاه |
| کپی ESLint در Rule | Linter + اشارهٔ یک‌خطی |
| سه Skill تقریباً یکسان | یکی با شاخهٔ Conditional |

## ۱۳.۵ رشد تدریجی (Crawl → Walk → Run)

1. **Crawl:** ۲–۳ Rule هسته + یک AGENTS.md یک‌صفحه‌ای  
2. **Walk:** Skills برای ۲ Workflow پرتکرار تیم  
3. **Run:** Hooks برای Gateهای خطرناک + Format + Audit  
4. بعداً: Team Rules، Marketplace، Cloud hardening

از روز اول ۲۰ Hook ننویسید.

## ۱۳.۶ نقش Owner

| دارایی | Owner پیشنهادی |
|--------|----------------|
| Core Rules | Tech Lead |
| Domain Skills | صاحب همان دامنه |
| Security Hooks | Platform / Security |
| User Rules | هر فرد |

PR برای تغییر Always Rule و Hooks امنیتی باید Review اجباری داشته باشد.

## ۱۳.۷ آزمایش پذیرش پشته

بعد از پیاده‌سازی:

1. از Agent بخواهید یک Endpoint جدید بسازد → Skill باید دیده شود  
2. یک `any` در TS بگذارید و بخواهید اصلاح کند → Rule سبک باید اثر کند  
3. `git push --force` را پیشنهاد دهید → Hook باید Ask/Deny کند  
4. بدون `@` و بدون `/` یک Deploy بخواهید → Skill مرتبط باید پیشنهاد/اجرا شود  

## ۱۳.۸ تمرین Expert کوتاه

برای تیم Frontend (React + Playwright) نقشهٔ فایل‌ها را در ۱۰ خط بنویسید: کدام always، کدام globs، کدام skill، کدام hook.

## ۱۳.۹ جمع‌بندی و گام بعد

معماری خوب کم‌تکرار و لایه‌لایه است. فصل بعد امنیت و توزیع تیمی را عمیق می‌کند.

**قبلی:** [Recipes Hook](12-hook-recipes-windows-and-cloud.md)  
**بعدی:** [امنیت و Governance](14-security-governance-and-team-distribution.md)
