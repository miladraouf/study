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

# ۲۷. عیب‌یابی: Thread Dump، JFR و قفل داغ

**هدف یادگیری:** هنگام هنگ یا Latency، مدرک بگیرید نه حدس؛ Dump و JFR را برای قفل بخوانید.

**پیش‌نیاز:** [فصل ۴](04-thread-api-start-join-sleep-daemon.md)، [۱۸](18-deadlock-livelock-starvation.md)، [۲۱](21-monitor-internals-mark-word-and-inflation.md)، [۲۲](22-aqs-state-queue-park-unpark.md)

**خروجی پایان فصل:** سه Dump پشت‌سرهم می‌گیرید، Owner قفل را پیدا می‌کنید، و می‌دانید BLOCKED با parking چه فرقی دارد.

> مکمل JVM: [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md).

---

## ۱. اول: چند عکس، نه یکی

مشکل متناوب را یک Dump ثابت نمی‌کند. سه تا با فاصلهٔ ۵–۱۰ ثانیه. Frame تکراری = گیر واقعی؛ Frame عوض‌شونده = شاید فقط شلوغی.

```bash
jcmd <pid> Thread.print
# یا
jstack <pid>
```

در کانتینر، ابزار JDK باید با همان نسخه داخل تصویر باشد. `kill -3` روی بعضی Unixها Dump را روی stdout فرایند می‌فرستد.

## ۲. چک‌لیست خواندن Dump

1. آیا `Found one Java-level deadlock` هست؟ چرخه را روی کاغذ بکشید.
2. Threadهای اپ را از GC/JIT جدا کنید (نام).
3. اکثریت در کدام State و کدام Frameاند؟
4. اگر `BLOCKED (on object monitor)`: `waiting to lock <addr>` را با `locked <addr>` در Thread دیگر match کنید. Owner چه می‌کند؟ اگر I/O داخل synchronized است، همان را بیرون بکشید.
5. اگر `WAITING (parking)`: AQS / `ReentrantLock` / Condition / Pool queue. کلاس قفل را از stack بخوانید (`lock.lock`، `LinkedBlockingQueue.take`).
6. اگر `RUNNABLE` روی `socketRead0` / `epollWait`: منتظر I/O شبکه، نه لزوماً قفل.
7. اگر همه در `get()` روی Future همان Pool: اشباع — فصل ۲۴.

## ۳. نمونهٔ ذهنی Deadlock Monitor

```text
Thread-A:
  waiting to lock <0xAAA>  (Account#2)
  locked <0xBBB>           (Account#1)

Thread-B:
  waiting to lock <0xBBB>
  locked <0xAAA>
```

ترتیب قفل را یکسان کنید — [فصل ۱۸](18-deadlock-livelock-starvation.md).

## ۴. JFR برای Contention

JDK Flight Recorder:

- `jdk.JavaMonitorEnter` — انتظار ورود synchronized (مدت، Monitor Class).
- `jdk.JavaMonitorWait` — `Object.wait`.
- `jdk.ThreadPark` — park (ReentrantLock و دوستان).
- `jdk.VirtualThreadPinned` — روی ۲۱+ برای Loom.

ضبط کوتاه (۱۰–۳۰ ثانیه) زیر بار، بعد در JDK Mission Control یا `jfr print`. دنبال **مدت** و **تعداد** باشید نه یک نمونه.

```bash
jcmd <pid> JFR.start duration=30s filename=/tmp/app.jfr
```

در Production حجم و حساسیت داده را رعایت کنید.

## ۵. async-profiler / CPU vs Wall

اگر CPU پایین و Latency بد است: wall-clock profiling یا Dump. اگر CPU بالا در `Unsafe.park` کم است و در `compareAndSet` زیاد: Contention CAS.

Safepoint طولانی (GC، Deopt) همه را متوقف می‌کند و شبیه «هنگ قفل» است — [java-internals — فصل ۲۰](../java-internals/20-observability-jfr-async-profiler-safepoints.md).

## ۶. لاگ و نام Thread

بدون نام معنادار Dump بی‌ارزش می‌شود. Correlation Id در MDC کمک می‌کند Request را به Thread وصل کنید؛ در VT این مدل عوض می‌شود.

## ۷. بازتولید محلی

تست استرس با `CountDownLatch` برای استارت همزمان، Timeout روی تست، و `--add-opens` لازم نیست برای Dump. برای باگ Visibility، تست ممکن است سبز بماند — به JMM تکیه کنید.

## ۸. جمع‌بندی

- سه Dump + تطبیق آدرس قفل.
- BLOCKED = Monitor؛ parking = j.u.c.
- JFR مدت Contention را عدد می‌کند.

---

**قبلی:** [۲۶. Performance](26-performance-contention-false-sharing.md) · **بعدی:** [۲۸. طراحی](28-design-choosing-tools-and-isolating-state.md)
