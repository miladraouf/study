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

# ۷. روش شکار در لاگ شلوغ: ترتیب اسکن ترمینال

**هدف یادگیری:** وقتی ترمینال پر از Exception است، یک ترتیب ثابت و تکرارپذیر برای یافتن مشکل داشته باشید — نه اسکرول تصادفی.

**پیش‌نیاز:** [فصل ۵](05-stack-trace-anatomy-top-to-bottom.md) و [فصل ۶](06-caused-by-suppressed-and-more-lines.md)

**خروجی پایان فصل:** چک‌لیست شکار را روی یک لاگ چندصفحه‌ای اجرا می‌کنید و Root Cause + نقطهٔ ورود به کد خودتان را می‌نویسید.

---

## ۱. مشکل واقعی: نویز، نه کمبود اطلاعات

در عمل معمولاً مشکل این نیست که «اطلاعات نیست»؛ مشکل این است که:

- چند صد خط Trace تکراری؛
- چند لایه Framework؛
- چند Exception پشت‌سرهم از Retry؛
- لاگ INFO بین Traceها؛
- چند Thread همزمان.

بدون روش، چشم روی خط‌های بی‌ربط قفل می‌شود.

## ۲. الگوریتم شکار — ۹ قدم (حفظ کنید)

### قدم ۰ — مرز حادثه را مشخص کنید

از Timestamp / Correlation Id / شروع Request بفهمید **کدام بازه** مربوط به یک شکست است. اگر Id دارید، فقط همان را فیلتر کنید.

### قدم ۱ — به انتهای بازه بروید، نه ابتدای تاریخچه

اغلب اولین Exceptionهای قدیمی مربوط به استارتاپ یا خطای قبلی‌اند. برای باگ «همین الان»، از **آخرین** Trace مرتبط شروع کنید، مگر در حال بررسی ترتیب علّی باشید.

### قدم ۲ — اولین خطِ نوع Exception را پیدا کنید

در ترمینال جست‌وجو کنید:

- `Exception`
- `Error`
- `Caused by:`
- نام پکیج خودتان مثلاً `com.yourcompany`

خطی شبیه `java.lang....Exception:` یا `com...Exception:` سرنخ بلوک است.

### قدم ۳ — یک بلوک را جدا کنید

یک بلوک = از خط نوع تا:

- خط نوع بعدی؛ یا
- لاگ معمولی بعدی با Timestamp جدید؛ یا
- پایان `Caused by` آخر.

این بلوک را موقتاً در یک فایل/یادداشت بگذارید تا با بقیه قاطی نشود.

### قدم ۴ — نوع + پیام لایهٔ بیرونی را بخوانید

فقط برای برچسب: «این درخواست به چه نامی fail شده؟»

### قدم ۵ — به آخرین `Caused by` بروید

Root Cause را استخراج کنید (فصل ۶). پیام را کپی کنید؛ اغلب شامل نام Constraint، URL، یا فیلد است.

### قدم ۶ — در همان Cause (یا کل بلوک) فریم Application را از بالا پیدا کنید

پکیج خودتان را اسکن کنید. اولین `at com.yourcompany...` نزدیک محل پرتاب meaningful است (جزئیات در فصل ۸).

### قدم ۷ — یک جملهٔ تشخیص بنویسید

قالب:

> «به‌خاطر `<RootCauseType>: <message>` در `<Class.method:line>` هنگام `<عملیات>` شکست خورد.»

اگر نتوانستید این جمله را بنویسید، هنوز اسکن تمام نشده.

### قدم ۸ — تکرارها را حذف کنید

اگر ۵ Trace یکسان پشت‌سرهم است (Retry)، **یکی** را تحلیل کنید. فصل ۱۳.

### قدم ۹ — تازه Debugger / Breakpoint

فقط بعد از داشتن فرضیه. Debugger بدون فرضیه یعنی گشت تصادفی در Runtime.

## ۳. ترتیب نگاه داخل یک بلوک (خلاصهٔ بصری)

