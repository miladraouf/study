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

# ۵. Tab، Inline Edit و Chat پایه

**هدف یادگیری:** برای ویرایش‌های کوچک و متوسط، سریع‌ترین ابزار درست را انتخاب کنید.

**پیش‌نیاز:** [فصل ۴](04-ui-modes-and-keyboard-map.md)

**خروجی پایان فصل:** بتوانید بدون باز کردن Agent برای هر کار ریز، با Tab و Inline Edit بهره‌وری بگیرید.

---

## ۵.۱ Tab Completion

Tab پیشنهاد کد خاکستری‌رنگ جلوِ نشانگر است و بر اساس ویرایش‌های اخیر، کد اطراف و خطاهای Linter پیشنهاد می‌دهد.

منبع: [Tab completion](https://cursor.com/help/ai-features/tab.md).

### کنترل‌ها

| عمل | میان‌بر |
|-----|---------|
| قبول کامل | `Tab` |
| رد | `Esc` یا ادامهٔ تایپ |
| قبول کلمه‌به‌کلمه | `Ctrl+Right` / `Cmd+Right` |

### قابلیت‌های مهم

- پیشنهاد چندخطی
- افزودن Import جاافتاده
- Jump-in-file: بعد از قبول، دوباره `Tab` بزنید تا به محل ویرایش بعدی بپرد
- پیشنهاد Cross-file وقتی فایل دیگر هم باید هم‌خوان شود

### روشن/خاموش

از نشانگر Tab پایین‌راست:

- Snooze موقت
- Disable سراسری
- Disable برای پسوند خاص (مثل Markdown/JSON)

## ۵.۲ چه وقت Tab کافی است؟

مناسب:

- تکمیل الگوی تکراری
- بستن Boilerplate
- اصلاح Import
- ادامهٔ منطقی همان تابع

نامناسب:

- تغییر معماری
- باگ ناشناخته در چند لایه
- تصمیم‌گیری محصولی مبهم

## ۵.۳ Inline Edit (`Ctrl+K` / `Cmd+K`)

محدوده را Select کنید، دستور کوتاه بدهید، Diff همان محدوده را ببینید.

مثال‌های خوب:

```text
این تابع را خواناتر کن بدون تغییر رفتار
```

```text
Error handling را با Result type پروژه هم‌سبک کن
```

```text
این SQL خام را به Query Builder موجود پروژه منتقل کن
```

Inline Edit برای «جراحی موضعی» است؛ اگر باید چند ماژول و تست و کانفیگ عوض شود، به Agent بروید.

## ۵.۴ Chat پایه در مقابل Agent کامل

Chat/Sidepanel می‌تواند توضیح بدهد، کد پیشنهاد کند، یا در Modeهای مختلف عمل کند. تفاوت عملی:

- در Ask: معمولاً تغییر فایل ندارد
- در Agent: خودش اعمال می‌کند و ابزار می‌زند

برای یادگیری کدبیس:

```text
@src/payments جریان Refund را از Endpoint تا DB توضیح بده.
نمودار ذهنی مراحل را هم بده. فایل تغییر نده.
```

## ۵.۵ الگوی کار ترکیبی

1. با Ask محل تغییر را پیدا کنید.
2. با Inline Edit یا Tab تکه‌های کوچک را اعمال کنید.
3. اگر دامنه بزرگ شد، همان هدف را به Agent بدهید و محدودیت فایل‌ها را ذکر کنید.

## ۵.۶ دام‌های رایج

- قبول پشت‌سرهم Tab بدون خواندن → باگ ظریف
- Inline Edit روی Selection اشتباه → تغییر جای نامربوط
- توضیح ۱۰ پاراگرافی برای یک Rename ساده
- خاموش‌کردن دائمی Tab به‌جای Snooze موقع نوشتن نثر/JSON

## ۵.۷ تمرین کوتاه

در یک فایل موجود:

1. یک تابع را نیمه‌کاره بنویسید و Tab را تجربه کنید.
2. همان تابع را Select کنید و با `Ctrl+K` Docstring و یک Edge Case اضافه کنید.
3. در Ask بپرسید آیا رفتار با تست‌های موجود سازگار است.

## ۵.۸ جمع‌بندی و گام بعد

Tab و Inline Edit لایهٔ سرعت روزمره‌اند. Agent را برای کارهایی نگه دارید که واقعاً به جستجو، چند فایل و ترمینال نیاز دارند.

**قبلی:** [UI و Modeها](04-ui-modes-and-keyboard-map.md)  
**بعدی:** [Agent Mode و Prompting](06-agent-mode-and-prompting.md)
