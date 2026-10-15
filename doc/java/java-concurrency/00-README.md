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

# راهنمای مسلط شدن به همزمانی و قفل‌ها در جاوا؛ از Race تا AQS و Virtual Thread

این مجموعه برای برنامه‌نویس جاوایی است که `Thread` و `synchronized` را «دیده»، اما وقتی دو Thread روی یک موجودی حساب می‌نویسند، یا سرویس زیر بار می‌ماند، نمی‌داند مشکل Visibility (قابلیت مشاهده) است، Atomicity (اتمی بودن)، Deadlock (بن‌بست)، یا فقط یک Thread Pool بدتنظیم‌شده.

> همزمانی در جاوا اول یک **مدل ذهنی** است، بعد یک API. قفل فقط یکی از ابزارهاست؛ گاهی Immutability (تغییرناپذیری)، Atomic، صف، یا جدا کردن State (حالت) ارزان‌تر و درست‌تر است.

## ۱. موضوع در یک نگاه

سه سؤال که باید قبل از هر `synchronized` از خود بپرسید:

1. **چه چیزی مشترک و Mutable است؟** اگر Shared Mutable State نباشد، Race (مسابقه) هم نیست.
2. **کدام Invariant باید حفظ شود؟** یک شمارنده؟ دو فیلد وابسته؟ یک صف و یک پرچم با هم؟
3. **کدام ابزار کمترین قدرتِ لازم را دارد؟** confinement → immutable → atomic / concurrent collection → lock → طراحی دوباره.

جریان روزمرهٔ درست:

