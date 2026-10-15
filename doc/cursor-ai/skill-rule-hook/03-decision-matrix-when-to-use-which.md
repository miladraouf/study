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

# ۳. ماتریس تصمیم: کدام سازوکار را انتخاب کنیم

**هدف یادگیری:** قبل از ساخت فایل، سازوکار درست را با معیارهای عملی انتخاب کنید.

**پیش‌نیاز:** [فصل ۱](01-mental-model-three-mechanisms.md) و [فصل ۲](02-locations-scopes-and-discovery.md)

**خروجی پایان فصل:** برای نیازهای رایج تیم، بدون تردید Rule / Skill / Hook / ترکیب را مشخص کنید.

---

## ۳.۱ سه سؤال فیلتر

1. **باید اجباری و قابل‌اتکا باشد یا راهنمایی؟**  
   اجباری سخت → Hook (و در صورت نیاز Rule مکمل). راهنمایی → Rule یا Skill.
2. **همیشه/برای نوع فایل، یا فقط برای یک Workflow گاه‌به‌گاه؟**  
   همیشه/فایل → Rule. گاه‌به‌گاه چندمرحله‌ای → Skill.
3. **آیا نیاز به اجرای کد قطعی بیرون از مدل دارید؟**  
   بله → Hook یا `scripts/` داخل Skill که Agent اجرا کند. خیر → متن Rule/Skill کافی است.

## ۳.۲ ماتریس سریع

| نیاز | انتخاب اول | انتخاب دوم |
|------|------------|------------|
| استاندارد سبک کد | Rule + linter | — |
| ممنوعیت Commit بدون درخواست | Rule | Hook روی Shell برای hardening |
| قالب ساخت Endpoint | Skill | Rule با `@template` اگر خیلی کوتاه است |
| Format بعد از Edit | Hook `afterFileEdit` | — |
| بلاک `rm -rf` / force push | Hook `beforeShellExecution` | — |
| Playbook Deploy | Skill + scripts | Hook فقط برای Gateهای خطرناک |
| پاسخ کوتاه فارسی | User Rule | — |
| اسکن Secret در Prompt | Hook `beforeSubmitPrompt` | — |
| دانش دامنهٔ ۱۰۰ خطی گاهی | Skill با Progressive Disclosure | نه Always Rule |
| سیاست سازمانی غیرقابل‌خاموش | Team Rule enforced | Enterprise Hook |

## ۳.۳ Rule در برابر Skill

| معیار | Rule | Skill |
|-------|------|-------|
| طول مناسب | کوتاه؛ ترجیحاً خیلی مختصر | می‌تواند Workflow کامل باشد (ولی SKILL.md را زیر حدود معقول نگه دارید) |
| بارگذاری | Always / Glob / Intelligent / Manual | Discovery + auto یا `/name` |
| هدف | قیود و قرارداد | مراحل انجام کار |
| مهاجرت | Dynamic rules بدون globs را می‌توان با `/migrate-to-skills` برد | — |

قانون سرانگشتی Cursor: اگر چیزی را مدام در Prompt تکرار می‌کنید و **قید** است → Rule. اگر **چک‌لیست اجرایی** است → Skill.

## ۳.۴ Skill در برابر Hook

| معیار | Skill | Hook |
|-------|-------|------|
| اجرا | مدل دستورالعمل را دنبال می‌کند | Process جدا با JSON |
| دور زدن | ممکن است مدل نادیده بگیرد | سخت‌تر (به‌ویژه با `failClosed`) |
| منطق مبهم زبانی | عالی | Prompt Hook یا بگذارید در Skill |
| منطق قطعی/Audit | ضعیف‌تر | عالی |

## ۳.۵ چه وقت ترکیب کنید

الگوی رایج تیمی:

```text
Rule: «هرگز production را بدون تأیید deploy نکن»
Skill: مراحل دقیق deploy-app با validate و دستورات
Hook: قبل از shellهایی که deploy واقعی می‌زنند، permission: ask/deny
```

سه لایه همدیگر را تکرار نمی‌کنند؛ هر کدام لایهٔ متفاوتی را پوشش می‌دهد: نیت، روش، اجبار.

## ۳.۶ Anti-Pattern انتخاب

- ریختن کل Handbook در یک Always Rule → Context اشباع و نادیده گرفتن
- Skill برای «هرگز any ننویس» → این قید است، Rule بهتر است
- Hook برای توضیح معماری → سنگین و شکننده؛ Rule/Skill
- ده Hook بدون Matcher روی هر Event → کندی و نویز

## ۳.۷ درخت تصمیم فشرده

```text
آیا باید قبل/بعد از Tool/Shell/Edit حتماً اجرا شود؟
  بله → Hook
  خیر → آیا چندمرحله‌ای و گاه‌به‌گاه است؟
            بله → Skill
            خیر → Rule (با Scope درست: always / globs / intelligent / manual)
```

## ۳.۸ تمرین

برای ریپوی فروشگاهی این‌ها را تخصیص دهید:

1. قرارداد نام‌گذاری React components  
2. افزودن صفحهٔ Checkout با تست E2E  
3. جلوگیری از چاپ کردن `.env` در Terminal  
4. لحن پاسخ به کاربر فارسی  

پاسخ: ۱ Rule با globs، ۲ Skill، ۳ Hook (و Rule مکمل)، ۴ User Rule.

## ۳.۹ جمع‌بندی و گام بعد

انتخاب غلط هزینهٔ Context، امنیت کاذب، یا نگهداری سخت می‌سازد. از این فصل به بعد، هر سازوکار را جداگانه تا عمق Expert می‌نویسید.

**قبلی:** [مسیرها و Scope](02-locations-scopes-and-discovery.md)  
**بعدی:** [نوشتن Rule](04-writing-rules-format-and-frontmatter.md)
