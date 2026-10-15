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

# ۱۱. دام‌های روزمره و اولین Deadlockها

**هدف یادگیری:** باگ‌هایی را که قبل از Executor هنوز همه می‌نویسند، فهرست و درمان کنید؛ Deadlock دو قفله را روی کاغذ و در کد ببینید.

**پیش‌نیاز:** فصل‌های [۷](07-synchronized-monitors-and-intrinsic-locks.md) تا [۱۰](10-uncaught-exceptions-and-threadlocal-basics.md)

**خروجی پایان فصل:** یک چک‌لیست مرور کد Concurrent می‌نویسید و Deadlock کلاسیک `lock A سپس B` / `lock B سپس A` را شرح و با ترتیب قفل رفع می‌کنید.

---

## ۱۱.۱ فهرست دام‌های سطح Daily Use

| دام | نشانه | درمان اولیه |
|------|--------|-------------|
| `run()` به‌جای `start()` | همه چیز Sequential | فقط `start` / Executor |
| `new Thread` در حلقهٔ Request | هزاران OS Thread، OOM | Pool با سقف |
| اشتراک `ArrayList` / HashMap | `ConcurrentModificationException` یا فساد | قفل، کپی، Concurrent Map |
| بلعیدن `InterruptedException` | Shutdown گیر می‌کند | Restore یا Re-throw |
| I/O داخل `synchronized` | Throughput صفر | قفل کوتاه |
| Daemon برای کار مهم | فایل نیمه‌نوشته | User Thread + Shutdown هوک |
| `long`/`double` غیرvolatile و بدون قفل | نوشتن ۶۴بیتی در مشخصات اتمی تضمین نشده | `volatile` یا AtomicLong / قفل |
| تکیه به Timing تست | تست سبز، Production قرمز | فصل ۲۷ |

`long` و `double` غیرvolatile در JMM اتمی بودن نوشتن ۶۴بیتی را تضمین نمی‌کنند (ممکن است در تئوری دو تکه دیده شوند). برای پرچم و عدد مشترک، `volatile` یا Atomic.

## ۱۱.۲ HashMap از چند Thread

`HashMap` برای Concurrent Write طراحی نشده. در JDKهای قدیمی حلقهٔ نامتناهی در Resize مشهور بود؛ امروز هم فساد داده و از دست رفتن Entry کافی است که ممنوع باشد.

گزینه‌ها: `ConcurrentHashMap`؛ یا `Collections.synchronizedMap` (قفل درشت، Iteration دستی synchronized)؛ یا Confinement (هر Thread Map خودش، بعد Merge).

## ۱۱.۳ Deadlock چیست؟

مجموعه‌ای از Threadها منتظر منبعی‌اند که Thread دیگری در همان مجموعه گرفته و رها نمی‌کند. هیچ‌کس پیش نمی‌رود. CPU ممکن است آرام باشد؛ Latency بی‌نهایت.

چهار شرط کلاسیک (Coffman): Mutual Exclusion، Hold and Wait، No Preemption، Circular Wait. در جاوا practically با قفل‌ها: **چند قفل با ترتیب متفاوت**.

## ۱۱.۴ نمونهٔ دو حساب

```java
public void transfer(Account from, Account to, int amount) {
    synchronized (from) {
        synchronized (to) {
            from.withdraw(amount);
            to.deposit(amount);
        }
    }
}
```

Thread-1: `transfer(A, B, 10)` → قفل A، سپس B.  
Thread-2: `transfer(B, A, 5)` → قفل B، سپس A.  
هر کدام یکی را دارند و منتظر دیگری‌اند.

## ۱۱.۵ رفع با ترتیب قفل

همیشه قفل‌ها را با یک ترتیب سراسری بگیرید؛ مثلاً `System.identityHashCode` یا `id` حساب:

```java
public void transfer(Account from, Account to, int amount) {
    Account first = from.id() < to.id() ? from : to;
    Account second = from.id() < to.id() ? to : from;
    synchronized (first) {
        synchronized (second) {
            from.withdraw(amount);
            to.deposit(amount);
        }
    }
}
```

اگر `from == to`، دو بار قفل روی یک شیء به‌خاطر Reentrancy می‌گیرد؛ برای انتقال به خودتان جدا چک کنید.

جایگزین: یک قفل سراسری بانک (ساده‌تر، کمتر موازی)؛ یا `tryLock` با Timeout و Retry (فصل ۱۴) — Retry باید Backoff داشته باشد تا Livelock نشود.

## ۱۱.۶ Deadlock با یک قفل هم؟

بله، اگر Alien Method صدا بزنید:

```java
synchronized (this) {
    listener.changed(this); // listener دوباره همین شیء یا قفل دیگر را می‌گیرد
}
```

یا اگر داخل قفل `join` روی Threadای بزنید که خودش منتظر همین قفل است.

## ۱۱.۷ تشخیص سریع

اگر برنامه «هنگ» کرده و CPU پایین است:

1. چند Thread Dump با فاصله بگیرید (`jcmd <pid> Thread.print`).
2. بخش `Found one Java-level deadlock` را بخوانید.
3. اگر JVM Deadlock Detector فقط Intrinsic Lock را ببیند، Deadlock روی `ReentrantLock` ممکن است دستی در Dump با `waiting on` دیده شود.

جزئیات Dump: [فصل ۲۰](20-deadlock-livelock-starvation-and-dumps.md).

## ۱۱.۸ Livelock و Starvation (نام‌گذاری)

- **Livelock:** Threadها کار می‌کنند (CPU می‌سوزد) ولی پیشرفت منطقی صفر است — مثلاً هر دو قفل را رها می‌کنند و همزمان دوباره می‌گیرند.
- **Starvation:** یک Thread هیچ‌وقت قفل/CPU نمی‌گیرد (Fairness، اولویت، صف نامتناهی از کارهای مهم‌تر).

فعلاً همین تعریف کافی است؛ درمان در فصل ۲۰.

## ۱۱.۹ چک‌لیست مرور کد قبل از Pool

- چه داده‌ای مشترک است؟ کدام قفل Guard می‌کند؟
- آیا `this` از بیرون قفل‌شدنی است؟
- Interrupt رعایت شده؟
- Exception در Worker لاگ/متریک دارد؟
- آیا ترتیب قفل مستند است؟

## ۱۱.۱۰ جمع‌بندی

بیشتر باگ‌های Daily Use از اشتراک ساختار غیرهمگام، Thread بی‌سقف، و Interrupt بلعیده‌شده می‌آید. Deadlock معمولاً ترتیب قفل است. Dump بگیرید؛ حدس نزنید.

---

**قبلی:** [۱۰. Exception و ThreadLocal](10-uncaught-exceptions-and-threadlocal-basics.md) · **بعدی:** [۱۲. Executor و Thread Pool](12-executors-thread-pools-and-rejection-policies.md)