```text
Shared State؟
  خیر → Thread جدا، بدون قفل
  بله → Invariant چند فیلدی؟
           خیر → اغلب Atomic / ConcurrentHashMap / volatile کافی است
           بله → یک قفل برای همان Invariant؛ بخش Critical را کوتاه نگه دارید
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی Concurrency در برابر Parallelism؛ Process، Thread، Core؛
- Race Condition، Lost Update، Check-Then-Act، Critical Section؛
- APIی `Thread`: `start`، `join`، `sleep`، Daemon، State؛
- Atomicity، Visibility، Ordering و نقش Java Memory Model (JMM)؛
- Intrinsic Lock با `synchronized`؛ `wait` / `notify` / `notifyAll`؛
- `volatile`؛ Safe Publication؛ Immutability و فیلد `final`؛
- `java.util.concurrent.locks`: `ReentrantLock`، `Condition`، `ReadWriteLock`، `StampedLock`؛
- کلاس‌های `Atomic*`، CAS و `VarHandle` در حد کاربردی تا Expert؛
- `ExecutorService`، سیاست رد، ForkJoin و Parallel Stream با احتیاط؛
- Synchronizerها: `CountDownLatch`، `CyclicBarrier`، `Semaphore`، `Phaser`؛
- Concurrent Collection و `BlockingQueue`؛
- Deadlock، Livelock، Starvation، Interrupt و Cancellation؛
- `CompletableFuture` به‌عنوان ابزار هماهنگی؛
- داخلی Monitor و AQS؛ Virtual Thread و Structured Concurrency؛
- Contention، False Sharing، تشخیص با Thread Dump و JFR؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست انتخاب ابزار.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- جزئیات کامل GC، JIT و نواحی حافظهٔ JVM به‌عنوان موضوع اصلی (→ [java-internals](../java-internals/00-README.md))؛
- قفل سطح پایگاه‌داده، Isolation Level و Optimistic Locking در ORM؛
- Reactive (Reactor / RxJava) به‌عنوان پارادایم جدا؛
- نوشتن Exploit، دور زدن امنیت، یا حمله به سرویس از طریق Thread Exhaustion به‌صورت عملیاتی؛
- سینتکس پایهٔ جاوا برای کسی که کلاس و Interface ندیده.

پیش‌فرض مخاطب: کلاس، Interface، Exception، Collection، و حداقل یک بار دیدن `new Thread(...)`. مثال‌ها روی JDK 17 یا ۲۱ LTS تست‌پذیرند؛ Virtual Thread نیاز به ۲۱ دارد.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی همزمانی: Concurrency در برابر Parallelism](01-concurrency-mental-model.md)
2. [Process، Thread، Core و زمان‌بندی از دید OS](02-process-thread-core-and-scheduling.md)
3. [Shared Mutable State: Race، Lost Update و Critical Section](03-shared-mutable-state-races-and-critical-section.md)
4. [APIی Thread: ساخت، start، join، sleep و Daemon](04-thread-api-start-join-sleep-daemon.md)
5. [سه مسئلهٔ اصلی: Atomicity، Visibility و Ordering](05-atomicity-visibility-and-ordering.md)

خروجی این سطح: می‌توانید بگویید چرا دو Thread روی یک متغیر مشکل می‌سازند، تفاوت Parallel با Concurrent چیست، و بدون قفل حدس نزنید «احتمالاً درست کار می‌کند».

### سطح دوم: Daily Use (قفل و هماهنگی روزمره)

6. [`synchronized`: Monitor، Reentrancy و دام‌های قفل روی this](06-synchronized-monitors-and-reentrancy.md)
7. [`wait`، `notify` و `notifyAll`: هماهنگی روی Monitor](07-wait-notify-and-monitor-coordination.md)
8. [`volatile`: پرچم، انتشار و چیزهایی که اتمی نیستند](08-volatile-flags-and-safe-publication.md)
9. [`ReentrantLock`: tryLock، Interruptible و Fairness](09-reentrantlock-trylock-interrupt-fairness.md)
10. [`Condition`: چند صف انتظار روی یک قفل](10-condition-await-signal.md)
11. [`ReadWriteLock` و `StampedLock`](11-readwritelock-and-stampedlock.md)
12. [کلاس‌های Atomic برای شمارنده و به‌روزرسانی تک‌فیلدی](12-atomic-classes-for-counters.md)
13. [`ExecutorService`: ارسال Task به‌جای ساخت Thread خام](13-executorservice-submitting-tasks.md)

خروجی این سطح: برای یک شمارنده، یک پرچم توقف، یک بخش Critical چند خطی، و یک Producer/Consumer ساده، ابزار درست را انتخاب و پیاده می‌کنید؛ `unlock` را در `finally` فراموش نمی‌کنید.

### سطح سوم: Intermediate (میانی)

14. [Java Memory Model و Happens-Before](14-java-memory-model-and-happens-before.md)
15. [Safe Publication، Immutability، `final` و Double-Checked Locking](15-safe-publication-immutability-and-dcl.md)
16. [Synchronizerها: Latch، Barrier، Semaphore و Phaser](16-synchronizers-latch-barrier-semaphore-phaser.md)
17. [Concurrent Collection و BlockingQueue](17-concurrent-collections-and-blocking-queues.md)
18. [Deadlock، Livelock، Starvation و ترتیب قفل](18-deadlock-livelock-starvation.md)
19. [Interrupt، Cancellation و Timeout](19-interruption-cancellation-and-timeouts.md)
20. [`CompletableFuture` برای هماهنگی چند کار](20-completablefuture-for-coordination.md)

خروجی این سطح: یک Data Race را با JMM توضیح می‌دهید، انتشار ناامن Reference را می‌شناسید، بن‌بست را با ترتیب قفل پیشگیری می‌کنید، و Task را با Interrupt درست لغو می‌کنید.

### سطح چهارم: Advanced و Expert

21. [داخلی Monitor: Mark Word، Inflation و Contention](21-monitor-internals-mark-word-and-inflation.md)
22. [AQS: State، صف، `park` / `unpark`](22-aqs-state-queue-park-unpark.md)
23. [CAS، `VarHandle`، ABA و الگوهای Lock-Free](23-cas-varhandle-aba-and-lock-free.md)
24. [Thread Pool از داخل: صف، Rejection و ForkJoin](24-thread-pool-internals-rejection-and-forkjoin.md)
25. [Virtual Thread، Pinning و Structured Concurrency](25-virtual-threads-pinning-structured-concurrency.md)
26. [Performance: Contention، False Sharing و خرد کردن قفل](26-performance-contention-false-sharing.md)
27. [عیب‌یابی: Thread Dump، JFR و قفل داغ](27-diagnostics-thread-dump-jfr-hot-locks.md)
28. [طراحی: انتخاب ابزار، انزوای State و قرارداد API](28-design-choosing-tools-and-isolating-state.md)
29. [آزمایشگاه عملی و پروژه‌های Expert](29-hands-on-labs-and-expert-projects.md)
30. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](30-reference-glossary-and-checklists.md)

خروجی این سطح: Dump را می‌خوانید و Owner قفل را پیدا می‌کنید، می‌دانید AQS چطور Thread را park می‌کند، Virtual Thread را جایی که I/O غالب است به‌کار می‌برید، و برای یک سرویس واقعی تصمیم قفل/بی‌قفل را با دلیل می‌نویسید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر مبانی Thread ضعیف است: از فصل ۱ تا ۵ شروع کنید؛ از فصل ۶ جلو نروید تا Race را روی کاغذ بکشید.
2. اگر هر روز کد سرویس می‌نویسید: ۶ تا ۱۳ هستهٔ کار است؛ ۹ و ۱۳ را جدی تمرین کنید.
3. اگر باگ «گاهی خراب می‌شود» دارید: ۱۴، ۱۵، ۱۸، ۱۹، سپس ۲۷.
4. اگر Throughput و Latency زیر بار مهم است: ۲۱ تا ۲۶.
5. فصل ۳۰ را کنار دست بگذارید؛ جدول انتخاب ابزار برای لحظهٔ طراحی است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است. جزئیات را یک‌بار عمیق نوشته‌ایم؛ جای دیگر فقط ارجاع است.

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا بروید |
|--------|-----------|
| JMM و قفل از دید Runtime/HotSpot | [java-internals — فصل ۱۵ و ۱۶](../java-internals/15-java-memory-model-and-happens-before.md) |
| Thread Dump، State و Deadlock از دید JVM | [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md) |
| Exception در Thread و `CompletableFuture` | [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md) |
| Process و حافظهٔ مجازی | [java-internals — فصل ۱](../java-internals/01-prerequisites-process-thread-and-virtual-memory.md) |

این مجموعه **مسیر برنامه‌نویس** است: از Race تا انتخاب قفل و Debug. مجموعهٔ internals همان موضوع را از لایهٔ JVM باز می‌کند.

## ۶. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱ LTS (HotSpot؛ Temurin / Corretto / Oracle). برای فصل ۲۵ حتماً ۲۱.
- IDE با Debugger و امکان Pause همهٔ Threadها.
- ترمینال برای `jcmd <pid> Thread.print` و در صورت نیاز JDK Mission Control برای JFR.

نسخه را با `java -version` ثبت کنید؛ Biased Locking در JDKهای جدید حذف شده، و رفتار Virtual Thread بین Early Access و ۲۱ پایدار فرق دارد.
