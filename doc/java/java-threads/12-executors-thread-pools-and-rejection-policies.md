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

# ۱۲. Executor، Thread Pool و سیاست رد Task

**هدف یادگیری:** کار را به‌صورت Task به Pool بسپارید، نوع Pool را با نوع کار جور کنید، و Shutdown و Rejection را عمداً طراحی کنید — نه با `Executors.newCachedThreadPool` بی‌فکر.

**پیش‌نیاز:** [فصل ۱۱](11-everyday-pitfalls-and-first-deadlocks.md)؛ Task در برابر Thread از [فصل ۲](02-mental-model-why-threads-and-shared-memory.md)

**خروجی پایان فصل:** یک `ThreadPoolExecutor` با کران، صف، `ThreadFactory` و `RejectedExecutionHandler` می‌سازید؛ می‌دانید چرا `newFixedThreadPool` با صف نامحدود می‌تواند حافظه را پر کند.

---

## ۱۲.۱ چرا Pool؟

ساخت Platform Thread گران است؛ تعداد باید سقف داشته باشد. Executor جدا می‌کند:

```text
submit(Task) → صف → Worker Threadها → اجرا
```

شما «چند کار» می‌فرستید؛ Pool «چند اجراکننده» را مدیریت می‌کند.

```java
try (ExecutorService pool = Executors.newFixedThreadPool(8,
        Thread.ofPlatform().name("img-", 0).factory())) {
    pool.submit(() -> resize(path));
} // از Java 19: AutoCloseable → shutdown + await
```

در JDKهای قدیمی‌تر: `shutdown()` سپس `awaitTermination`. بدون Shutdown، Workerهای غیر-Daemon JVM را زنده نگه می‌دارند.

## ۱۲.۲ نقشه‌ای از کارخانه‌های `Executors`

| کارخانه | رفتار | خطر |
|---------|--------|------|
| `newFixedThreadPool(n)` | n Thread، صف **نامحدود** | صف رشد می‌کند تا RAM تمام شود |
| `newCachedThreadPool()` | Thread به‌ازای کار اگر همه مشغول؛ idle را می‌کشد | انفجار Thread در Burst |
| `newSingleThreadExecutor()` | یک Thread، صف نامحدود | سریال‌سازی خوب؛ صف بی‌کران |
| `newScheduledThreadPool(n)` | زمان‌بندی delay/periodic | همان ریسک صف؛ periodic overlapping |
| `newWorkStealingPool()` | روی ForkJoinPool مشترک‌مانند | برای Blocking I/O مناسب نیست |
| `newVirtualThreadPerTaskExecutor()` | هر Task یک Virtual Thread | سقف را روی منبع پایین‌دستی بگذارید |

برای Production معمولاً **خودتان** `ThreadPoolExecutor` بسازید تا کران‌ها صریح باشند.

## ۱۲.۳ آناتومی `ThreadPoolExecutor`

پارامترهای اصلی:

- `corePoolSize` / `maximumPoolSize`
- `keepAliveTime` برای Threadهای اضافه
- `workQueue`
- `threadFactory`
- `handler` وقتی Task پذیرفته نشود

قانون کمتر شناخته‌شده: اگر صف **کران‌دار** پر نشده، Thread بالاتر از core ساخته **نمی‌شود**. ترتیب:

1. اگر Worker کمتر از core → Thread جدید.
2. وگرنه سعی کن در صف بگذار.
3. اگر صف پر → تا max Thread بساز.
4. اگر max هم رسید → Reject.

پس `max=32` با `LinkedBlockingQueue` نامحدود practically هرگز از core بالاتر نمی‌رود. برای «صف کوچک + انفجار کنترل‌شدهٔ Thread» از `ArrayBlockingQueue` با ظرفیت محدود استفاده کنید.

## ۱۲.۴ انتخاب صف و اندازه

- **CPU-bound:** اندازه نزدیک تعداد Core (یا Core+1). صف کوتاه؛ Overflow را Reject یا Caller-Runs.
- **I/O-bound با Platform Thread:** بزرگ‌تر از تعداد Core، اما سقف را با محدودیت DB/HTTP بسنجید نه با حس.
- **Virtual Thread:** Pool پلتفرمی برای I/O لزوماً لازم نیست؛ باز هم Bulkhead روی Connection Pool.

فرمول جادویی `nThreads = nCpu * (1 + wait/compute)` تقریبی است؛ اندازه‌گیری با متریک صف و Latency معتبرتر است.

## ۱۲.۵ سیاست رد (`RejectedExecutionHandler`)

| سیاست | رفتار |
|--------|--------|
| `AbortPolicy` (پیش‌فرض) | `RejectedExecutionException` |
| `CallerRunsPolicy` | Task روی Thread ارسال‌کننده اجرا می‌شود (Backpressure طبیعی) |
| `DiscardPolicy` | سکوت؛ Task می‌میرد — تقریباً همیشه غلط |
| `DiscardOldestPolicy` | قدیمی‌ترین صف دور ریخته می‌شود — فقط با دلیل کسب‌وکاری |

`CallerRuns` وقتی Producer همان Thread درخواست HTTP است، Latency همان Request را فدا می‌کند تا سیستم نریزد — اغلب درست‌تر از صف بی‌نهایت.

## ۱۲.۶ Shutdown درست

```java
pool.shutdown(); // Taskهای جدید رد؛ صف موجود اجرا می‌شود
if (!pool.awaitTermination(30, TimeUnit.SECONDS)) {
    pool.shutdownNow(); // interrupt به Workerها
    pool.awaitTermination(10, TimeUnit.SECONDS);
}
```

`shutdownNow` فقط Interrupt می‌فرستد؛ اگر Task Interrupt را ببلعد، صبر می‌ماند (فصل ۶). هوک `Runtime.addShutdownHook` برای سرور.

`close()` در JDK 19+ معادل الگوی بالا است.

## ۱۲.۷ `ThreadFactory` و نام

بدون نام، Dump پر از `pool-2-thread-3` است. `Thread.ofPlatform().name("pay-worker-", 0).factory()` یا Guava `ThreadFactoryBuilder`. UncaughtExceptionHandler را روی Factory بگذارید.

## ۱۲.۸ چند Pool بهتر از یک Pool غول‌آسا

جدا کنید: CPU سنگین، I/O پرداخت، Scheduler. تا کار CPU صف پرداخت را خفه نکند (Bulkhead). یک Pool مشترک برای همهٔ نوع کار، Failure را پخش می‌کند.

## ۱۲.۹ جمع‌بندی

Task بفرستید نه Thread خام. صف نامحدود را با «هرگز Reject نمی‌شویم» اشتباه نگیرید. `ThreadPoolExecutor` را با کران، نام، و سیاست رد صریح بسازید. Shutdown بخشی از قرارداد است.

---

**قبلی:** [۱۱. دام‌ها و Deadlock](11-everyday-pitfalls-and-first-deadlocks.md) · **بعدی:** [۱۳. Callable و Future](13-callable-future-timeout-and-cancellation.md)
