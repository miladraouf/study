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

# ۶. جریان‌های روزمره از خانه و بیرون شرکت

**هدف یادگیری:** چند Workflow مشخص برای «کار از راه دور با گوشی» داشته باشید.

**پیش‌نیاز:** [فصل ۴](04-web-and-pwa-any-phone.md) یا [فصل ۵](05-cursor-for-ios-app.md)

**خروجی پایان فصل:** برای حداقل سه موقعیت واقعی بدانید از کدام مسیر و با چه Promptی شروع کنید.

---

## ۶.۱ Workflow A — ایده در مسیر، اجرا در Cloud

موقعیت: در تاکسی ایده‌ای برای Fix کوچک می‌آید؛ لپ‌تاپ ندارید.

1. اپ یا PWA را باز کنید.
2. Repo درست را انتخاب کنید.
3. Prompt کوتاه و قابل‌سنجش بنویسید:

```text
Bug: صفحهٔ login روی موبایل دکمه را زیر کیبورد پنهان می‌کند.
لطفاً علت محتمل را در کد CSS/Layout پیدا کن، Fix حداقلی بده،
تست مرتبط را اگر هست اجرا کن، و Draft PR باز کن.
محدوده: فقط فایل‌های UI مربوط به login.
```

4. گوشی را قفل کنید؛ Agent در Cloud ادامه می‌دهد.
5. با نوتیفیکیشن یا بعداً Diff را ببینید.

## ۶.۲ Workflow B — شروع روی دسکتاپ شرکت، ادامه از خانه با موبایل

موقعیت: قبل از خروج از شرکت Agent را زدید؛ خانه می‌خواهید Follow-up بدهید.

دو شاخه:

- اگر **Cloud** بود: همان Agent در Inbox موبایل هست؛ Follow-up بفرستید.
- اگر **Local** بود و هنوز به فایل محلی نیاز دارید: قبل از ترک میز `/remote-control` بزنید و PC را بیدار نگه دارید ([فصل ۹](09-remote-control-local-machine.md)).
- اگر Local بود و می‌تواند به Cloud برود: از دسکتاپ Move to Cloud کنید؛ یادتان باشد Uncommitted معمولاً منتقل نمی‌شود.

## ۶.۳ Workflow C — Review شبانهٔ PR همکار

1. از موبایل PR را باز کنید (داخل اپ/جریان Agent یا Git).
2. Diff و Checks را بخوانید.
3. اگر نیاز به Fix کوچک است، به Agent بگویید کامنت Review را برطرف کند.
4. Merge را فقط وقتی Checks و سیاست تیم اجازه می‌دهد انجام دهید.

## ۶.۴ Workflow D — Incident سبک بیرون از دفتر

مناسب برای حادثهٔ کوچک با Runbook مشخص؛ نه برای جنگ تمام‌عیار Production بدون دسترسی.

```text
CI روی main برای job lint شکست خورده.
لاگ را بررسی کن، Fix حداقلی بده، تست/lint را در محیط خودت اجرا کن،
و PR با توضیح علت باز کن. اگر نیاز به Secret جدید است فقط بگو؛ خودت invent نکن.
```

اگر سرویس‌های لازم فقط داخل VPN هستند، اول شبکهٔ خصوصی/Self-Hosted را حل کنید ([فصل ۱۳](13-private-network-self-hosted-enterprise.md)).

## ۶.۵ چه کارهایی را عمداً به فردا روی دسکتاپ بسپارید؟

- Refactor بزرگ چندریپویی بدون Environment آماده؛
- تغییر Schema دیتابیس Production؛
- هر کاری که نیاز به تأیید امنیتی/تغییر Secret دارد و روی موبایل عجله‌ای است؛
- دیباگ UI بسیار ظریف.

قانون سرانگشتی: اگر نمی‌توانید معیار پذیرش را در ۳–۶ خط بنویسید، برای موبایل زود است.

## ۶.۶ الگوی Prompt موبایلی خوب

موبایل جای توضیح طولانی نیست. ساختار پیشنهادی:

1. هدف در یک خط
2. محدودهٔ فایل/ماژول
3. معیار Done (تست، PR، عدم تغییر X)
4. چیزهایی که نباید لمس شود

## ۶.۷ جمع‌بندی

موفقیت روزمره یعنی Workflowهای کوتاه و تکرارپذیر، نه «هر کاری از گوشی». سه الگوی طلایی: شروع Cloud در مسیر، Follow-up از خانه، Review/Merge شبانه.

**قبلی:** [اپ iOS](05-cursor-for-ios-app.md)  
**بعدی:** [Review و Merge](07-review-followup-and-merge.md)
