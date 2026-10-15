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

# ۲. سه مسیر رسمی و جدول انتخاب

**هدف یادگیری:** بین Web/PWA، اپ iOS و Remote Control انتخاب آگاهانه کنید.

**پیش‌نیاز:** [فصل ۱](01-mental-model-mobile-is-not-ide.md)

**خروجی پایان فصل:** برای سناریوی خودتان یک مسیر پیش‌فرض داشته باشید.

---

## ۲.۱ مسیر ۱ — Web و PWA: `cursor.com/agents`

روی هر گوشی با مرورگر مدرن باز می‌شود. روی Android مسیر رسمی فعلی همین است: Chrome → Install App / Add to Home screen.

مزایا:

- بدون وابستگی به اپ‌استور خاص؛
- همان Backend که دسکتاپ و iOS استفاده می‌کنند؛
- لپ‌تاپ لازم نیست روشن باشد (برای Cloud Agent).

محدودیت‌ها:

- تجربهٔ نوتیفیکیشن معمولاً ضعیف‌تر از اپ بومی است؛
- IDE نیست؛ فقط Agent و Review.

جزئیات نصب: [فصل ۴](04-web-and-pwa-any-phone.md).

## ۲.۲ مسیر ۲ — Cursor for iOS

اپ بومی در App Store برای iPhone و iPad (نیاز به iOS / iPadOS ۲۶+).

مزایا نسبت به وب:

- Inbox سریع (cache-first)؛
- Push Notification و Live Activities؛
- Voice Input، Design Mode، Review موبایل‌محور؛
- Remote Control از داخل همان اپ.

محدودیت‌ها:

- Android native هنوز نیست؛
- UI فعلاً انگلیسی است؛
- هنوز IDE کامل نیست.

جزئیات: [فصل ۵](05-cursor-for-ios-app.md).

## ۲.۳ مسیر ۳ — Remote Control

Agent را روی **کامپیوتر خودتان** نگه می‌دارید؛ گوشی فقط Session را هدایت می‌کند.

مناسب وقتی:

- کد یا Secret فقط روی ماشین محلی است؛
- ابزار/دیتابیس فقط داخل شبکهٔ شرکت در دسترس است؛
- هنوز Cloud Environment آماده نیست، ولی PC روشن مانده.

نیازها (خلاصه):

- Cursor ≥ ۳.۹.۸؛
- Agents Window؛
- روشن بودن Remote Control در Settings → Agents؛
- کامپیوتر بیدار و آنلاین؛
- در Teams/Enterprise: اجازهٔ Admin.

جزئیات: [فصل ۹](09-remote-control-local-machine.md).

## ۲.۴ جدول انتخاب سریع

| سؤال | اگر پاسخ «بله» است | مسیر پیشنهادی |
|------|---------------------|----------------|
| Android دارید؟ | بله | Web/PWA |
| iPhone با iOS جدید دارید؟ | بله | اپ iOS (یا Web) |
| لپ‌تاپ/PC خاموش است و کار باید ادامه یابد؟ | بله | Cloud Agent از Web/iOS |
| کار به فایل Uncommitted یا ابزار فقط‌محلی وابسته است؟ | بله | Remote Control (PC روشن) |
| سیاست شرکت خروج کد به Cloud را ممنوع کرده؟ | بله | Remote Control یا مسیرهای تأییدشدهٔ IT — نه Cloud آزاد |
| فقط می‌خواهید PR را ببینید/Merge کنید؟ | بله | Web یا iOS کافی است |

## ۲.۵ یک توصیهٔ عملی برای شروع

اگر Ambiguous (مبهم) است، این ترتیب را امتحان کنید:

1. Repo را به Cursor وصل کنید و یک Cloud Agent کوچک از [cursor.com/agents](https://cursor.com/agents) روی موبایل بزنید.
2. اگر iPhone دارید، همان حساب را در اپ iOS باز کنید.
3. فقط وقتی به محیط محلی نیاز دارید سراغ Remote Control بروید.

## ۲.۶ جمع‌بندی

سه مسیر رقیب نیستند؛ مکمل‌اند. بیشتر افراد روزمره با Web/iOS + Cloud Agent جلو می‌روند و Remote Control را برای کارهای «وابسته به ماشین روشن» نگه می‌دارند.

**قبلی:** [مدل ذهنی](01-mental-model-mobile-is-not-ide.md)  
**بعدی:** [پیش‌نیازها](03-prerequisites-plan-privacy-git.md)
