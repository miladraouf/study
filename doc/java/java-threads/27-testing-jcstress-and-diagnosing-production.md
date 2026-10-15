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

# ۲۷. تست Concurrency و تشخیص در Production

**هدف یادگیری:** تست واحد ترتیبی را با Stress و مدل‌سازی حافظه تکمیل کنید، و در Production با Dump/JFR/متریک بین قفل، I/O، Pool و GC فرق بگذارید.

**پیش‌نیاز:** [فصل ۲۰](20-deadlock-livelock-starvation-and-dumps.md)، [فصل ۲۵](25-performance-contention-false-sharing-and-tuning.md)

**خروجی پایان فصل:** یک تست Stress با چند Thread و Assert روی Invariant می‌نویسید؛ محدودیت تست معمولی را می‌گویید؛ و چک‌لیست حادثهٔ Production را اجرا می‌کنید.

---

## ۲۷.۱ چرا JUnit سبز دروغ می‌گوید؟

تست تک‌نخی Race را نمی‌بیند. تست چندنخی بدون تکرار و بدون Load، روی CI تک‌هسته‌ای، ممکن است همیشه سبز باشد. Sleep برای «همگام‌سازی» تست را شکننده و کند می‌کند.

هدف تست Concurrent:

1. **Invariant:** بعد از N عمل موازی، مقدار نهایی/مجموعه معتبر است.
2. **Progress:** با Timeout تمام می‌شود (Deadlock نمی‌ماند).
3. **لغو:** Interrupt مسیر را می‌بندد و منبع آزاد می‌شود.
4. **Isolation:** ThreadLocal/MDC نشت نمی‌کند.

## ۲۷.۲ الگوی Stress ساده

```java
int nThreads = 16;
int nEach = 10_000;
ExecutorService pool = Executors.newFixedThreadPool(nThreads);
CountDownLatch start = new CountDownLatch(1);
CountDownLatch done = new CountDownLatch(nThreads);
AtomicInteger errors = new AtomicInteger();

for (int t = 0; t < nThreads; t++) {
    pool.execute(() -> {
        try {
            start.await();
            for (int i = 0; i < nEach; i++) {
                counter.increment();
            }
        } catch (Exception e) {
            errors.incrementAndGet();
        } finally {
            done.countDown();
        }
    });
}
start.countDown();
assertTrue(done.await(30, TimeUnit.SECONDS));
pool.shutdownNow();
assertEquals(0, errors.get());
assertEquals(nThreads * nEach, counter.get());
```

Latch شروع، رقابت واقعی می‌سازد. Timeout روی `await` تست را در Deadlock نامحدود نمی‌گذارد.

این **اثبات** ایمنی نیست؛ افزایش شانس دیدن باگ است. چند بار در CI با `-Xmx` محدود و گاهی `taskset` تک‌هسته/چندهسته.

## ۲۷.۳ jcstress و TLA+ (سطح Expert)

[OpenJDK jcstress](https://github.com/openjdk/jcstress) برای دیدن نتایج ممنوع JMM (مثلاً مقدار غیرممکن بدون HB) طراحی شده. وقتی کلاس همگام‌سازی **خودتان** می‌نویسید، نه برای هر سرویس Spring.

برای پروتکل پیچیده (Raft-مانند، صف سفارشی): مدل TLA+/Alloy خارج از جاوا؛ اینجا فقط بدانید تست اجرایی جایگزین Spec نیست.

## ۲۷.۴ ابزار تست کاربردی

- `ExecutorService` با اندازهٔ ثابت در تست؛ بعد `shutdownNow`.
- `assertTimeoutPreemptively` با احتیاط (Thread را می‌کشد؛ ممکن است قفل خراب بماند — بهتر Timeout روی latch).
- Awaitility برای شرایط؛ باز هم Sleep ثابت ترجیح داده نشود.
- Testcontainers + چند کلاینت واقعی برای Deadlock با DB.
- Chaos: kill یک Task، قطع شبکه، پر کردن Pool.

Virtual Thread در تست: همان Invariant؛ تعداد Task را بالا ببرید تا نشت منبع دیده شود.

## ۲۷.۵ چه چیزی را تست نکنید

«این متد سریع‌تر از آن است» در تست واحد بدون JMH. «هرگز Deadlock نمی‌شود» بدون مدل قفل. `Thread.sleep` برای منتظر ماندن نتیجه — به‌جای `Future.get(timeout)` یا Latch.

## ۲۷.۶ Production: درخت تصمیم Latency

```text
p99 بالا
  ├─ CPU اپ بالا؟ → پروفایل متد / GC / JIT
  ├─ CPU پایین، Threadها BLOCKED/park؟ → Dump ×۳ → قفل / صف
  ├─ RUNNABLE در socketRead؟ → پایین‌دستی / شبکه
  ├─ صف Executor پر / Reject؟ → اندازه و Backpressure
  └─ VT زیاد + DB pool wait؟ → سقف منبع نه تعداد VT
```

ابزار: `jcmd Thread.print`، JFR `lock`/`jdk.JavaMonitorEnter`، متریک Micrometer `executor.*`، متریک Hikari `pending`/`active`.

لاگ Correlation از فصل ۲۲ برای وصل کردن Request به Thread name.

## ۲۷.۷ Heap و Thread با هم

OOM با هزاران Thread: Stack + شیء صف. Native memory برای Thread OS. در Container، `threads` ulimit. متریک `jvm.threads.live` را Alert کنید.

## ۲۷.۸ بعد از حادثه

Dump و JFR را آرشیو کنید. Reproduce با همان اندازهٔ Pool. Fix را با تست Stress که قبلاً fail نمی‌شد (حالا با ترتیب قفل معکوس) قفل کنید تا رجعت نکند.

## ۲۷.۹ جمع‌بندی

تست Concurrent یعنی Invariant + Timeout + تکرار؛ نه Sleep. jcstress برای پروتکل حافظه است. Production با Dump و متریک منبع حرف می‌زند. سبز بودن CI تک‌نخی هیچ ادعایی دربارهٔ Race ندارد.

---

**قبلی:** [۲۶. طراحی](26-concurrent-design-patterns-and-architecture.md) · **بعدی:** [۲۸. آزمایشگاه](28-hands-on-labs-and-expert-projects.md)
