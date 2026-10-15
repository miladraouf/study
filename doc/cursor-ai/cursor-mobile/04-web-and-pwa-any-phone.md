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

# ۴. مسیر Web و PWA روی هر گوشی (از جمله Android)

**هدف یادگیری:** از هر گوشی، مخصوصاً Android، به Cursor Agents وصل شوید و مثل اپ استفاده کنید.

**پیش‌نیاز:** [فصل ۳](03-prerequisites-plan-privacy-git.md)

**خروجی پایان فصل:** `cursor.com/agents` را روی Home Screen داشته باشید و یک Agent آزمایشی شروع کنید.

---

## ۴.۱ چرا این مسیر برای خیلی‌ها پیش‌فرض است؟

- روی Android اپ بومی رسمی هنوز نیست؛ مسیر توصیه‌شدهٔ Cursor همین Web/PWA است.
- روی iPhone هم اگر اپ native نمی‌خواهید یا نسخهٔ iOS کافی نیست، وب کار می‌کند.
- همان Inbox و Backend که دسکتاپ می‌بیند.

## ۴.۲ استفادهٔ سریع در مرورگر

1. روی گوشی به [https://cursor.com/agents](https://cursor.com/agents) بروید.
2. با حساب Cursor وارد شوید (SSO اگر لازم است).
3. Repo و Branch را انتخاب کنید.
4. وظیفه را بنویسید و Agent را شروع کنید.
5. چت زنده را دنبال کنید؛ بعداً Diff/PR را ببینید.

## ۴.۳ نصب به‌صورت PWA (شبیه اپ)

### Android (Chrome)

1. `cursor.com/agents` را در Chrome باز کنید.
2. منوی سه‌نقطه را بزنید.
3. **Install App** یا **Add to Home screen** را انتخاب کنید.
4. آیکون را روی صفحهٔ اصلی بگذارید و از همانجا باز کنید.

### iPhone / iPad (Safari)

1. همان آدرس را در Safari باز کنید.
2. Share را بزنید.
3. **Add to Home Screen** را انتخاب کنید.

نکته: برای تجربهٔ بهتر روی iOS جدید، اپ بومی Cursor for iOS را هم ببینید ([فصل ۵](05-cursor-for-ios-app.md)).

## ۴.۴ چه کارهایی را از Web انجام دهید؟

مناسب:

- شروع Cloud Agent؛
- ارسال Follow-up؛
- دیدن پیشرفت و Diff؛
- باز کردن همان Agent بعداً روی لپ‌تاپ.

نامناسب / محدود:

- ویرایش آزاد فایل مثل IDE؛
- مدیریت کامل Secrets و Environment (آن‌ها را روی وب دسکتاپ/Dashboard انجام دهید)؛
- انتظار نوتیفیکیشن در حد اپ بومی.

## ۴.۵ اولین آزمایش ۱۰ دقیقه‌ای

یک وظیفهٔ کوچک و بی‌خطر انتخاب کنید، مثلاً:

> در README یک بخش «How to run tests» اضافه کن و اگر اسکریپت تست موجود است آن را در متن لینک بده. PR باز کن.

سپس:

1. از موبایل Agent را شروع کنید.
2. گوشی را قفل کنید و ۵–۱۰ دقیقه صبر کنید.
3. برگردید؛ ببینید Agent ادامه داده (Cloud مستقل از قفل گوشی کار می‌کند).
4. Diff را بخوانید؛ اگر خوب بود Merge یا برای بعد روی دسکتاپ بگذارید.

## ۴.۶ نکات شبکه بیرون شرکت

- اینترنت موبایل کافی است؛ VPN شرکت فقط وقتی لازم است که خود سرویس‌های شما پشت VPN باشند.
- اگر Git خصوصی شرکت فقط از IPهای داخلی در دسترس است، Cloud Agent بدون تنظیم شبکهٔ خصوصی شکست می‌خورد — [فصل ۱۳](13-private-network-self-hosted-enterprise.md).
- روی Wi-Fi عمومی مراقب Sign-in و Session باشید؛ ترجیحاً SSO سازمانی و قفل گوشی.

## ۴.۷ جمع‌بندی

اگر Android دارید یا سریع‌ترین مسیر را می‌خواهید: Web/PWA را نصب کنید، یک Agent کوچک بزنید، بعداً روی دسکتاپ همان را باز کنید. این همان «وصل کردن Cursor به موبایل» برای اکثر افراد است.

**قبلی:** [پیش‌نیازها](03-prerequisites-plan-privacy-git.md)  
**بعدی:** [اپ iOS](05-cursor-for-ios-app.md)
