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

# ۲۵. Virtual Thread، Pinning و Structured Concurrency

**هدف یادگیری:** مدل Loom را برای I/O مقیاس‌پذیر به‌کار ببرید و محدودیت قفل/JNI را بشناسید.

**پیش‌نیاز:** [فصل ۲](02-process-thread-core-and-scheduling.md) و [۱۳](13-executorservice-submitting-tasks.md). JDK ۲۱.

**خروجی پایان فصل:** می‌گویید Virtual Thread چیست، Pinning چه زمانی رخ می‌دهد، و Structured Concurrency چه مشکلی از CF را حل می‌کند.

---

## ۱. مشکل Thread پلتفرم

هر `java.lang.Thread` کلاسیک ≈ یک Native Thread: Stack مگابایتی، سقف تعداد. برای ۱۰هزار اتصال همزمان یا Pool بزرگ می‌ساختید یا Non-blocking/Reactive.

**Virtual Thread (JEP 444):** Thread جاوا که توسط JVM روی تعداد کمی **Carrier** (پلتفرم) زمان‌بندی می‌شود. ساختن میلیون‌ها VT برای Taskهای I/O-bound ممکن و ارزان است.

کد همچنان همگام به نظر می‌رسد: `socket.read()` مسدود می‌شود، ولی Carrier آزاد می‌شود تا VT دیگری را اجرا کند — اگر Blocking از نوع شناخته‌شدهٔ JVM باشد.

## ۲. ساخت

```java
try (var exec = Executors.newVirtualThreadPerTaskExecutor()) {
    exec.submit(() -> handle(request));
}

Thread.startVirtualThread(() -> work());
```

نام‌گذاری با `Thread.ofVirtual().name("http-", 0).factory()`.

VTها Daemonگونه به پایان JVM وابسته‌اند؛ Shutdown را در Executor ببندید.

## ۳. کی VT، کی خیر؟

| کار | VT |
|----|----|
| I/O زیاد، تعداد Task زیاد | بله |
| CPU-bound سنگین | خیر؛ به تعداد Core محدود شوید |
| Pool کوچک CPU با صف | Thread پلتفرم یا FJP |

گذاشتن VT روی کار CPU فقط میلیون‌ها صف زمان‌بند می‌سازد بدون Throughput بیشتر.

## ۴. Pinning چیست؟

وقتی VT نتواند از Carrier جدا شود، **Pin** می‌شود: آن Carrier برای VTهای دیگر از دست می‌رود.

موارد کلاسیک (رفتار دقیق به نسخهٔ JDK وابسته است — یادداشت نسخه):

- بودن داخل بلوک/متد `synchronized` در حالی که Blocking رخ می‌دهد (در JDK 21 مسئلهٔ شناخته‌شده؛ کار روی بهبود در نسخه‌های بعد ادامه داشته — با JFR `VirtualThreadPinned` روی نسخهٔ خودتان اندازه بگیرید)؛
- متد Native / JNI که مسدود می‌کند؛
- بعضی عملیات OS که JVM هنوز unmount نمی‌کند.

**عملی:** قفل طولانی + I/O داخل `synchronized` روی VT بد است. `ReentrantLock` معمولاً Pin نمی‌کند چون park جاوایی است. Critical Section را کوتاه کنید؛ I/O را بیرون قفل Intrinsic ببرید.

## ۵. ThreadLocal و Pool

VT زیاد + `ThreadLocal` سنگین = حافظه. برای داده‌های درخواست، بهتر است پارامتر صریح یا Scope Value (Java 21+ preview / نسخه‌های بعد: `ScopedValue`) باشد.

`ThreadLocal` در Pool پلتفرم هم نشت می‌کند اگر `remove` نشود؛ در VT عمر کوتاه‌تر است ولی تخصیص هنوز هزینه دارد.

## ۶. Structured Concurrency (JEP 428 و بعد)

ایده: عمر Taskهای فرزند از عمر بلوک والد تجاوز نکند. شکست یکی، لغو بقیه.

```java
try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
    Subtask<User> u = scope.fork(() -> loadUser(id));
    Subtask<List<Order>> o = scope.fork(() -> loadOrders(id));
    scope.join();
    scope.throwIfFailed();
    return new View(u.get(), o.get());
}
```

API در ۲۱ به‌صورت Preview بوده و در نسخه‌های بعد تثبیت/تغییر نام داشته. قبل از Production، Javadoc همان JDK را بخوانید. مفهوم پایدار است: **درخت کار، لغو گروهی، استثنای واحد**.

در برابر CF: کنترل جریان خواناتر، لغو طبیعی‌تر، نیاز کمتر به `allOf`.

## ۷. دام

- محدود کردن عمدی تعداد VT مثل Pool ۲۰تایی برای I/O — معمولاً ضد الگو مگر محدودیت منبع پایین‌دست (آن را با Semaphore بگذارید نه با کم کردن VT).
- فراخوانی کتابخانهٔ synchronized+blocking قدیمی بدون اندازه‌گیری Pin.
- فرض اینکه Deadlock قفل دیگر رخ نمی‌دهد.

## ۸. جمع‌بندی

- VT = Thread ارزان برای I/O همگام.
- Pinning را با JFR ببینید؛ I/O را از synchronized بلند جدا کنید.
- Structured Concurrency مدل ذهنی والد/فرزند است نه جادوی سرعت.

---

**قبلی:** [۲۴. Thread Pool](24-thread-pool-internals-rejection-and-forkjoin.md) · **بعدی:** [۲۶. Performance](26-performance-contention-false-sharing.md)
