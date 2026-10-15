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

# ۲۳. Virtual Thread و Structured Concurrency

**هدف یادگیری:** مدل Loom را بفهمید: Virtual Thread برای I/O مقیاس‌پذیر با کد ترتیبی؛ کجا Pin می‌شود؛ و Structured Concurrency یعنی عمر Task فرزند از والد تجاوز نکند.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-process-core-concurrency-vs-parallelism.md)، [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md)، [فصل ۱۸](18-completablefuture-everyday-async.md)

**خروجی پایان فصل:** `Executors.newVirtualThreadPerTaskExecutor` را برای کار I/O به کار می‌برید؛ محدودیت Pinning و Pool شیء پایین‌دستی را می‌گویید؛ و یک Structured Concurrent Scope را در سطح مفهومی (و API نسخهٔ خودتان) شرح می‌دهید.

---

## ۲۳.۱ Platform Thread در برابر Virtual Thread

| | Platform (حامل OS) | Virtual |
|--|---------------------|---------|
| هزینهٔ ساخت | نسبتاً گران | ارزان؛ میلیون‌ها ممکن است |
| Stack | بزرگ، OS | Heap-mounted، رشد انعطاف‌پذیر |
| مسدود شدن روی I/O جاوا | کل OS Thread می‌خوابد | معمولاً Unmount از Carrier؛ Carrier آزاد می‌شود |
| مناسب | CPU کوتاه، کد native قدیمی | شمار زیاد Taskهای I/O-bound |

Virtual Thread یک Thread جاوا است (`Thread.currentThread()`، Interrupt، ThreadLocal). Scheduler آن‌ها را روی تعداد کمی **Carrier** (Platform Thread، معمولاً FJP ویژه) سوار می‌کند.

```java
Thread v = Thread.ofVirtual().name("vt-io").start(() -> callHttp());
v.join();

try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
    exec.submit(() -> callHttp());
}
```

کد شبیه ترتیبی می‌ماند؛ مقیاس شبیه Async. JMM و Race **عوض نمی‌شوند** — دو VT روی یک `ArrayList` همان فساد را می‌سازند.

## ۲۳.۲ Unmount یعنی چه؟

وقتی VT روی Blocking I/O شناخته‌شدهٔ JDK (Socket، File بعضی مسیرها، `Lock` بعد از رفع Pinning در نسخه‌های جدیدتر، `Object.wait`، …) می‌خوابد، JVM می‌تواند VT را از Carrier جدا کند تا Carrier VT دیگری اجرا کند.

اگر کاری Carrier را **Pin** کند، Unmount رخ نمی‌دهد و مقیاس می‌میرد:

- بخش `synchronized` طولانی (در JDK 21 Pin می‌شد؛ در نسخه‌های جدیدتر بهبود/حذف Pin برای Monitor در دستور کار بوده — **نسخهٔ خودتان را چک کنید**).
- Native / JNI طولانی.
- برخی I/O قدیمی.

قانون عملی: داخل VT بخش synchronized را کوتاه نگه دارید؛ برای قفل طولانی `ReentrantLock` و API جدیدتر را ترجیح دهید؛ CPU سنگین را روی VT انبوه نریزید.

## ۲۳.۳ چه وقت VT، چه وقت Pool پلتفرمی؟

- **I/O زیاد، کد ترتیبی:** VT per task. سقف را روی DB Connection Pool / HTTP client / Semaphore بگذارید نه روی تعداد VT.
- **CPU-bound موازی:** همان ForkJoin / Pool اندازهٔ Core. میلیون VT که Hash می‌کنند فقط Context Switch نرم‌افزاری و Cache را خراب می‌کند.
- **کار کوتاه CPU بدون I/O:** Thread خام یا Pool کوچک؛ VT مزیت اصلی ندارد.

ضدالگو: `newVirtualThreadPerTaskExecutor` + دیتابیس بدون سقف = ۱۰ هزار Query هم‌زمان = مرگ DB. VT محدودیت منبع را حذف نمی‌کند؛ محدودیت OS Thread را حذف می‌کند.

## ۲۳.۴ ThreadLocal و VT

هر VT می‌تواند ThreadLocal داشته باشد. چون معمولاً per-task عمر می‌کنند، نشت بین Request کمتر از Tomcat Pool است. هنوز:

- مقدار سنگین × میلیون VT = فشار Heap؛
- Inheritable هنگام ایجاد فرزند.

**ScopedValue** (نهایی یا Preview بسته به JDK؛ در ۲۱ Preview، در ۲۵ به سمت نهایی): مقدار immutable برای یک Scope اجرا؛ فرزندان Structured آن را می‌بینند؛ بدون `remove`. برای Trace Id مناسب‌تر از ThreadLocal در دنیای VT.

## ۲۳.۵ Structured Concurrency

ایده: Taskهای فرزند داخل یک بلوک شروع می‌شوند؛ خروج از بلوک یعنی همه تمام شده یا Cancel شده‌اند. خطای یکی بقیه را لغو می‌کند (سیاست Shutdown). مثل `try-with-resources` برای هم‌روندی.

API دقیق با JEP عوض شده (`StructuredTaskScope` و سیاست‌های `ShutdownOnFailure` / `ShutdownOnSuccess`). الگوی ذهنی:

```text
try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
    Subtask<A> a = scope.fork(() -> fetchA());
    Subtask<B> b = scope.fork(() -> fetchB());
    scope.join().throwIfFailed();
    return combine(a.get(), b.get());
} // اینجا فرزند یتیم نمی‌ماند
```

مزیت نسبت به CF دستی: عمر، Cancel، و خطا یک جا. قبل از استفاده، Javadoc JDK نصب‌شده را بخوانید — ممکن است هنوز `--enable-preview` بخواهد.

در برابر CF: برای «چند خواهر در یک متد» Structured روشن‌تر است. برای Pipeline واکنشی طولانی با backpressure کتابخانه‌ای، Reactor هنوز قلمرو خودش را دارد.

## ۲۳.۶ مشاهده‌پذیری

Dump ممکن است میلیون‌ها VT را خلاصه کند (در نسخه‌های جدید Thread listing هوشمندتر است). JFR رویداد Virtual Thread را بشناسید. نام‌گذاری `Thread.ofVirtual().name("http-req-", 0)` همچنان واجب است.

`Thread.isVirtual()` برای شاخهٔ نادر.

## ۲۳.۷ مهاجرت عملی از سرور همگام

1. اندازه بگیرید: Thread Pool وب در انتظار DB؟
2. VT را روی همان سبک کد blocking روشن کنید (Tomcat/Jetty در نسخه‌های جدید گزینه دارند).
3. Connection Pool را **کوچک‌تر یا ثابت** نگه دارید؛ Timeout بگذارید.
4. نقاط Pin و CPU را با JFR ببینید.
5. `@Async` + Pool پلتفرمی را بی‌دلیل با VT قاطی نکنید مگر مدل را یکی کنید.

## ۲۳.۸ جمع‌بندی

Virtual Thread Thread است، فقط ارزان و برای I/O Unmount می‌شود. Race و قفل سر جایشان‌اند. مقیاس را با سقف منبع پایین‌دستی طراحی کنید. Structured Concurrency عمر فرزند را به والد می‌بندد. Pinning و CPU انبوه دشمن Loom هستند.

---

**قبلی:** [۲۲. ThreadLocal](22-threadlocal-mdc-and-context-leaks.md) · **بعدی:** [۲۴. داخل قفل‌ها: AQS](24-locks-internals-aqs-and-synchronization.md)