```text
[لاگهای INFO قبل — فعلاً نادیده]
MyAppException: ...                    ← برچسب بیرونی
  at org.springframework...            ← نویز
  at com.myapp.service...              ← نگه دار (Application)
  ...
Caused by: ...
  ...
Caused by: SQLException: Duplicate... ← Root Cause؛ اول اینجا
  at com.mysql...
  at com.myapp.repo...                 ← فایل برای باز کردن
  ... 40 more
[لاگ بعدی]
```

ترتیب چشم:

1. آخرین Cause  
2. فریم `com.myapp` در آن حوالی  
3. پیام بیرونی برای نام عملیات  
4. بقیه

## ۴. جست‌وجوهای مفید در ترمینال / فایل

| الگو | کاربرد |
|------|--------|
| `Caused by:` | پرش به Causeها |
| `com.yourcompany` | فقط فریم‌های شما |
| `ERROR` | سطح خطا (اگر Logger باشد) |
| `NullPointerException` / `SQLException` | فیلتر نوع |
| Correlation / `traceId` / `requestId` | یک Request |

در PowerShell مثال:

```powershell
Select-String -Path app.log -Pattern "Caused by:|com\.yourcompany" | Select-Object -Last 80
```

## ۵. چند Exception مختلف در یک صفحه — کدام اول؟

اولویت پیشنهادی:

1. **Error**های JVM (`OutOfMemoryError`, …) — ممکن است بقیه پیامد باشند.
2. اولین Failure در همان Request (با Timestamp).
3. Exceptionی که Application پرتاب کرده، نه لزوماً طولانی‌ترین Trace.
4. اگر یکی Root است و بقیه Secondary (مثلاً connection closed بعد از OOM)، اولی را بگیرید.

نشانهٔ Secondary: پیام‌هایی مثل `Connection reset`، `Broken pipe`، `Session closed` بلافاصله بعد از یک خطای سنگین.

## ۶. چک‌لیست یک‌دقیق‌ای (برای لحظهٔ حادثه)

- [ ] بازهٔ زمانی / Id درخواست مشخص است؟
- [ ] آخرین بلوک Trace مرتبط جدا شد؟
- [ ] آخرین `Caused by` خوانده شد؟
- [ ] اولین فریم پکیج ما یادداشت شد؟
- [ ] جملهٔ تشخیص یک‌خطی نوشته شد؟
- [ ] تکرار Retry از تحلیل حذف شد؟
- [ ] فایل:خط در IDE باز شد؟

## ۷. مثال روایی کوتاه

ترمینال ۲۰۰ خط است. شما:

1. `traceId=abc` را فیلتر می‌کنید → ۳ Trace می‌ماند.
2. هر سه یکسان‌اند (Retry) → یکی را برمی‌دارید.
3. آخرین Cause: `ConnectException: Connection refused`.
4. فریم شما: `PaymentClient.call:61`.
5. تشخیص: سرویس پرداخت روی آن Host بالا نیست / پورت غلط.
6. Spring Retry و Tomcat را باز نمی‌کنید.

## ۸. دام‌های اسکرول

- گیر کردن روی اولین Exception استارتاپ که هر بار هست.
- خواندن فقط پیام بدون Cause.
- باز کردن `DispatcherServlet` به‌عنوان مقصر.
- تحلیل هر ۵ Retry جداگانه.
- ترس از طول Trace — طول ≠ پیچیدگی علت.

## ۹. جمع‌بندی

شکار روش می‌خواهد: مرز بازه → آخرین بلوک → آخرین Cause → فریم شما → جملهٔ تشخیص → بعد ابزار. فصل بعد فیلتر پکیج را عمیق‌تر می‌کند.

---

**قبلی:** [۶. Cause](06-caused-by-suppressed-and-more-lines.md) · **بعدی:** [۸. فیلتر کد من در برابر Framework](08-filtering-your-code-vs-framework-frames.md)
