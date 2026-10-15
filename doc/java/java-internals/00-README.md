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

# راهنمای جامع هسته و زیرساخت جاوا؛ از مبانی Runtime تا سطح Expert

این مجموعه برای برنامه‌نویس جاوایی است که **سینتکس و APIهای روزمره را می‌داند**، اما می‌خواهد بفهمد وقتی `java Main` را می‌زند واقعاً چه اتفاقی می‌افتد: JVM (ماشین مجازی جاوا)، Memory Layout (چیدمان حافظه)، Garbage Collection (جمع‌آوری زباله)، Class Loading (بارگذاری کلاس)، Bytecode (بایت‌کد)، JIT (کامپایل در زمان اجرا)، Java Memory Model (مدل حافظهٔ جاوا)، و ابزارهای Observability (مشاهده‌پذیری) در Production.

> جاوا یک «زبان» نیست که فقط Compile شود و تمام شود. بیشترِ رفتار Runtime (زمان اجرا) را **HotSpot JVM** (یا پیاده‌سازی‌های دیگر) تعیین می‌کند: کجا Object (شیء) می‌نشیند، کی جمع می‌شود، کی متد Inline می‌شود، و چرا یک `synchronized` گاهی کند و گاهی سریع است.

## ۱. موضوع در یک نگاه

در یک جریان معمولی از کد تا اجرا:

1. شما `.java` می‌نویسید؛ `javac` آن را به `.class` (Bytecode) تبدیل می‌کند.
2. Launcher با `java` یک Process (فرایند) OS می‌سازد و JVM را بالا می‌آورد.
3. ClassLoader کلاس‌ها را از Classpath / Module Path پیدا و Verify می‌کند.
4. Interpreter ابتدا Bytecode را اجرا می‌کند؛ متدهای داغ توسط JIT به Native Code تبدیل می‌شوند.
5. Objectها روی Heap می‌نشینند؛ Frameهای متد روی Stack؛ Metadata کلاس در Metaspace.
6. GC حافظهٔ مرده را پس می‌گیرد؛ Safepoint و Threadها با این چرخه هماهنگ می‌شوند.

سه پرسش اصلی قبل از هر تصمیم Runtime:

- **کدام لایه** مشکل دارد: کد شما، Library، GC، JIT، یا محدودیت Container/OS؟
- **کدام حافظه** درگیر است: Heap، Stack، Metaspace، Direct Buffer، یا Native؟
- **چه مدرکی** دارید: Heap Dump، Thread Dump، JFR Recording، یا فقط حدس؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- تفاوت JDK، JRE، JVM، HotSpot و نقش هر کدام؛
- نواحی Runtime: Heap، Stack، Metaspace، Code Cache، Direct Memory؛
- ساختار Object، Header، Reference و Escape Analysis در حد کاربردی؛
- Class File Format و خواندن Bytecode با `javap`؛
- ClassLoader، JPMS (سیستم ماژول) و مشکلات رایج Classpath؛
- الگوریتم‌های GC: Serial، Parallel، G1، ZGC، Shenandoah — مدل ذهنی و Tuning پایه؛
- Thread Dump، Deadlock، و وضعیت Thread از دید JVM؛
- JMM، `volatile`، `synchronized`، AQS و Happens-Before؛
- JIT: Tiered Compilation، Inlining، Deoptimization، Intrinsic؛
- JNI و Foreign Function & Memory API (Panama) در حد زیرساخت؛
- ابزارها: `jcmd`، `jstat`، `jmap`، `jstack`، JFR، async-profiler؛
- رفتار JVM داخل Container، CDS، AOT و اشاره به GraalVM Native Image؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست Production.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش سینتکس جاوا، OOP پایه، Collection API از صفر؛
- Spring، Hibernate، یا Framework خاص به‌عنوان موضوع اصلی؛
- طراحی کامل کامپایلر از صفر یا نوشتن JVM جدید؛
- اسمبلی عمیق CPU فراتر از حد لازم برای فهم JIT؛
- Exploitنویسی، Bypass امنیت، یا دور زدن Sandbox.

پیش‌فرض مخاطب: با کلاس، Interface، Exception، Thread پایه، Maven/Gradle و Debug ساده آشنا هستید.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی زیرساخت)

1. [پیش‌نیازها: Process، Thread و حافظهٔ مجازی از دید OS](01-prerequisites-process-thread-and-virtual-memory.md)
2. [JDK، JRE، JVM و مدل ذهنی HotSpot](02-jdk-jre-jvm-and-hotspot-mental-model.md)
3. [از Source تا اجرا: javac، Class File و Interpreter](03-from-source-to-execution-javac-classfile-interpreter.md)
4. [نواحی حافظهٔ Runtime: Heap، Stack، Metaspace و Code Cache](04-runtime-data-areas-heap-stack-metaspace.md)
5. [چیدمان Object، Reference و هویت شیء](05-object-layout-references-and-identity.md)

