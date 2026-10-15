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

# ۱۳. Flood، Retry و چند Exception پشت‌سرهم

**هدف یادگیری:** انبوه لاگ را به «یک علت + پیامدها» کاهش دهید تا در سیل ترمینال غرق نشوید.

**پیش‌نیاز:** [فصل ۷](07-hunting-in-noisy-terminal-logs.md) و [فصل ۱۲](12-professional-exception-logging-mdc-correlation.md)

**خروجی پایان فصل:** بین Primary Failure، Retry Noise و Cascading Failure تمایز می‌گذارید.

---

## ۱. سه الگوی شلوغی

### ۱.۱ Flood تکراری یکسان

یک خطا در حلقه یا Consumer بی‌وقفه تکرار می‌شود:

```text
ERROR ... NullPointerException ...
ERROR ... NullPointerException ...
ERROR ... NullPointerException ...
```

کار: **یکی** را تحلیل کنید؛ بعد منبع حلقه را متوقف/درست کنید (پیام بد، poison message، …).

### ۱.۲ Retry آگاهانه

کتابخانه Retry همان کار را ۳–۵ بار می‌زند؛ هر بار Trace کامل.

کار: بفهمید Retry است (فاصلهٔ زمانی کوتاه، پیام یکسان)؛ فقط آخرین یا اولین را عمیق بخوانید. بپرسید آیا Retry برای این نوع خطا مناسب بوده (مثلاً Retry روی Duplicate معمولاً بی‌فایده است).

### ۱.۳ Cascade (آبشار)

یک شکست اولیه چند شکست ثانویه می‌سازد:

```text
1) OutOfMemoryError / pool exhausted
2) SQLException: connection closed
3) IllegalStateException: session closed
4) ClientAbort / Timeout در APIهای دیگر
```

کار: **اولین** خطای سنگین زمانی را پیدا کنید؛ بقیه را پیامد بدانید مگر خلافش ثابت شود.

## ۲. الگوریتم تمایز Primary در برابر Secondary

1. Timestampها را مرتب کنید.
2. اولین ERROR غیرتکراری در آن بازه را علامت بزنید.
3. اگر بلافاصله بعدش خطاهای «منبع بسته / قطع ارتباط» آمد → ثانویه.
4. اگر چند سرویس همزمان با یک Dependency fail شده‌اند → Dependency را اول چک کنید نه هر سرویس جدا.

واژه‌های رایج ثانویه: `closed`، `reset`، `aborted`، `broken pipe`، `pool exhausted` بعد از یک موج.

## ۳. حلقهٔ لاگ و Exception به‌عنوان کنترل جریان

اگر برای «مسیر عادی» از Exception استفاده شود (مثلاً برای هر miss کش)، ترمینال و CPU پر می‌شود. نشانه: نرخ ERROR خیلی بالا با پیام یکسان و بدون Severity واقعی.

درمان طراحی: مسیر عادی را بدون throw مدل کنید؛ Exception برای استثنا بماند (فصل ۱۴ و ۱۶).

## ۴. استراتژی کاهش نویز در کد

- Retry با Logging فقط در تلاش آخر (یا شمارنده بدون Trace هر بار)؛
- Circuit Breaker تا Flood نسازد؛
- Rate-limit لاگ برای خطای تکراری (با احتیاط؛ اصل علت را مخفی نکند)؛
- Dead Letter برای پیام سمی در صف.

## ۵. تمرین ذهنی

لاگ:

```text
10:00:01 ERROR ConnectException payment-host:443
10:00:02 ERROR ConnectException payment-host:443
10:00:03 ERROR ConnectException payment-host:443
10:00:03 ERROR NestedServletException ... Caused by: ConnectException
10:00:04 WARN  ClientAbortException
```

تشخیص: Primary = سرویس پرداخت در دسترس نیست؛ سه خط اول Retry؛ Nested همان علت؛ ClientAbort احتمالاً کلاینت قطع کرده — فرعی.

## ۶. جمع‌بندی

شلوغی ترمینال غالباً تکرار یک حقیقت است. یکی را عمیق بخوانید؛ آبشار را از ریشه بزنید؛ Retry را به‌عنوان نویز زمان‌بندی‌شده بشناسید.

---

**قبلی:** [۱۲. Logging](12-professional-exception-logging-mdc-correlation.md) · **بعدی:** [۱۴. استراتژی لایه‌ها](14-exception-strategy-across-application-layers.md)
