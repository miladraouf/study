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

# ۳. Context، Indexing، Privacy و مرزهای اعتماد

**هدف یادگیری:** بفهمید مدل «چه چیزی می‌بیند»، Indexing چه نقشی دارد، و دادهٔ شما چگونه محافظت می‌شود.

**پیش‌نیاز:** [فصل ۲](02-installation-migration-and-first-project.md)

**خروجی پایان فصل:** بتوانید کیفیت پاسخ را با مدیریت Context توضیح دهید و برای کد حساس، تصمیم Privacy بگیرید.

---

## ۳.۱ Context چیست؟

Context (بافت) مجموعه‌ای از اطلاعات است که مدل هنگام پاسخ در اختیار دارد، از جمله:

- پیام‌های همین Chat
- فایل‌های باز / انتخاب‌شده / `@` شده
- نتایج جستجوی Agent در کدبیس
- Rules و Skills اعمال‌شده
- خروجی Terminal، Browser، MCP
- در برخی حالات، Docs ایندکس‌شده

اگر Context اشتباه، ناقص یا شلوغ باشد، حتی بهترین مدل هم خروجی ضعیف می‌دهد.

## ۳.۲ Indexing (شاخص‌گذاری)

وقتی پوشه را باز می‌کنید، Cursor یک Index از کدبیس می‌سازد تا جستجوی معنایی و پیشنهادهای مرتبط سریع‌تر شود.

نشانه‌ها:

- Status Bar معمولاً وضعیت Indexing را نشان می‌دهد.
- پروژه‌های خیلی بزرگ زمان بیشتری می‌گیرند.
- فایل‌های Ignoreشده معمولاً از Index خارج می‌مانند.

برای کنترل نویز، از `.cursorignore` و الگوهای Ignore استفاده کنید ([فصل ۱۱](11-context-mentions-docs-and-ignore.md)).

## ۳.۳ منابع Context در عمل

| منبع | کنترل شما | کاربرد |
|------|-----------|--------|
| فایل باز / Selection | غیرمستقیم | ویرایش محلی |
| `@Files` / `@Folders` | صریح | محدود کردن دامنه |
| `@Codebase` / جستجوی Agent | نیمه‌خودکار | کشف فایل مرتبط |
| `@Docs` / Docs ایندکس‌شده | صریح | API/Framework |
| Rules | نسخه‌شده در ریپو | استاندارد پایدار |
| MCP Resources/Tools | پیکربندی | دادهٔ بیرونی |
| Past Conversations | ابزار Agent | بازیابی بحث قبلی |

اصل طلایی: **هرچه دامنهٔ وظیفه کوچک‌تر است، Context را هدفمندتر کنید.**

## ۳.۴ Context Window و هزینه

هر مدل یک Context Window (پنجرهٔ زمینه) دارد. پر کردن آن با فایل‌های نامرتبط:

- کیفیت را پایین می‌آورد؛
- Latency را زیاد می‌کند؛
- Usage/هزینه را بالا می‌برد.

وقتی Chat خیلی طولانی شد، برای وظیفهٔ جدید Chat تازه باز کنید. جزئیات مدل و هزینه در [فصل ۹](09-models-pricing-and-usage.md).

## ۳.۵ Privacy Mode و اعتماد داده

قبل از کار روی کد اختصاصی یا دادهٔ مشتری:

1. Settings مربوط به Privacy را بررسی کنید.
2. سیاست تیم/سازمان را بخوانید.
3. بدانید Privacy Mode با Cloud Agents نیز قابل استفاده است؛ جزئیات در مستند امنیتی Cloud Agent.

منابع رسمی:

- [Privacy help](https://cursor.com/help/security-and-privacy/privacy.md)
- [Cloud Agent security](https://cursor.com/docs/cloud-agent/security-network.md)

قانون عملی:

- Secret، کلید API، فایل `.env` واقعی، و دادهٔ Production را عمداً به Chat ندهید.
- برای MCP و Terminal، حداقل مجوز را بدهید.
- اگر سازمان Allowlist دارد، از آن تخطی نکنید ([فصل ۱۸](18-security-privacy-and-enterprise.md)).

## ۳.۶ مرزهای اعتماد Agent

Agent می‌تواند مفید و در عین حال خطرناک باشد:

| توانمندی | ریسک |
|----------|------|
| ویرایش چندفایلی | تغییر ناخواسته در مسیر حیاتی |
| اجرای Shell | فرمان مخرب یا غیرقابل‌برگشت |
| MCP | دسترسی به DB، Slack، GitHub، … |
| Browser | تعامل با محیط واقعی |
| Cloud Agent | اجرای طولانی روی ریپو از راه دور |

کنترل‌ها:

- Mode مناسب (Ask قبل از تغییر)
- Run Mode / تأیید ابزار
- Rules سخت‌گیرانه برای Commit/Deploy
- Review Diff و تست
- Secrets خارج از ریپو

## ۳.۷ آزمایش فکری

فرض کنید می‌گویید: «احراز هویت را درست کن.»

بدون Context کافی، Agent ممکن است:

- کتابخانهٔ اشتباه انتخاب کند؛
- فایل‌های نامرتبط را عوض کند؛
- تست ننویسد؛
- Secret را در کد هاردکد کند.

با Context خوب:

```text
در مسیر src/auth از JWT موجود استفاده کن.
Endpointهای /login و /refresh را تغییر بده.
تست‌های موجود در tests/auth را سبز نگه دار.
هیچ Secret جدیدی در ریپو ننویس.
در پایان Diff خلاصه و فرمان تست را بده.
```

## ۳.۸ جمع‌بندی و گام بعد

کیفیت Cursor بیشتر تابع Context و مرزهای اعتماد است تا «باهوش بودن مدل». Indexing کمک می‌کند Agent پیدا کند؛ شما باید محدوده و محدودیت را مشخص کنید.

**قبلی:** [نصب و اولین پروژه](02-installation-migration-and-first-project.md)  
**بعدی:** [رابط کاربری، Modeها و میان‌برها](04-ui-modes-and-keyboard-map.md)
