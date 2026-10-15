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

# راهنمای جامع Thread و برنامه‌نویسی چندنخی در جاوا؛ از صفر تا Expert

این مجموعه برای برنامه‌نویس جاوایی است که `new Thread(...).start()` را دیده، یا در Spring یک `@Async` زده، اما می‌خواهد دقیق بداند Thread (رشتهٔ اجرایی) چیست، Race (رقابت روی دادهٔ مشترک) از کجا می‌آید، قفل چه تضمینی می‌دهد، Thread Pool (استخر ترد) را چطور اندازه می‌گیرد، و Virtual Thread (ترد مجازی) کی جایگزین Platform Thread (ترد سیستم‌عامل) می‌شود.

> جاوا Concurrent (هم‌روند) است چون چند Thread روی **یک Heap مشترک** کار می‌کنند. بیشتر باگ‌های این حوزه «عجیب» به نظر می‌رسند چون CPU، Cache و کامپایلر ترتیب و مشاهده‌پذیری را طبق قرارداد Java Memory Model (مدل حافظهٔ جاوا) جابه‌جا می‌کنند — نه طبق شهود ترتیبی شما.

## ۱. موضوع در یک نگاه

سه لایه که باید همیشه جدا بمانند:

1. **واحد اجرا** — Thread، Virtual Thread، Task داخل Executor (اجراکننده).
2. **هماهنگی روی دادهٔ مشترک** — `synchronized`، `Lock`، `volatile`، Atomic (اتمی)، ساختارهای `java.util.concurrent`.
3. **قرارداد حافظه** — Happens-Before (قبل‌آمدن)، Visibility (مشاهده‌پذیری)، Ordering (ترتیب).

جریان ذهنی روزمره:

```text
کار را Task کنید، نه Thread خام
  → Executor / Virtual Thread مناسب انتخاب کنید
  → دادهٔ مشترک را محدود یا Immutable کنید
  → اگر اشتراک لازم است: قفل / Concurrent Collection / Atomic با دلیل
  → لغو، Timeout، Exception و مشاهده‌پذیری را طراحی کنید
```

سه پرسش قبل از هر تصمیم Concurrency:

- **آیا اصلاً به اشتراک حافظه نیاز است؟** (Confinement و Immutability ارزان‌تر از قفل‌اند.)
- **کار CPU-bound است یا I/O-bound؟** (اندازهٔ Pool و Virtual Thread از اینجا مشخص می‌شود.)
- **شکست یعنی چه؟** (Timeout، Cancel، Deadlock، نشت ThreadLocal، صف پر.)

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- Process در برابر Thread، Concurrency در برابر Parallelism، مدل ذهنی Shared Memory؛
- ساخت Thread، `Runnable`، چرخهٔ حیات، Daemon، نام‌گذاری، اولویت؛
- Race، Visibility، `synchronized`، `wait`/`notify`، `volatile`، Immutable Publication؛
- Interrupt (وقفهٔ تعاونی)، `join`، `sleep`، Uncaught Exception؛
- ExecutorService، سیاست رد Task، `Callable`/`Future`، لغو و Timeout؛
- `ReentrantLock`، `ReadWriteLock`، `Condition`؛
- Concurrent Collectionها، BlockingQueue، Synchronizerها (Latch، Barrier، Semaphore، Phaser)؛
- Atomic، CAS، مقدمهٔ Lock-Free؛
- `CompletableFuture` روزمره و ترکیب Async؛
- JMM و Happens-Before در حد کاربردی تا Expert؛
- Deadlock، Livelock، Starvation و خواندن Thread Dump؛
- ForkJoinPool، Parallel Stream و دام‌های رایج؛
- ThreadLocal، MDC، نشت Context؛
- Virtual Thread، Structured Concurrency و ScopedValue؛
- داخل قفل: Monitor، AQS؛ Contention، False Sharing، Tuning؛
- الگوهای طراحی Concurrent، تست، تشخیص Production؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- سینتکس پایهٔ جاوا برای کسی که کلاس و Interface ندیده؛
- Reactive کامل (Project Reactor / RxJava) به‌عنوان موضوع اصلی — فقط مرز با Thread (→ [java-reactive](../java-reactive/00-README.md))؛
- نوشتن JVM یا Scheduler سیستم‌عامل از صفر؛
- جزئیات GC/JIT فراتر از اثرشان روی Thread (→ مجموعهٔ [java-internals](../java-internals/00-README.md))؛
- Exploit، دور زدن امنیت، یا حمله به Timing.

