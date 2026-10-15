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

# ۱۱. اشتباهات رایج و عیب‌یابی

**هدف یادگیری:** علت رایج شکست‌های موبایلی را سریع تشخیص دهید.

**پیش‌نیاز:** فصل‌های ۴ تا ۱۰

**خروجی پایان فصل:** برای هر علامت، یک فرضیه و یک اقدام داشته باشید.

---

## ۱۱.۱ جدول علائم → علت → اقدام

| علامت | علت محتمل | اقدام |
|-------|-----------|--------|
| لیست Repo خالی است | Integration وصل نیست | در وب Git را وصل کنید؛ Inbox را Refresh کنید |
| وارد می‌شوم ولی Agent شروع نمی‌شود | پلن Free / نبود دسترسی Cloud | پلن و دسترسی تیم را چک کنید |
| Privacy خطا می‌دهد | Legacy Privacy Mode | به Privacy Mode غیر Legacy سوییچ کنید |
| Agent کند «حالا تازه شروع کرده» | Setup محیط Cloud | صبر منطقی؛ همان را روی وب هم مقایسه کنید |
| چت موبایل عقب‌تر از وب است | شبکه / Background app | Pull-to-refresh؛ اتصال را چک کنید |
| Remote Control دیده نمی‌شود | نسخهٔ قدیمی یا نه در Agents Window | Cursor ≥ ۳.۹.۸ و Agents Window |
| Remote Control وسط کار می‌میرد | Sleep/Offline بودن PC | Keep awake؛ برق؛ شبکه پایدار |
| در تیم Remote Control قفل است | Admin خاموش کرده | از Admin Self-Hosted/Remote Control |
| تست در Cloud Fail است ولی محلی Pass | Environment ناقص | دستور Install/Test و Secrets را درست کنید |
| Android اپ ندارد | هنوز native نیست | Chrome PWA |

## ۱۱.۲ اشتباهات مفهومی رایج

1. **تصور IDE کامل روی گوشی:** Diff را IDE فرض نکنید.
2. **Move to Cloud بدون Commit:** کار محلی می‌پرد.
3. **روشن گذاشتن PC بدون هماهنگی IT:** ممکن است خلاف سیاست باشد یا شب خاموش شود.
4. **Prompt مبهم از موبایل:** روی گوشی هزینهٔ سوءتفاهم بالاتر است چون اصلاح دستی سخت‌تر است.
5. **Merge عجله‌ای در مترو:** Checks و فایل‌های حساس را ندیده Merge نکنید.

## ۱۱.۳ اگر اپ iOS گیر کرد

ترتیب رسمی پیشنهادی:

1. آپدیت از App Store؛
2. Pull-to-refresh روی Inbox؛
3. در نهایت Reinstall (دادهٔ محلی کهنه پاک می‌شود و دوباره Sync می‌کند).

برای گزارش باگ این‌ها را آماده کنید: مدل دستگاه، نسخهٔ iOS، نسخهٔ اپ، شناسهٔ Agent از وب، Screenshot.

## ۱۱.۴ آزمایش جداسازی مشکل

سؤال کلیدی:

> آیا همان Agent روی `cursor.com/agents` از لپ‌تاپ هم خراب است؟

- اگر بله → مشکل Cloud/Environment/حساب است، نه موبایل.
- اگر فقط موبایل → شبکه، کش اپ، یا نسخهٔ کلاینت موبایل را بررسی کنید.

## ۱۱.۵ جمع‌بندی

بیشتر «موبایل خراب است» در واقع «پیش‌نیاز یا Environment خراب است». اول همان Run را روی وب دسکتاپ باز کنید؛ بعد موبایل را متهم کنید.

**قبلی:** [Handoff](10-handoff-across-devices.md)  
**بعدی:** [امنیت و سیاست شرکت](12-security-company-policy-trust.md)
