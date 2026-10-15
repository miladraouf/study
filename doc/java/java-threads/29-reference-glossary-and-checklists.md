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

# ۲۹. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرور سریع قبل از طراحی، Code Review، یا حادثه Production.

**پیش‌نیاز:** هیچ؛ این فصل فهرست است. جزئیات در فصل‌های لینک‌شده.

**خروجی پایان فصل:** واژه‌نامه را برای گفت‌وگوی تیمی استفاده می‌کنید و چک‌لیست مناسب لحظه را اجرا می‌کنید.

---

## ۲۹.۱ واژه‌نامه

| اصطلاح | معنی کوتاه | فصل |
|--------|-------------|------|
| Thread | واحد اجرا با Stack؛ در جاوا `java.lang.Thread` | ۱–۴ |
| Process | فضای آدرس جدا؛ JVM معمولاً یک Process | ۱ |
| Platform Thread | نگاشت به OS Thread | ۱، ۲۳ |
| Virtual Thread | Thread سبک JVM؛ Carrier جدا | ۲۳ |
| Concurrency | چند کار در حال پیشرفت | ۱ |
| Parallelism | اجرای هم‌زمان واقعی روی چند Core | ۱، ۲۱ |
| Race Condition | درستی وابسته به Timing | ۵ |
| Data Race | دسترسی متضاد بدون HB به مکان غیراتمی | ۵، ۱۹ |
| Visibility | دیدن نوشتهٔ Thread دیگر | ۵، ۹، ۱۹ |
| Happens-Before | قرارداد ترتیب/مشاهده در JMM | ۱۹ |
| Monitor / Intrinsic Lock | قفل درونی Object؛ `synchronized` | ۷، ۲۴ |
| Reentrancy | همان Thread دوباره همان قفل را می‌گیرد | ۷ |
| Interrupt | درخواست تعاونی توقف | ۶ |
| Executor / Pool | اجرای Task روی تعداد محدود Thread | ۱۲ |
| Future | نتیجهٔ معوق + خطا | ۱۳ |
| CAS | Compare-And-Swap اتمی | ۱۷ |
| AQS | اسکلت صف+state برای قفل‌های j.u.c | ۲۴ |
| Contention | رقابت روی قفل/خط Cache | ۲۵ |
| False Sharing | دو متغیر روی یک Cache Line داغ | ۲۵ |
| Deadlock | چرخهٔ انتظار منبع | ۱۱، ۲۰ |
| Livelock | تلاش مکرر بدون پیشرفت | ۲۰ |
| Starvation | یک طرف هیچ‌وقت منبع نمی‌گیرد | ۲۰ |
| Backpressure | محدود کردن تولید به مصرف | ۱۵، ۲۶ |
| Bulkhead | جداسازی منبع بین بخش‌ها | ۱۲، ۲۶ |
| ThreadLocal / MDC | Context چسبیده به Thread | ۱۰، ۲۲ |
| ScopedValue | Context محدود به Scope (Loom) | ۲۳ |
| Structured Concurrency | عمر فرزند ≤ والد | ۲۳ |
| Work-Stealing | دزدیدن Task از Worker دیگر (FJP) | ۲۱ |
| Publication | رساندن Reference به Thread دیگر | ۹ |

## ۲۹.۲ چه ابزار برای چه کار

```text
شمارندهٔ ساده              → AtomicInteger / LongAdder (آمار داغ)
پرچم توقف                  → volatile boolean یا Interrupt
بخش بحرانی چندفیلدی        → synchronized یا ReentrantLock
صبر شرطی                   → Condition یا BlockingQueue
Map مشترک                  → ConcurrentHashMap + compute*
کار پس‌زمینه               → Executor کران‌دار / VT برای I/O
چند نتیجهٔ موازی I/O       → CF با Pool یا Structured Scope یا VT ترتیبی+join
CPU تجزیهپذیر              → ForkJoin / parallel stream با احتیاط
محدودیت منبع               → Semaphore + اندازهٔ Connection Pool
یک‌بار انتظار N کار        → CountDownLatch یا invokeAll
```

## ۲۹.۳ چک‌لیست Code Review

- [ ] Task به Pool/VT رفته نه `new Thread` در حلقه؟
- [ ] دادهٔ مشترک و قفل Guard مشخص است؟
- [ ] `++` / check-then-act بدون Atomic/قفل نیست؟
- [ ] `InterruptedException` Restore یا Re-throw شده؟
- [ ] `lock.unlock` در `finally`؟
- [ ] I/O داخل قفل نیست؟
- [ ] ترتیب چند قفل مستند است؟
- [ ] صف کران دارد؟ سیاست Reject چیست؟
- [ ] `Future.get` بدون Timeout روی Thread وب نیست؟
- [ ] CF بدون Executor روی commonPool برای I/O نیست؟
- [ ] ThreadLocal/MDC در `finally` پاک می‌شود؟
- [ ] Exception Task لاگ/متریک/`handle` دارد؟
- [ ] VT بدون سقف روی DB نیست؟
- [ ] Listener/Alien Method زیر قفل صدا نمی‌شود؟

## ۲۹.۴ چک‌لیست هنگ Production

1. سه `jcmd <pid> Thread.print` با فاصله.
2. Deadlock detector و سپس BLOCKED در برابر parking در برابر socket.
3. متریک Pool: active، queued، rejected.
4. متریک DB/HTTP client: pending connections.
5. CPU و GC را جدا کنید (java-internals).
6. نام Thread غالب را به کد وصل کنید.
7. بعد از Fix، Stress تست Lab J/پروژه را اضافه کنید.

## ۲۹.۵ چک‌لیست Shutdown

- [ ] `shutdown` سپس `awaitTermination` سپس `shutdownNow`
- [ ] Taskها Interrupt را رعایت می‌کنند
- [ ] صف باقی‌مانده مشخص است (drain یا drop)
- [ ] هوک برای SIGTERM در Container
- [ ] Daemon تنها مسئول Commit نهایی نیست

## ۲۹.۶ اشتباهات یک‌خطی

- `t.run()` به‌جای `t.start()`
- `catch (InterruptedException e) {}`
- `Executors.newCachedThreadPool()` روی ورودی عمومی
- `HashMap` بین Threadها
- دو `synchronized` با ترتیب معکوس
- `volatile` برای `++`
- `parallelStream()` روی I/O
- امید به Priority به‌جای صف

## ۲۹.۷ مسیر مرور سریع بر اساس نقش

| نقش | فصل‌ها |
|------|--------|
| تازه‌کار جاوا | ۱–۷، ۱۱، ۲۹ |
| Backend روزمره | ۱۲، ۱۳، ۱۵، ۱۸، ۲۰، ۲۲، ۲۳ |
| Performance | ۱۹، ۲۱، ۲۴، ۲۵ |
| Architect | ۲۳، ۲۶، ۲۷ |

## ۲۹.۸ جمع‌بندی مجموعه

Thread واحد اجرا است؛ Task واحد کار است؛ Heap محل اشتراک و محل باگ است. ایمنی از مالکیت داده می‌آید، بعد از قفل درست، بعد از Pool با سقف، بعد از مشاهده‌پذیری. Virtual Thread مقیاس I/O می‌دهد نه معافیت از Race. با Dump حرف بزنید، با Stress دروغ تست ترتیبی را خنثی کنید.

---

**قبلی:** [۲۸. آزمایشگاه](28-hands-on-labs-and-expert-projects.md) · **بعدی:** [فهرست مجموعه](00-README.md)