پیش‌فرض مخاطب: کلاس، Interface، Exception، Collection، و اجرای برنامه با JDK. Thread از صفر آموزش داده می‌شود؛ فرض نمی‌کنیم Concurrency بلد هستید.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: Process، Core، Concurrency و Parallelism](01-prerequisites-process-core-concurrency-vs-parallelism.md)
2. [مدل ذهنی: چرا Thread و حافظهٔ مشترک](02-mental-model-why-threads-and-shared-memory.md)
3. [ساخت Thread: کلاس Thread، Runnable، `start` در برابر `run`](03-creating-threads-thread-runnable-start-vs-run.md)
4. [چرخهٔ حیات، State، Daemon، اولویت و نام](04-lifecycle-states-daemon-priority-naming.md)
5. [دادهٔ مشترک: Race و Visibility مقدماتی](05-shared-state-races-and-visibility-intro.md)
6. [`sleep`، `join`، Interrupt و `yield`](06-sleep-join-interrupt-and-yield.md)

خروجی این سطح: می‌توانید بگویید Thread چیست، چرا `start` با `run` فرق دارد، یک Race ساده را روی کاغذ توضیح دهید، و Interrupt را تعاونی پیاده کنید.

### سطح دوم: Daily Use (ابزار روزمره)

7. [`synchronized`، Monitor و Intrinsic Lock](07-synchronized-monitors-and-intrinsic-locks.md)
8. [`wait`/`notify` و الگوی Producer–Consumer](08-wait-notify-and-producer-consumer.md)
9. [`volatile`، Publication امن و Immutability](09-volatile-publication-and-immutability.md)
10. [Uncaught Exception و ThreadLocal پایه](10-uncaught-exceptions-and-threadlocal-basics.md)
11. [دام‌های روزمره و اولین Deadlockها](11-everyday-pitfalls-and-first-deadlocks.md)

خروجی این سطح: یک بخش بحرانی را با `synchronized` درست می‌بندید، Visibility را با `volatile` یا قفل تضمین می‌کنید، و Deadlock کلاسیک دو قفله را تشخیص می‌دهید.

### سطح سوم: Intermediate (میانی)

12. [Executor، Thread Pool و سیاست رد Task](12-executors-thread-pools-and-rejection-policies.md)
13. [`Callable`، `Future`، Timeout و Cancellation](13-callable-future-timeout-and-cancellation.md)
14. [قفل صریح: ReentrantLock، ReadWriteLock و Condition](14-explicit-locks-reentrantlock-rwlock-condition.md)
15. [Concurrent Collection و BlockingQueue](15-concurrent-collections-and-blocking-queues.md)
16. [Synchronizerها: Latch، Barrier، Semaphore، Phaser](16-synchronizers-latch-barrier-semaphore-phaser.md)
17. [Atomic، CAS و مبانی Lock-Free](17-atomics-cas-and-lock-free-basics.md)
18. [`CompletableFuture` روزمره](18-completablefuture-everyday-async.md)

خروجی این سطح: کار را به Pool می‌سپارید نه به `new Thread`، صف و قفل مناسب انتخاب می‌کنید، Future را با Timeout لغو می‌کنید، و زنجیرهٔ Async ساده می‌نویسید.

### سطح چهارم: Advanced و Expert

