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

# ۲۰. آزمایشگاه‌های عملی و پروژه‌های سطح Expert

**هدف یادگیری:** آموخته‌ها را روی یک ریپو واقعی (یا نمونه) اجرا کنید.

**پیش‌نیاز:** حداقل فصل‌های ۱ تا ۱۴؛ برای Labهای پیشرفته، ۱۵ تا ۱۸.

**خروجی پایان فصل:** چند Artifact قابل‌نمایش: Rules، Skill، PR تمیز، و در صورت امکان یک Cloud/CLI run.

---

## ۲۰.۱ آماده‌سازی محیط Lab

- یک ریپوی غیرحساس یا Fork شخصی
- Branch جدا برای هر Lab
- Privacy Mode مطابق سیاست
- بدون Production Secret واقعی

اگر ریپو ندارید، یک سرویس کوچک (مثلاً API + تست) بسازید و همان را مبنا کنید.

## ۲۰.۲ Lab A — Foundations در ۳۰ دقیقه

هدف: نصب ذهنی Modeها.

1. پروژه را باز کنید و Indexing را تمام کنید.
2. در Ask بپرسید معماری پوشه‌ها چیست.
3. با Inline Edit یک تابع را تمیز کنید.
4. با Agent یک تست کوچک اضافه و اجرا کنید.
5. Diff را Review و یک Commit بزنید.

معیار قبولی: بتوانید برای هر گام بگویید چرا آن Mode/ابزار را انتخاب کردید.

## ۲۰.۳ Lab B — Prompt هفت‌بخشی

یک Issue جعلی بنویسید: «Endpoint سلامت `/health` باید نسخهٔ اپ را برگرداند.»

با قالب فصل ۶ به Agent بدهید. عمداً یک محدودیت بگذارید: «فقط دو فایل.»

معیار قبولی: Agent از دامنه خارج نشود؛ تست سبز؛ Diff خوانا.

## ۲۰.۴ Lab C — Rules و Ignore

1. `.cursor/rules/000-project-core.mdc` بسازید.
2. یک Rule با `globs` برای زبان اصلی پروژه بسازید.
3. `.cursorignore` برای `node_modules`/بیلد/`.env` تنظیم کنید.
4. عمداً از Agent بخواهید کاری خلاف Rule بکند و ببینید مقاومت/یادآوری می‌کند یا نه؛ Rule را تقویت کنید.

معیار قبولی: Ruleها در Git هستند و تیم دیگر با Clone همان رفتار را می‌گیرد.

## ۲۰.۵ Lab D — MCP حداقلی

یک MCP کم‌ریسک وصل کنید (مثلاً Docs یا Issue Tracker غیرحساس).

وظیفه:

```text
آخرین Issue باز مرتبط با docs را بخوان و یک PR پیش‌نویس برای اصلاح تایپو پیشنهاد بده.
Secret را چاپ نکن.
```

معیار قبولی: Tool Call موفق در لاگ؛ بدون نشت توکن.

## ۲۰.۶ Lab E — Skill پروژه

Skillی به نام `add-test-for-file` بسازید که:

- فایل هدف را می‌گیرد
- الگوی تست پروژه را رعایت می‌کند
- تست را اجرا می‌کند

یک‌بار با `/add-test-for-file` و یک‌بار با زبان طبیعی صدا بزنید.

## ۲۰.۷ Lab F — Review Loop و Bugbot

1. یک تغییر عمداً ناقص بسازید (مثلاً بدون تست).
2. PR باز کنید.
3. اگر Bugbot فعال است، نظرش را بخوانید.
4. با Agent فقط همان نقص را Fix کنید.
5. دوباره Review انسانی کنید.

معیار قبولی: تاریخچهٔ PR نشان دهد AI جایگزین Review نشده، بلکه کمک کرده.

## ۲۰.۸ Lab G — Cloud یا CLI

یکی را انتخاب کنید:

**Cloud:** یک وظیفهٔ متوسط را به Cloud بدهید و PR را از راه دور بگیرید. قبلش Commit کنید.

**CLI:**

```bash
agent -p "summarize flaky tests in the repo and propose the smallest fix plan" --mode=ask
```

سپس در حالت Agent یک Fix کوچک را اعمال کنید.

## ۲۰.۹ پروژهٔ Expert ۱ — «تیم تک‌نفره با Guardrail»

روی یک سرویس واقعی:

- Rules هسته + امنیتی
- Skillهای `review-diff` و `release-checklist`
- Hook برای Block کردن `push` به main یا فرمان‌های خطرناک (متناسب سیاست)
- MCP Issue Tracker
- قالب PR
- سند کوتاه «چگونه در این ریپو با Cursor کار کنیم» در `AGENTS.md`

تحویل: لینک PR + پوشهٔ `.cursor/` + گزارش یک صفحه‌ای درس‌آموخته‌ها.

## ۲۰.۱۰ پروژهٔ Expert ۲ — «از Issue تا PR بدون دست روی کیبورد کدنویسی»

با Automation یا `@cursor` روی Issue:

1. Issue خوش‌تعریف با معیار پذیرش
2. Agent Draft PR می‌سازد
3. CI اجرا می‌شود
4. شما فقط Review و Merge تصمیم می‌گیرید

تحویل: Issue، PR، لاگ Automation، و فهرست جاهایی که مداخلهٔ انسانی واجب شد.

## ۲۰.۱۱ پروژهٔ Expert ۳ — Multi-Agent Review

یک Refactor متوسط را با نقش‌های جدا انجام دهید:

- Implementer
- Test runner
- Security reviewer

نتیجه را مقایسه کنید با همان کار توسط یک Agent واحد. هزینه، زمان و کیفیت Diff را یادداشت کنید.

## ۲۰.۱۲ روبریک ارزیابی Expert

| معیار | ضعیف | قوی |
|-------|------|-----|
| دامنه | فایل‌های پراکنده | حداقل تغییر لازم |
| Rules | ناموجود/متناقض | کوتاه و نسخه‌شده |
| امنیت | Secret در Chat | Ignore + env + Review |
| تأیید | بدون تست | تست/معیار پذیرش |
| فرایند | Chat شلوغ | Mode درست + PR تمیز |

## ۲۰.۱۳ جمع‌بندی و گام بعد

Labها عضله می‌سازند. اگر فقط بخوانید و اجرا نکنید، Cursor برایتان «چت قشنگ» می‌ماند نه سیستم تولید.

**قبلی:** [عیب‌یابی](19-troubleshooting-performance-anti-patterns.md)  
**بعدی:** [مرجع، واژه‌نامه و چک‌لیست‌ها](21-reference-glossary-and-checklists.md)
