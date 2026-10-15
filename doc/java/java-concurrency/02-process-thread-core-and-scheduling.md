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

# ۲. Process، Thread، Core و زمان‌بندی از دید OS

**هدف یادگیری:** لایهٔ زیرین Thread جاوا را بشناسید تا بعداً Dump، Blocking و Virtual Thread برایتان مبهم نماند.

**پیش‌نیاز:** [فصل ۱](01-concurrency-mental-model.md)

**خروجی پایان فصل:** تفاوت Process با Thread، نقش Core و Context Switch را توضیح می‌دهید، و می‌دانید Thread جاوا (تا قبل از Loom) تقریباً چیست.

---

## ۱. Process

**Process (فرایند)** واحد ایزوله‌سازی OS است: فضای آدرس مجازی خودش، فایل‌های باز، و حداقل یک Thread. دو Process به‌طور پیش‌فرض حافظهٔ هم را نمی‌بینند. برنامهٔ جاوا معمولاً یک Process است (`java ...`) که داخلش JVM و چند Thread زندگی می‌کنند.

جزئیات حافظهٔ مجازی: [java-internals — فصل ۱](../java-internals/01-prerequisites-process-thread-and-virtual-memory.md).

## ۲. Thread از دید OS

**Thread (رشته)** واحد زمان‌بندی داخل Process است. Threadهای یک Process:

- Heap و فایل‌های باز را **اشتراک** می‌گذارند؛
- هر کدام Stack (پشته) خودشان را دارند؛
- Scheduler (زمان‌بند) CPU را بین آن‌ها و Threadهای دیگر سیستم تقسیم می‌کند.

همین اشتراک Heap است که Race را ممکن می‌کند: دو Thread می‌توانند به یک Object برسند.

## ۳. Thread جاوا تا قبل از Virtual Thread

در HotSpot کلاسیک، `java.lang.Thread` تقریباً یک‌به‌یک روی **Native Thread** OS می‌نشیند (مدل 1:1). هزینه:

- حدود یک مگابایت مرتبه برای Stack (قابل تنظیم، ولی رایگان نیست)
- هزینهٔ ساخت و Context Switch در OS
- محدودیت عملی تعداد Thread (هزاران ممکن است؛ صدها هزار معمولاً نه)

به همین دلیل Thread Pool ساخته شد: تعداد کارگران محدود، صف Task نامحدود یا محدود.

## ۴. Core، Hardware Thread و زمان‌بندی

- **Core:** واحد اجرای واقعی CPU.
- **SMT / Hyper-Threading:** گاهی هر Core دو Hardware Thread دارد؛ موازی کامل نیست.
- **Time Slice:** اگر Thread آماده بیشتر از Core باشد، OS آن‌ها را نوبتی اجرا می‌کند.

`Thread.sleep` و I/O Blocking Thread را از حالت Running خارج می‌کنند تا دیگری اجرا شود. `while (true) {}` بدون I/O یک Core را می‌خورد.

## ۵. Context Switch

وقتی OS از Thread A به B می‌رود، Registerها و وضعیت اجرا ذخیره/بازیابی می‌شود. Switch زیاد:

- Cache را سرد می‌کند؛
- Latency را بد می‌کند؛
- نشانهٔ تعداد Thread نامتناسب با کار است.

قفل هم می‌تواند Switch ایجاد کند: Thread منتظر قفل park می‌شود، بعد unpark. جزئیات park در [فصل ۲۲](22-aqs-state-queue-park-unpark.md).

## ۶. Blocking در برابر Spinning

دو سبک انتظار:

| سبک | رفتار | مناسب وقتی |
|-----|--------|------------|
| Blocking (`wait`، `park`، I/O) | Thread CPU را رها می‌کند | انتظار طولانی / I/O |
| Spinning (حلقهٔ CAS) | CPU را می‌سوزاند تا شرط برقرار شود | انتظار خیلی کوتاه، قفل کوتاه |

`synchronized` و `ReentrantLock` در Contention معمولاً ترکیبی‌اند: کمی اسپین، بعد park. شما در کد روزمره نباید حلقهٔ خالی Busy-Wait بنویسید مگر اندازه‌گیری نشان بدهد لازم است.

## ۷. Threadهای JVM که شما نساخته‌اید

علاوه بر Threadهای اپلیکیشن: GC، JIT، Finalizer/Cleaner، Threadهای Signal. وقتی سیستم «هنگ» کرده، Dump را فقط به Threadهای `http-nio-...` محدود نکنید؛ گاهی Safepoint یا GC مقصر است. مسیر Dump: [فصل ۲۷](27-diagnostics-thread-dump-jfr-hot-locks.md) و [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md).

## ۸. جمع‌بندی

- Process ایزوله است؛ Threadهای یک JVM حافظه را شریک‌اند.
- Thread کلاسیک جاوا ≈ Native Thread؛ گران است.
- Core محدود است؛ Thread اضافه بدون کار مفید فقط Switch است.

---

**قبلی:** [۱. مدل ذهنی](01-concurrency-mental-model.md) · **بعدی:** [۳. Shared Mutable State](03-shared-mutable-state-races-and-critical-section.md)