خروجی این سطح: می‌توانید مسیر `javac` → `java` را روی کاغذ بکشید، بگویید هر ناحیهٔ حافظه برای چیست، و تفاوت Reference با Address فیزیکی را توضیح دهید.

### سطح دوم: Daily Use (ابزار و رفتار روزمره)

6. [ابزارهای تشخیص روزمره: jcmd، jps، jstat، jmap، jstack](06-everyday-diagnostics-jcmd-jstat-jmap-jstack.md)
7. [یافتن کلاس: Classpath، Module Path و خطاهای رایج بارگذاری](07-finding-classes-classpath-modules-and-load-errors.md)
8. [Stack Trace عمیق و Exception از دید Frame](08-stack-traces-exceptions-and-frames.md)
9. [GC برای برنامه‌نویس روزمره: نسل‌ها، Pause و متریک‌ها](09-gc-for-practitioners-generations-pauses-metrics.md)
10. [Thread از دید JVM: حالت‌ها، Dump و Deadlock](10-threads-from-jvm-view-states-dumps-deadlocks.md)

خروجی این سطح: برای یک سرویس در حال اجرا Thread Dump و آمار GC می‌گیرید، خطای `ClassNotFound` / `NoClassDefFound` را درست تفسیر می‌کنید، و Stack Trace را لایه به لایه می‌خوانید.

### سطح سوم: Intermediate (میانی)

11. [Bytecode و خواندن متد با javap](11-bytecode-and-reading-methods-with-javap.md)
12. [ClassLoader عمیق و JPMS](12-classloaders-deep-dive-and-jpms.md)
13. [نشت حافظه، Heap Dump و الگوهای رایج](13-memory-leaks-heap-dumps-and-common-patterns.md)
14. [الگوریتم‌های GC: از Serial تا G1، ZGC و Shenandoah](14-gc-algorithms-serial-to-g1-zgc-shenandoah.md)
15. [Java Memory Model و Happens-Before](15-java-memory-model-and-happens-before.md)
16. [قفل‌ها از داخل: Monitor، synchronized و AQS](16-locks-internals-monitors-synchronized-aqs.md)

خروجی این سطح: Bytecode یک متد را می‌خوانید، Collector مناسب را با دلیل انتخاب می‌کنید، نشت را با Heap Dump اثبات می‌کنید، و race روی `volatile` / قفل را با JMM توضیح می‌دهید.

### سطح چهارم: Advanced و Expert

17. [JIT Compilation: Tiered، C1/C2، Inlining و Deopt](17-jit-tiered-compilation-inlining-deopt.md)
18. [بهینه‌سازی‌های پنهان: Escape Analysis، Intrinsic و Scalar Replacement](18-hidden-optimizations-escape-analysis-intrinsics.md)
19. [Native مرز: JNI، FFM/Panama و Direct Memory](19-native-boundary-jni-ffm-and-direct-memory.md)
20. [Observability پیشرفته: JFR، async-profiler و Safepoint](20-observability-jfr-async-profiler-safepoints.md)
21. [عملیات Production: Container، CDS، AOT و Native Image](21-production-ops-containers-cds-aot-native-image.md)
22. [آزمایشگاه عملی و پروژه‌های Expert](22-hands-on-labs-and-expert-projects.md)
23. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](23-reference-glossary-and-checklists.md)

خروجی این سطح: می‌توانید یک کندی Production را با JFR/Profiler به لایهٔ درست نسبت دهید، اثر JIT و GC را از هم جدا کنید، و برای Deploy در Container پرچم‌ها و محدودیت‌های حافظه را درست تنظیم کنید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر فقط می‌خواهید «مدل ذهنی» داشته باشید: فصل‌های ۱ تا ۵ را بخوانید.
2. اگر سرویس واقعی نگه می‌دارید: ۶ تا ۱۰ را حتماً تمرین کنید (فرمان‌ها را خودتان بزنید).
3. اگر Tuning، Concurrency یا Debug سخت می‌کنید: ۱۱ تا ۱۶.
4. اگر به Performance Engineering یا Platform نزدیک می‌شوید: ۱۷ تا ۲۲.
5. فصل ۲۳ را کنار دست بگذارید؛ واژه‌نامه و چک‌لیست برای مرور سریع است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱ LTS (HotSpot؛ Temurin یا Oracle یا Corretto)
- یک IDE یا فقط ترمینال + `javap`، `jcmd`
- اختیاری: JDK Mission Control برای JFR، VisualVM، async-profiler
- برای فصل‌های Container: Docker با محدودیت `--memory`

نسخهٔ دقیق JVM را با `java -version` ثبت کنید؛ رفتار GC پیش‌فرض و برخی پرچم‌ها بین نسخه‌ها فرق می‌کند.
