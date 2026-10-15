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

# ۱۵. Exception در Thread، Async و CompletableFuture

**هدف یادگیری:** خطاهایی را که در Thread دیگر می‌میرند و در ترمینال «گم» یا جدا ظاهر می‌شوند پیدا و تفسیر کنید.

**پیش‌نیاز:** [فصل ۱](01-exception-mental-model.md) و [فصل ۷](07-hunting-in-noisy-terminal-logs.md)

**خروجی پایان فصل:** برای `CompletableFuture` و Executor، می‌دانید Exception کجا می‌رود و در لاگ چه شکلی دارد.

---

## ۱. حقیقت مهم: Exception بین Threadها خودش سفر نمی‌کند

اگر در Thread B پرتاب شود و کسی آن را به Thread A برنگرداند، Thread A خبردار نمی‌شود. فقط:

- UncaughtExceptionHandler؛ یا
- لاگ داخل همان Thread؛ یا
- نتیجهٔ `Future` / Callback

ممکن است چیزی در ترمینال نشان دهد.

## ۲. Thread خام و Uncaught

```text
Exception in thread "pool-1-thread-3" java.lang.RuntimeException: boom
	at com.acme.jobs.SyncJob.run(SyncJob.java:20)
	...
```

عبارت `Exception in thread "..."` نشانهٔ Uncaught است. نام Thread را برای ارتباط با Executor نگه دارید.

برای سرویس‌ها همیشه Handler تنظیم کنید که `log.error("uncaught", e)` بزند.

## ۳. Future و `ExecutionException`

```java
try {
    future.get();
} catch (ExecutionException e) {
    Throwable cause = e.getCause(); // خطای واقعی
}
```

در لاگ اگر فقط `ExecutionException` دیدید، **Cause** را بخوانید — همان کار فصل ۶.

## ۴. CompletableFuture

خطاها اغلب به‌صورت `CompletionException` Wrap می‌شوند:

```java
CompletableFuture.supplyAsync(() -> callRemote())
    .whenComplete((ok, ex) -> {
        if (ex != null) {
            log.error("async failed", ex); // Cause را هم چاپ می‌کند
        }
    });
```

اگر هیچ `whenComplete` / `exceptionally` / join با handle نباشد، خطا ممکن است دیر یا در thread دیگر دیده شود و Correlation سخت شود.

`join()` در صورت خطا `CompletionException` می‌اندازد — باز هم `getCause()`.

## ۵. MDC و Threadهای فرزند

MDC معمولاً Thread-local است. اگر کار را به استخر Thread بدهید بدون کپی Context، لاگ Async **بدون traceId** می‌آید و شکار فصل ۷ می‌شکند.

راه‌حل‌ها: Task Decorator که MDC را کپی کند؛ یا Frameworkهای Observability با Context Propagation.

## ۶. `@Async` در Spring

Exception در متد `@Async` به Caller نمی‌رسد مگر از طریق `Future`. بدون رسیدگی، فقط در لاگ Handler دیده می‌شود — گاهی بعد از اینکه Request HTTP با ۲۰۰ برگشته. در ترمینال دنبال نام Thread Async و همان traceId بگردید (اگر propagate شده باشد).

## ۷. چک‌لیست Debug خطای «گاهی فقط در لاگ پس‌زمینه»

- [ ] نام Thread در خط Exception چیست؟
- [ ] آیا `ExecutionException` / `CompletionException` است و Cause دارد؟
- [ ] آیا Request HTTP موفق بوده ولی Job بعداً fail شده؟
- [ ] آیا traceId در آن خط هست؟
- [ ] آیا UncaughtExceptionHandler لاگ می‌کند؟

## ۸. جمع‌بندی

در Async، اول بپرسید Exception در کدام Thread مرده و چطور به لاگ رسیده. بعد همان قوانین Cause و فریم Application را اعمال کنید.

---

**قبلی:** [۱۴. استراتژی لایه‌ها](14-exception-strategy-across-application-layers.md) · **بعدی:** [۱۶. هزینه و Performance](16-exception-cost-fillinstacktrace-performance.md)
