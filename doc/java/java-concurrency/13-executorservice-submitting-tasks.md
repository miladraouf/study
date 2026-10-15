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

# ۱۳. `ExecutorService`: ارسال Task به‌جای ساخت Thread خام

**هدف یادگیری:** واحد کار را از کارگر جدا کنید؛ Pool بسازید، Submit کنید، و Shutdown را درست انجام دهید.

**پیش‌نیاز:** [فصل ۴](04-thread-api-start-join-sleep-daemon.md)

**خروجی پایان فصل:** `execute`/`submit`، `Future.get`، و `shutdown`/`awaitTermination` را در یک سرویس کوچک به‌کار می‌برید و می‌دانید چرا `CachedThreadPool` بی‌حد خطرناک است.

---

## ۱. مدل Task

```java
ExecutorService pool = Executors.newFixedThreadPool(8);
pool.execute(() -> handle(request));
```

شما Thread نمی‌سازید؛ Task می‌فرستید. تعداد کارگران محدود می‌ماند. جزئیات صف و Rejection: [فصل ۲۴](24-thread-pool-internals-rejection-and-forkjoin.md).

## ۲. `execute` در برابر `submit`

| متد | ورودی | خطا | نتیجه |
|-----|--------|-----|--------|
| `execute(Runnable)` | بدون نتیجه | اگر Uncaught در Thread بپرد، بسته به Handler | ندارد |
| `submit(Runnable)` | `Future<?>` | Exception داخل `Future.get` به‌صورت `ExecutionException` | `null` |
| `submit(Callable<T>)` | `Future<T>` | همان | مقدار برگشتی |

برای کار با نتیجه یا خطا، `submit` + `get` (یا `CompletableFuture` — [فصل ۲۰](20-completablefuture-for-coordination.md)).

```java
Future<Integer> f = pool.submit(() -> compute());
int v = f.get(); // منتظر می‌ماند؛ InterruptedException / ExecutionException
```

`get(timeout)` برای نماندن ابدی.

## ۳. کارخانه‌های `Executors`

| کارخانه | رفتار | هشدار |
|---------|--------|--------|
| `newFixedThreadPool(n)` | n کارگر، صف نامحدود LinkedBlockingQueue | اگر Submit سریع‌تر از مصرف باشد حافظه می‌ترکد |
| `newCachedThreadPool()` | کارگران به‌اندازهٔ نیاز، Timeout ۶۰s | انفجار Thread زیر بار ناگهانی |
| `newSingleThreadExecutor()` | یک کارگر، ترتیب Taskها | همان صف نامحدود |
| `newScheduledThreadPool(n)` | تأخیر و دوره‌ای | مثل ثابت + زمان‌بندی |
| `newVirtualThreadPerTaskExecutor()` | هر Task یک Virtual Thread (۲۱+) | [فصل ۲۵](25-virtual-threads-pinning-structured-concurrency.md) |

در Production اغلب `ThreadPoolExecutor` را **صریح** با کران صف و `CallerRunsPolicy` / رد کردن می‌سازید، نه کارخانهٔ بی‌کران.

## ۴. Shutdown

```java
pool.shutdown(); // Taskهای جدید رد؛ موجودی تمام شود
if (!pool.awaitTermination(30, TimeUnit.SECONDS)) {
    pool.shutdownNow(); // Interrupt به کارگران
    pool.awaitTermination(10, TimeUnit.SECONDS);
}
```

- `shutdown`: مهربان.
- `shutdownNow`: تلاش برای توقف؛ لیست Taskهای اجرا‌نشده برمی‌گردد. Task باید Interrupt را رعایت کند — [فصل ۱۹](19-interruption-cancellation-and-timeouts.md).

بدون Shutdown در برنامه‌های کوتاه، JVM ممکن است به‌خاطر Non-daemon worker زنده بماند.

## ۵. نام Thread و Handler

```java
new ThreadPoolExecutor(
    4, 4, 0, TimeUnit.MILLISECONDS,
    new ArrayBlockingQueue<>(100),
    r -> {
        Thread t = new Thread(r);
        t.setName("api-worker-" + t.getId());
        t.setUncaughtExceptionHandler((th, ex) -> log.error(th.getName(), ex));
        return t;
    },
    new ThreadPoolExecutor.CallerRunsPolicy());
```

نام در Dump واجب است. `CallerRunsPolicy` فشار را به Submitکننده برمی‌گرداند (Backpressure ساده).

## ۶. دام‌ها

- `Future.get` روی همان Thread Pool که باید کار را اجرا کند → Deadlock اشباع (همه منتظر نتیجهٔ Taskی که در صف است).
- صف نامحدود + نرخ ورود بالا → `OutOfMemoryError`.
- بلعیدن Exception در `execute(Runnable)` بدون Handler.
- `invokeAll` بدون Timeout در Request کاربر.

## ۷. اولین انتخاب عملی

برای سرویس I/O-bound با Thread کلاسیک: اندازهٔ Pool را با اندازه بگیرید (شروع: چند برابر Core، نه هزار). برای CPU-bound: حدود تعداد Core. برای جاوا ۲۱ و I/O زیاد: Virtual Thread per task را در فصل ۲۵ بسنجید.

## ۸. جمع‌بندی

- Task بفرستید، Thread نسازید.
- صف را کران‌دار کنید؛ Shutdown را بنویسید.
- `get` روی همان Pool را قفل مرگ نکنید.

---

**قبلی:** [۱۲. Atomic](12-atomic-classes-for-counters.md) · **بعدی:** [۱۴. JMM](14-java-memory-model-and-happens-before.md)
