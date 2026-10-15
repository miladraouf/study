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

# ۲۰. Deadlock، Livelock، Starvation و Thread Dump

**هدف یادگیری:** هنگ را با مدرک Dump تشخیص دهید، BLOCKED را از WAITING جدا کنید، و Deadlock / Livelock / Starvation را از هم تفکیک کنید.

**پیش‌نیاز:** [فصل ۱۱](11-everyday-pitfalls-and-first-deadlocks.md)، [فصل ۱۴](14-explicit-locks-reentrantlock-rwlock-condition.md). JVM-view: [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md)

**خروجی پایان فصل:** چند Dump با فاصله می‌گیرید؛ Owner قفل را پیدا می‌کنید؛ و برای یک سیستم زنده می‌گویید مشکل قفل است، I/O است، یا Pool اشباع.

---

## ۲۰.۱ سه بیماری پیشرفت

| پدیده | CPU | پیشرفت منطقی | نشانهٔ Dump |
|--------|-----|----------------|-------------|
| **Deadlock** | معمولاً پایین | صفر برای مجموعهٔ درگیر | چرخهٔ waiting to lock / ownable synchronizer |
| **Livelock** | اغلب بالا | صفر | Threadها RUNNABLE؛ قفل را می‌گیرند و پس می‌دهند |
| **Starvation** | متغیر | بعضی Threadها صفر | یک نام همیشه در انتهای صف؛ یا Fairness خاموش + Burst |

Hang کاربر ممکن است هیچ‌کدام نباشد: همه منتظر DB با Timeout بلند — Dump پر از `socketRead0`.

## ۲۰.۲ گرفتن Dump

```bash
jcmd <pid> Thread.print
jstack <pid>
```

روی Windows هم `jcmd` از JDK. چند نمونه با فاصلهٔ ۵–۱۰ ثانیه: اگر همان Frame تکرار شد، گیر واقعی است نه Snapshot بد.

JFR / `jcmd <pid> JFR.start` برای Contention طولانی بهتر است (فصل ۲۷). اینجا Dump ابزار اول هنگ است.

## ۲۰.۳ روش خواندن (اجباری، به ترتیب)

1. آیا JVM نوشته **Found one Java-level deadlock**؟ اگر بله، همان چرخه را بخوانید — اما نبودنش Deadlock روی `Lock` را رد نمی‌کند.
2. Threadهای اپ را از GC/JIT جدا کنید (نام Pool).
3. اکثریت کجا ایستاده‌اند؟
   - `BLOCKED (on object monitor)` → `synchronized`؛ `waiting to lock <0x…>` و کسی که `locked <0x…>` دارد.
   - `WAITING (parking)` → `ReentrantLock` / Condition / Queue.
   - `TIMED_WAITING (sleeping)` → sleep یا poll.
   - `RUNNABLE` در `socketRead` / `FileDispatcher` → I/O؛ در جاوا خالص داغ → CPU.
4. صف Thread Pool: چند نفر در `execute`/`submit` منتظرند؟
5. آیا `Finalizer` یا Threadهای داخلی غیرعادی‌اند؟ (نادر)

## ۲۰.۴ نمونهٔ ذهنی Deadlock

```text
Thread-A:
  locked <0xAAA> (Account@1)
  waiting to lock <0xBBB> (Account@2)

Thread-B:
  locked <0xBBB>
  waiting to lock <0xAAA>
```

درمان: ترتیب قفل سراسری، یا یک قفل درشت‌تر، یا `tryLock`+Backoff، یا حذف قفل تو در تو با صف پیام.

## ۲۰.۵ Deadlock با Resource خارجی

دو Thread، هر کدام یک اتصال JDBC و قفل جاوا به ترتیب معکوس با قفل ردیف دیتابیس. Dump جاوا فقط نیمه را نشان می‌دهد. باید متریک DB (blocked sessions) را کنار Dump بگذارید.

## ۲۰.۶ Livelock

الگوی Retry بدون jitter: هر دو `tryLock` شکست، رها، بلافاصله تلاش مجدد، همیشه هم‌فاز. درمان: Random Backoff، یک طرف Leader، یا ترتیب قفل قطعی به‌جای رقابت.

Dump: هیچ‌کس طولانی منتظر نیست؛ CPU و لاگ Retry زیاد.

## ۲۰.۷ Starvation و Fairness

`ReentrantLock` غیرمنصفانه Throughput بهتر می‌دهد و ممکن است یک Thread تحت Burst دیگران گرسنه بماند. صف کار بی‌اولویت با Producer سریع: Consumer قدیمی هیچ‌وقت به سر صف نمی‌رسد (`DiscardOldest` این را عمداً بدتر می‌کند).

درمان: جدا کردن Pool/صف اولویت، محدودیت Producer، Fair lock فقط اگر اندازه‌گیری شد.

## ۲۰.۸ Pool Deadlock (مرور با Dump)

همهٔ Workerها در `future.get()`؛ کار مورد انتظار در صف همان Pool. Dump: N Thread در `FutureTask.awaitDone`، هیچ RUNNABLE برای همان کار. درمان: Pool جدا، اندازه، `CompletableFuture` بدون بلوکه، VT.

## ۲۰.۹ چک‌لیست حادثه

- [ ] سه Dump با مهر زمان
- [ ] نام Threadهای غالب
- [ ] قفل / park / I/O / GC safepoint؟
- [ ] اندازهٔ صف Executor (متریک یا debug)
- [ ] آیا بعد از kill یک Request همه آزاد می‌شوند؟ (نشانهٔ قفل در Request path)

## ۲۰.۱۰ جمع‌بندی

Dump روایت است نه حدس. BLOCKED یعنی Monitor؛ parking یعنی AQS؛ socket یعنی I/O؛ Future.get روی همان Pool یعنی طراحی غلط. Deadlock چرخه است؛ Livelock تلاش بیهوده است؛ Starvation بی‌عدالتی پایدار است.

---

**قبلی:** [۱۹. JMM](19-java-memory-model-and-happens-before.md) · **بعدی:** [۲۱. ForkJoin و Parallel Stream](21-forkjoin-parallel-streams-and-work-stealing.md)
