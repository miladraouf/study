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

# ۷. Ask، Plan و Debug Mode

**هدف یادگیری:** بدانید کی نباید مستقیم سراغ Agent اجرایی بروید.

**پیش‌نیاز:** [فصل ۶](06-agent-mode-and-prompting.md)

**خروجی پایان فصل:** برای هر مسئله، Mode درست را در یک جمله توجیه کنید.

---

## ۷.۱ چرا چند Mode؟

همهٔ کارها «پیاده‌سازی فوری» نیستند. گاهی باید بفهمید، طراحی کنید، یا شواهد Runtime جمع کنید. Modeها همان تفکیک نقش‌ها هستند.

تعویض: `Shift+Tab` یا Mode Picker. Rules در همهٔ Modeها اعمال می‌شوند.

## ۷.۲ Ask Mode (فقط‌خواندنی)

**بهترین برای:** فهم کد، Architecture، مقایسهٔ گزینه‌ها، یافتن محل باگ بدون اعمال تغییر.

نمونه Prompt:

```text
در این ریپو جریان ایجاد Invoice را از HTTP تا Persistence توضیح بده.
نقاط Extension و ریسک Concurrent Update را مشخص کن.
هیچ فایلی را تغییر نده.
```

Ask وقتی حیاتی است که:

- کد حساس است و نمی‌خواهید تغییر تصادفی بخورد؛
- هنوز نمی‌دانید اصلاً چه باید ساخته شود؛
- می‌خواهید قبل از Refactor نقشهٔ وابستگی‌ها را ببینید.

## ۷.۳ Plan Mode

**بهترین برای:** فیچر چندفایلی یا تصمیم‌دار که می‌خواهید طرح را قبل از اجرا تأیید کنید.

جریان نوعی:

1. Mode = Plan
2. هدف و محدودیت را بگویید
3. Agent سؤال‌های شفاف‌ساز می‌پرسد / طرح می‌نویسد
4. شما طرح را تأیید یا اصلاح می‌کنید
5. سپس اجرا (ویرایش فایل‌ها) انجام می‌شود

نمونه:

```text
می‌خواهیم Rate Limiting را به API عمومی اضافه کنیم.
محدودیت: بدون Redis جدید اگر ممکن است؛ ترجیح با زیرساخت فعلی.
لطفاً ابتدا Plan بده: فایل‌های درگیر، گزینه‌ها، Trade-off، و طرح تست.
قبل از تأیید من کدی ننویس.
```

Plan Mode هزینهٔ فکری شما را جلو می‌اندازد تا Refactor پشیمان‌کننده عقب بیفتد.

## ۷.۴ Debug Mode

**بهترین برای:** باگ‌هایی که «حدس» جواب نمی‌دهد و نیاز به Evidence دارند: لاگ، Reproduce، وضعیت Runtime، شکست تست.

نمونه:

```text
تست checkout.flaky گاهی Fail می‌شود.
علائم: timeout روی payment intent.
لطفاً Reproduce را پیدا کن، فرضیه‌ها را با شواهد رد/قبول کن، بعد حداقل Fix را اعمال کن.
حدس بدون Evidence ننویس.
```

Debug با Agent معمولی فرق دارد در تمرکز روی جمع‌آوری شواهد قبل از پچ بزرگ.

## ۷.۵ جدول تصمیم سریع

| وضعیت | Mode |
|-------|------|
| «این کد چه می‌کند؟» | Ask |
| «۳ راه برای X داریم؛ کدام؟» | Ask یا Plan |
| «فیچر بزرگ با چند ماژول» | Plan → Agent |
| «یک باگ مشخص با Reproduce» | Agent یا Debug |
| «فقط در CI می‌ترکد / flaky» | Debug |
| «Rename ساده در یک فایل» | Inline Edit / Tab |

## ۷.۶ الگوی ترکیبی پیشنهادی

برای کارهای جدی:

```text
Ask (فهم) → Plan (طراحی) → Agent (اجرا) → Review/Test → Debug (اگر لازم)
```

این الگو کند به نظر می‌رسد؛ در عمل حلقه‌های شکست‌خورده را کم می‌کند.

## ۷.۷ اشتباهات Mode

- Ask بودن ولی انتظار Apply خودکار داشتن
- Plan را تأیید نکردن و بعد شاکی شدن از جهت اجرا
- Debug را برای فیچر جدید استفاده کردن
- در یک Chat بین چند Mode و چند موضوع پریدن تا Context فاسد شود

## ۷.۸ جمع‌بندی و گام بعد

Mode یک تنظیم تزئینی نیست؛ قرارداد کار با Agent است. انتخاب درست Mode، نصف کیفیت خروجی است.

**قبلی:** [Agent و Prompting](06-agent-mode-and-prompting.md)  
**بعدی:** [Diff، Checkpoint و Undo](08-review-checkpoints-and-undo.md)
