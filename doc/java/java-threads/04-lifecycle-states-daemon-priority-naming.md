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

# ۴. چرخهٔ حیات، State، Daemon، اولویت و نام

**هدف یادگیری:** ماشین‌حالت `Thread.State` را بخوانید، اثر Daemon روی خروج JVM را بفهمید، و اولویت را بیش از حد جدی نگیرید.

**پیش‌نیاز:** [فصل ۳](03-creating-threads-thread-runnable-start-vs-run.md)

**خروجی پایان فصل:** برای یک Thread در Dump یا Debugger می‌گویید در کدام State است و چرا JVM با وجود Thread پس‌زمینه خارج شد یا نشد.

---

## ۴.۱ حالت‌های `java.lang.Thread.State`

این enum همان چیزی است که Debugger و گاهی کد با `t.getState()` می‌بینند. با حالت‌های داخلی OS دقیقاً یکی نیست.

| State | معنی عملی |
|--------|-----------|
| `NEW` | ساخته شده؛ `start` نشده |
| `RUNNABLE` | در حال اجرا یا آمادۀ زمان‌بندی (ممکن است منتظر CPU باشد) |
| `BLOCKED` | منتظر گرفتن Intrinsic Lock (`synchronized`) |
| `WAITING` | انتظار بی‌پایان: `Object.wait()`، `join()`، `LockSupport.park` |
| `TIMED_WAITING` | انتظار با مهلت: `sleep`، `wait(timeout)`، `join(timeout)` |
| `TERMINATED` | `run` برگشته یا با Exception تمام شده |

نکتهٔ Dump: Thread روی `ReentrantLock` معمولاً `WAITING` است نه `BLOCKED`. `BLOCKED` مخصوص Monitorهای `synchronized` است. جزئیات عملی در [فصل ۲۰](20-deadlock-livelock-starvation-and-dumps.md) و [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md).

```text
NEW → start() → RUNNABLE ⇄ BLOCKED / WAITING / TIMED_WAITING → TERMINATED
```

بازگشت از `TERMINATED` به `RUNNABLE` ممکن نیست.

## ۴.۲ `isAlive` و شناسه

- `isAlive()`: start شده و هنوز terminate نشده.
- `getId()` در نسخه‌های جدید deprecated است؛ `threadId()` را ترجیح دهید (JDK 19+).
- نام با `getName()` / `setName()`؛ نام را قبل از start یا با سازنده بگذارید تا Dump اول تمیز باشد.

## ۴.۳ User Thread در برابر Daemon Thread

JVM وقتی **هیچ Thread غیر-Daemon زنده نباشد** خارج می‌شود. Daemon یعنی «پس‌زمینه؛ اگر کار اصلی تمام شد، من را با فرایند بکش».

```java
Thread cleaner = new Thread(() -> {
    while (true) {
        purgeExpiredSessions();
        Thread.sleep(60_000);
    }
}, "session-cleaner");
cleaner.setDaemon(true); // باید قبل از start باشد
cleaner.start();
```

قواعد:

- `setDaemon` بعد از `start` → `IllegalThreadStateException`.
- GC، Finalizer، و بعضی Threadهای داخلی JVM Daemonاند.
- کار با **اثر جانبی مهم** (نوشتن فایل، Commit) را Daemon نکنید؛ ممکن است وسط کار کشته شود بدون `finally` قابل‌اتکا در Shutdown سخت.

Thread Pool پیش‌فرض `Executors` معمولاً غیر-Daemon می‌سازد → برنامه «تمام نمی‌شود» اگر Shutdown نکنید (فصل ۱۲).

## ۴.۴ اولویت (`setPriority`)

اعداد `MIN_PRIORITY` (۱) تا `MAX_PRIORITY` (۱۰)، پیش‌فرض ۵. این فقط **راهنمایی** به Scheduler است و بین OSها ضعیف و غیرقابل‌اتکا است.

قانون عملی: برای درستی برنامه روی Priority حساب نکنید. اگر یک کار باید بر دیگری پیشی بگیرد، از صف اولویت‌دار، جدا کردن Pool، یا Semaphore استفاده کنید — نه `setPriority(10)`.

## ۴.۵ پایان عادی و پایان با Exception

وقتی `run` با Exception گرفته‌نشده تمام شود:

1. Thread `TERMINATED` می‌شود.
2. اگر Handler نباشد، JVM معمولاً Trace را روی `System.err` چاپ می‌کند.
3. بقیهٔ Threadها ادامه می‌دهند — **برنامه لزوماً Crash نمی‌کند**.

این همان دلیلی است که Bug در Worker «ساکت» می‌ماند. Handler در [فصل ۱۰](10-uncaught-exceptions-and-threadlocal-basics.md).

## ۴.۶ چند Thread سیستمی که بعداً در Dump می‌بینید

علاوه بر Threadهای شما: Threadهای GC، JIT، `Signal Dispatcher`، `Finalizer`/`Cleaner`. آن‌ها را با Thread اپلیکیشن قاطی نکنید. اگر صدها `http-nio-...` یا `pool-1-thread-...` دیدید، آن‌ها مال Container/Executor شما هستند.

## ۴.۷ آزمایش فکری

`main` یک Daemon برای «Heartbeat هر ثانیه» می‌سازد، `start` می‌کند، و بلافاصله برمی‌گردد. چرا برنامه سریع تمام می‌شود و هیچ Heartbeat نمی‌بینید؟ چون بعد از پایان `main` هیچ User Thread نمانده و JVM Daemon را می‌کشد. راه حل: غیر-Daemon + Shutdown هوک، یا `CountDownLatch`/`join` روی کار اصلی — نه امید به Daemon برای کار دیدنی.

## ۴.۸ جمع‌بندی

State یعنی «الان منتظر چیست». Daemon یعنی «JVM برای من زنده نمی‌ماند». اولویت تزئین است نه قرارداد. نام و دانستن TERMINATED با Exception، نیمی از Debug روزمره است.

---

**قبلی:** [۳. ساخت Thread](03-creating-threads-thread-runnable-start-vs-run.md) · **بعدی:** [۵. دادهٔ مشترک و Race](05-shared-state-races-and-visibility-intro.md)
