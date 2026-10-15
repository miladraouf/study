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

# ۱۶. قفل‌ها از داخل: Monitor، synchronized و AQS

**هدف یادگیری:** پیاده‌سازی سطح پایین `synchronized` و اسکلت `AbstractQueuedSynchronizer` را بفهمید تا Dump و Contention را تفسیر کنید.

**پیش‌نیاز:** [فصل ۱۵](15-java-memory-model-and-happens-before.md) و [فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md)

**خروجی پایان فصل:** Mark Word را به Monitor وصل کنید، تفاوت Intrinsic Lock با `ReentrantLock` را بگویید، و نقش صف Park در AQS را شرح دهید.

---

## ۱۶.۱ Intrinsic Lock و Monitor

هر Object جاوا می‌تواند به‌عنوان Monitor عمل کند. `synchronized (obj)` یا متد synchronized از Bytecodeهای `monitorenter` / `monitorexit` استفاده می‌کند.

در HotSpot، وضعیت قفل در **Mark Word** Object Header فشرده می‌شود. مسیر سریع برای قفل بدون Contention بسیار بهینه شده است (تاریخچه: Thin Lock، Biased Locking که در نسخه‌های جدیدتر تغییر/حذف مسیر داشته — Exact را در نسخهٔ JDK خودتان چک کنید).

وقتی Contention واقعی پیش می‌آید، inflating به **ObjectMonitor** سنگین‌تر با صف انتظار رخ می‌دهد → Threadها `BLOCKED` دیده می‌شوند.

## ۱۶.۲ Reentrancy

همان Thread می‌تواند همان Monitor را دوباره بگیرد (شمارنده). فراموش کردن Unlock در مسیر Exception برای `synchronized` روی متد/بلوک توسط bytecode/`finally` مدیریت می‌شود؛ برای `Lock.lock()` دستی باید `unlock` در `finally` باشد.

## ۱۶.۳ `ReentrantLock` و دوستان

در `java.util.concurrent.locks`:

- قابلیت‌هایی مثل `tryLock`، timed lock، Fairness اختیاری، چند `Condition`
- در Dump معمولاً `WAITING` روی `LockSupport.park` نه `BLOCKED`

انتخاب:

- سادگی و کفایت → `synchronized`
- نیاز به API غنی / صف عادلانه / interruptible lock → `Lock`

## ۱۶.۴ AQS (AbstractQueuedSynchronizer)

اسکلت بیشتر قفل‌ها و semaphores:

1. یک State اتمی (مثلاً ۰ آزاد، ۱ گرفته)
2. CAS برای تلاش گرفتن
3. اگر نشد، Thread در صف CLH-like می‌رود و `park` می‌شود
4. هنگام Release، successor `unpark` می‌شود

`CountDownLatch`، `Semaphore`، `ReentrantLock`، `ReentrantReadWriteLock` همگی واریانت‌هایی روی این ایده‌اند.

## ۱۶.۵ Atomices و CAS

`AtomicInteger` و VarHandle از Compare-And-Set سخت‌افزاری استفاده می‌کنند — پایهٔ ساختارهای lock-free. CAS ناموفق در Contention بالا = Retry و مصرف CPU (به همین دلیل گاهی backoff یا قفل بهتر است).

## ۱۶.۶ Contention از دید عملی

علائم:

- CPU متوسط ولی Latency بد (همه منتظر یک قفل)
- در Dump یک Monitor/`ReentrantLock` داغ
- Throughput با افزایش Thread بدتر می‌شود

راه‌حل‌ها در لایهٔ طراحی: خرد کردن قفل، ساختار Concurrent، کاهش بخش Critical Section، نه فقط «عوض کردن نوع قفل».

## ۱۶.۷ Deadlock و Livelock

- Deadlock: چرخهٔ انتظار قفل — در `jstack` قابل‌تشخیص برای Monitorها
- Livelock: پیشرفت ظاهری بدون پیشرفت واقعی (Retry بی‌پایان)
- Starvation: با Fairness مرتبط است

## ۱۶.۸ پل به JIT

قفل و مسیرهای نادر می‌توانند روی بهینه‌سازی JIT اثر بگذارند (Uncommon Trap). فصل بعد Execution Engine را باز می‌کند.

---

**قبلی:** [۱۵. JMM](15-java-memory-model-and-happens-before.md)  
**بعدی:** [۱۷. JIT Compilation](17-jit-tiered-compilation-inlining-deopt.md)