19. [Java Memory Model و Happens-Before](19-java-memory-model-and-happens-before.md)
20. [Deadlock، Livelock، Starvation و Thread Dump](20-deadlock-livelock-starvation-and-dumps.md)
21. [ForkJoin، Parallel Stream و Work-Stealing](21-forkjoin-parallel-streams-and-work-stealing.md)
22. [ThreadLocal، MDC و نشت Context](22-threadlocal-mdc-and-context-leaks.md)
23. [Virtual Thread و Structured Concurrency](23-virtual-threads-and-structured-concurrency.md)
24. [داخل قفل‌ها: Monitor، AQS و Synchronization](24-locks-internals-aqs-and-synchronization.md)
25. [Performance: Contention، False Sharing و Tuning](25-performance-contention-false-sharing-and-tuning.md)
26. [الگوهای طراحی Concurrent و معماری](26-concurrent-design-patterns-and-architecture.md)
27. [تست Concurrency و تشخیص در Production](27-testing-jcstress-and-diagnosing-production.md)
28. [آزمایشگاه عملی و پروژه‌های Expert](28-hands-on-labs-and-expert-projects.md)
29. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](29-reference-glossary-and-checklists.md)

خروجی این سطح: یک هنگ Production را با Dump به قفل/I/O/Pool نسبت می‌دهید، Virtual Thread را با دلیل انتخاب می‌کنید، JMM را برای `volatile`/قفل شرح می‌دهید، و یک سرویس Concurrent را با الگوی درست طراحی و تست می‌کنید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر Thread را فقط «اسم» می‌شناسید: از فصل ۱ شروع کنید؛ تا ۶ را جا نیندازید.
2. اگر کد Concurrent می‌نویسید ولی باگ تصادفی دارید: ۷ تا ۱۱، بعد ۱۹.
3. اگر سرویس واقعی نگه می‌دارید: ۱۲، ۱۳، ۱۵، ۲۰، ۲۳.
4. اگر Performance یا طراحی سیستم می‌کنید: ۲۱، ۲۴ تا ۲۷.
5. فصل ۲۹ را کنار دست بگذارید؛ واژه‌نامه و چک‌لیست برای مرور سریع و حادثه است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا بروید |
|--------|-----------|
| Process، حافظهٔ مجازی، مدل OS | [computers-networks](../../network/computers-networks/00-README.md) و [java-internals — فصل ۱](../java-internals/01-prerequisites-process-thread-and-virtual-memory.md) |
| Thread از دید JVM، Dump، Safepoint | [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md) |
| JMM و قفل از داخل HotSpot | [java-internals — فصل ۱۵ و ۱۶](../java-internals/15-java-memory-model-and-happens-before.md) |
| Exception در Thread و `CompletableFuture` | [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md) |
| Lambda به‌عنوان `Runnable`/`Callable` | [java-functional](../java-functional/00-README.md) |
| Reactive Streams، Reactor، WebFlux | [java-reactive](../java-reactive/00-README.md) |

این مجموعه **مسیر برنامه‌نویس** است: API، طراحی، باگ، عملیات. مجموعهٔ java-internals مسیر **Runtime/JVM** است. هم‌پوشانی عمدی است؛ جزئیات JVM آنجا عمیق‌تر، الگوهای روزمره اینجا کامل‌تر است.

## ۶. محیط پیشنهادی برای تمرین

- JDK 21 یا ۲۵ LTS (HotSpot؛ Temurin / Corretto / Oracle)
- IDE یا ترمینال؛ برای Dump: `jcmd`، `jstack`
- اختیاری: JDK Mission Control (JFR)، VisualVM، [jcstress](https://github.com/openjdk/jcstress)
- برای فصل Virtual Thread: حتماً ۲۱+

نسخه را با `java -version` ثبت کنید. Virtual Thread از ۲۱ پایدار است؛ Structured Concurrency و ScopedValue را با JEP نسخهٔ خودتان تطبیق دهید (برخی هنوز Preview بوده‌اند).
