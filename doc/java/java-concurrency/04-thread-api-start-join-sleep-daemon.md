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

# ۴. APIی Thread: ساخت، start، join، sleep و Daemon

**هدف یادگیری:** چرخهٔ زندگی `java.lang.Thread` را درست به‌کار ببرید و دام‌های `run` در برابر `start` و `stop` را بشناسید.

**پیش‌نیاز:** [فصل ۳](03-shared-mutable-state-races-and-critical-section.md)

**خروجی پایان فصل:** یک Thread می‌سازید، با `join` منتظرش می‌مانید، تفاوت Daemon را می‌گویید، و دیگر `Thread.stop` را پیشنهاد نمی‌کنید.

---

## ۱. ساخت: Runnable بهتر از subclass است

```java
Runnable work = () -> doWork();
Thread t = new Thread(work, "worker-1"); // نام در Dump طلاست
t.start();
```

ارث‌بری از `Thread` را فقط وقتی لازم است که خود Thread را گسترش دهید. کار را در `Runnable` / `Callable` بگذارید تا بعداً به Executor وصل شود — [فصل ۱۳](13-executorservice-submitting-tasks.md).

## ۲. `start` در برابر `run`

- `start()`: Thread جدید می‌سازد، سپس `run` روی **آن** Thread اجرا می‌شود.
- `run()` مستقیم: همان Thread جاری `run` را صدا می‌زند؛ Thread دوم ساخته نمی‌شود.

باگ کلاسیک آموزشی: `t.run()` به‌جای `t.start()`. برنامه «درست» به نظر می‌رسد چون سریال اجرا شده.

دو بار `start` روی همان نمونه: `IllegalThreadStateException`.

## ۳. حالت‌های `Thread.State`

| State | معنی عملی |
|-------|-----------|
| `NEW` | ساخته شده، هنوز `start` نشده |
| `RUNNABLE` | در حال اجرا یا آمادهٔ CPU (ممکن است منتظر OS باشد) |
| `BLOCKED` | منتظر Intrinsic Lock (`synchronized`) |
| `WAITING` | `Object.wait`، `join`، `LockSupport.park` بدون مهلت |
| `TIMED_WAITING` | `sleep`، `wait(timeout)`، `join(timeout)`، park با مهلت |
| `TERMINATED` | `run` برگشته یا از آن خارج شده |

`ReentrantLock` معمولاً `WAITING` روی `park` نشان می‌دهد، نه `BLOCKED`. تفسیر Dump: [فصل ۲۷](27-diagnostics-thread-dump-jfr-hot-locks.md).

## ۴. `join`

```java
t.start();
t.join(); // تا TERMINATED صبر کن
```

`join` یک Happens-Before می‌سازد: نوشته‌های Thread تمام‌شده برای Threadی که `join` موفق کرده قابل مشاهده‌اند — [فصل ۱۴](14-java-memory-model-and-happens-before.md).

`join(ms)` ممکن است Timeout شود؛ Thread هنوز زنده باشد. برگشت از `join` را با `isAlive()` اشتباه نگیرید مگر timeout صفر/بی‌نهایت را فهمیده باشید.

## ۵. `sleep` قفل را رها نمی‌کند

```java
synchronized (lock) {
    Thread.sleep(1000); // قفل هنوز دست شماست — دیگران BLOCKED می‌مانند
}
```

برای «صبر کن تا شرط برقرار شود» از `wait`/`Condition`/`park` استفاده کنید، نه `sleep` داخل قفل. `sleep` فقط زمان می‌خرد و Interruptپذیر است (`InterruptedException`).

## ۶. Daemon

```java
t.setDaemon(true);
t.start();
```

وقتی فقط Daemonها مانده باشند، JVM خارج می‌شود. Thread پس‌زمینهٔ کمکی (مثل Cache پاک‌کن) گاهی Daemon است. Thread کار اصلی، I/O مهم، یا نوشتن فایل را Daemon نکنید — ممکن است وسط نوشتن کشتهٔ منطقی شود.

`setDaemon` فقط قبل از `start` مجاز است.

## ۷. نام، اولویت، و UncaughtExceptionHandler

- **نام:** در Production اجباریِ عملی است (`http-worker-3` نه `Thread-0`).
- **Priority:** روی خیلی از سیستم‌ها اثر ضعیف/غیرقابل‌اتکا دارد؛ منطق برنامه را به آن وابسته نکنید.
- **UncaughtExceptionHandler:** اگر Exception از `run` دربرود، Thread می‌میرد و به‌طور پیش‌فرض روی stderr چاپ می‌شود. در Pool باید Handler و `Future` را ببینید — [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md).

```java
Thread.setDefaultUncaughtExceptionHandler((th, ex) ->
    log.error("uncaught in {}", th.getName(), ex));
```

## ۸. APIهای ممنوع یا منسوخ برای لغو

- `Thread.stop()` / `suspend()` / `resume()`: منسوخ و خطرناک؛ می‌توانند Invariant و قفل را وسط کار رها کنند.
- لغو درست: پرچم `volatile` یا `interrupt` — [فصل ۱۹](19-interruption-cancellation-and-timeouts.md).

## ۹. اولین برنامهٔ دو نخی

```java
public class TwoThreads {
    public static void main(String[] args) throws InterruptedException {
        Thread a = new Thread(() -> System.out.println("A"), "t-a");
        Thread b = new Thread(() -> System.out.println("B"), "t-b");
        a.start();
        b.start();
        a.join();
        b.join();
        System.out.println("done"); // ترتیب A/B تضمین نیست
    }
}
```

ترتیب چاپ A و B تعریف نشده است. اگر برنامه‌تان به ترتیب چاپ وابسته است، هنوز مدل همزمانی را نپذیرفته‌اید.

## ۱۰. جمع‌بندی

- کار را در `Runnable` بگذارید؛ با `start` اجرا کنید.
- `join` برای همگام شدن با پایان است، `sleep` برای تأخیر — و sleep قفل را نگه می‌دارد.
- Thread خام برای یادگیری خوب است؛ برای سرویس واقعی به Executor بروید.

---

**قبلی:** [۳. Shared Mutable State](03-shared-mutable-state-races-and-critical-section.md) · **بعدی:** [۵. Atomicity، Visibility، Ordering](05-atomicity-visibility-and-ordering.md)
