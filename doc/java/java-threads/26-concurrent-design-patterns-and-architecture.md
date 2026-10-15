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

# ۲۶. الگوهای طراحی Concurrent و معماری

**هدف یادگیری:** به‌جای پاشیدن `synchronized` روی سرویس، یک استراتژی مالکیت داده و مرز هم‌روندی انتخاب کنید که با دامنهٔ کسب‌وکار جور باشد.

**پیش‌نیاز:** فصل‌های ۱۲ تا ۲۳ به‌صورت مفهومی

**خروجی پایان فصل:** برای یک ماژول می‌گویید Confinement است یا Actor-مانند یا Shared-with-CHM؛ Bulkhead و Backpressure را در معماری می‌گذارید؛ و مرز Reactive را می‌شناسید.

---

## ۲۶.۱ سؤال اول: داده مال کیست؟

هر باگ Concurrent از مالکیت مبهم می‌آید. سه استراتژی اصلی:

| استراتژی | ایده | مثال |
|-----------|------|------|
| **Thread Confinement** | فقط یک Thread می‌نویسد | GUI Swing EDT؛ حالت Request روی VT |
| **Instance Confinement** | شیء داخلی از قفل بیرونی خارج نمی‌شود | لیست خصوصی + همهٔ دسترسی‌ها synchronized روی Owner |
| **Shared + Thread-safe** | ساختار آماده یا قفل مستند | CHM برای Session؛ حساب با قفل per-id |
| **Message passing** | کپی/انتقال مالکیت از طریق صف | Worker تنها مالک Job بعد از `take` |

ترکیب خوب: Request روی یک VT (coninement)، اشتراک فقط از طریق سرویس‌های thread-safe با API مشخص.

## ۲۶.۲ Immutable + Snapshot

وضعیت را عوض نکنید؛ نسخهٔ جدید منتشر کنید (`AtomicReference<ImmutableGraph>`). خواننده‌ها بدون قفل Snapshot می‌گیرند. نوشتن ممکن است Retry CAS بخواهد. مناسب Config، Routing Table، Policy.

اگر Write زیاد و ساختار بزرگ است، هزینهٔ کپی غالب می‌شود → ساختار persistent یا قفل دانه‌ریز.

## ۲۶.۳ Producer–Consumer و Pipeline

مراحل را با `BlockingQueue` کران‌دار جدا کنید. هر مرحله Pool یا VT خودش. شکست یک مرحله نباید بدون سیاست، صف قبلی را بی‌نهایت کند.

Poison Pill: شیء پایانی برای اعلام EOF به Consumerها — وقتی تعداد Consumer ثابت است. با Interrupt+Shutdown اغلب تمیزتر است.

## ۲۶.۴ Worker اختصاصی (Actor سبک)

یک Thread/VT + یک صف inbox. همهٔ mutation همان موجودیت از inbox می‌گذرد → بدون قفل داخل Actor. مقیاس: یک Actor per aggregate (مثلاً per `orderId`) با Executor و `hash(id)`.

خطر: کار CPU داخل Actor Latency بقیهٔ پیام‌های همان id را می‌کشد. کار سنگین را بیرون offload کنید و نتیجه را پیام کنید.

این Actor کامل Erlang نیست؛ الگوی مالکیت است.

## ۲۶.۵ Bulkhead

جدا کردن منابع تا شکست پرداخت، جست‌وجو را نکشد: Pool جدا، Semaphore جدا، Timeout جدا. یک `Executor` غول برای همهٔ Outbound یعنی یک API کند همه را می‌گیرد.

Circuit Breaker (کتابخانه‌ای) مکمل است: بعد از آستانهٔ خطا، سریع fail — موضوع کامل Resilience خارج از این مجموعه است؛ جایش کنار Bulkhead است.

## ۲۶.۶ Backpressure

تولیدکننده نباید سریع‌تر از مصرف‌کننده بدون حد باشد. ابزار: صف کران‌دار، `CallerRuns`، Semaphore، Reactive Streams `request(n)`. VT بدون سقف روی ورود HTTP همان انفجار را به DB می‌برد — Backpressure را به لایهٔ منبع ببرید.

## ۲۶.۷ Idempotency و Retry

Concurrent Retry (Timeout + تکرار) بدون Idempotency یعنی دو شارژ کارت. طراحی هم‌روندی بدون معناشناسی کسب‌وکار ناقص است. کلید Idempotency در CHM یا DB Unique.

## ۲۶.۸ مرز با Reactive و Framework

- **کد blocking + VT:** مدل ذهنی این مجموعه؛ ساده برای تیم JDBC.
- **Reactor/WebFlux:** Threadهای کم، غیرمسدود؛ ThreadLocal شکسته مگر Context Reactor؛ کتابخانهٔ blocking را آنجا صدا نزنید.
- **Spring `@Async`:** فقط یک `submit` به Executor؛ همهٔ قوانین Pool و MDC این مجموعه اعمال می‌شود.
- **Servlet Container:** خودش Pool دارد؛ `new Thread` نسازید؛ VT mode را از Container روشن کنید نه با Thread خام موازی.

دو مدل را در یک Request قاطی نکنید (subscribe Reactor داخل VT بدون مرز مشخص).

## ۲۶.۹ API سرویس thread-safe

در Javadoc بگویید:

- این کلاس thread-safe است / نیست / برای تک‌Thread است؛
- کدام متدها مرکب‌اند و اتمی نیستند (`contains`+`put`)؛
- آیا Listener زیر قفل صدا می‌شود (نباید).

`Collections.unmodifiableX` فقط نمای فقط‌خواندنی است؛ اگر backing mutable باشد و Thread دیگر عوض کند، امن نیست. برای انتشار: کپی Immutable.

## ۲۶.۱۰ جمع‌بندی

معماری Concurrent یعنی مالکیت، مرز، سقف منبع، و سیاست شکست — نه انتخاب بین `synchronized` و `Lock`. اول داده را محدود کنید؛ بعد صف؛ بعد قفل دانه‌ریز. Bulkhead و Backpressure را مثل Feature ببینید نه Tuning بعدی.

---

**قبلی:** [۲۵. Performance](25-performance-contention-false-sharing-and-tuning.md) · **بعدی:** [۲۷. تست و Production](27-testing-jcstress-and-diagnosing-production.md)
