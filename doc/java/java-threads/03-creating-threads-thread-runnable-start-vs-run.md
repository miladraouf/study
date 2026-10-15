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

# ۳. ساخت Thread: کلاس Thread، Runnable، `start` در برابر `run`

**هدف یادگیری:** یک Thread واقعی بسازید، فرق `start` و `run` را در استخوان حس کنید، و `Runnable` را به ارث‌بری از `Thread` ترجیح دهید.

**پیش‌نیاز:** [فصل ۲](02-mental-model-why-threads-and-shared-memory.md)؛ آشنایی با Interface و Lambda.

**خروجی پایان فصل:** یک برنامهٔ دو نخی می‌نویسید که با `start` موازی اجرا شود؛ می‌دانید چرا صدا زدن `run` مستقیم Thread جدید نمی‌سازد.

---

## ۳.۱ دو قطعهٔ جدا: واحد کار و واحد اجرا

- **`Runnable`:** «چه کاری انجام شود» — یک متد `void run()`.
- **`Thread`:** «روی کدام رشتهٔ اجرا این کار برود».

جدا نگه داشتن این دو یعنی بعداً همان کار را به Executor می‌دهید بدون بازنویسی.

```java
Runnable work = () -> System.out.println(
        "running on " + Thread.currentThread().getName());

Thread t = new Thread(work, "worker-1");
t.start();
```

`Thread.currentThread()` همیشه Threadای را برمی‌گرداند که **همین حالا** این خط را اجرا می‌کند.

## ۳.۲ `start` در برابر `run`

| فراخوانی | اتفاق |
|-----------|--------|
| `t.start()` | JVM یک Thread جدید (معمولاً OS Thread) می‌سازد و `run` را **آنجا** صدا می‌زند |
| `t.run()` | `run` روی **همین** Thread فعلی اجرا می‌شود؛ Thread جدید ساخته نمی‌شود |

این دام کلاسیک است: کد «درست به نظر می‌رسد» ولی همه چیز Sequential می‌ماند.

```java
Thread t = new Thread(() -> System.out.println("child"));
t.run();   // هنوز روی main چاپ می‌شود
t.start(); // حالا روی Thread جدید؛ بار دوم IllegalThreadStateException اگر دوباره start شود
```

هر نمونهٔ `Thread` را فقط **یک بار** می‌توان `start` کرد. بعد از پایان، همان شیء قابل Restart نیست؛ Task جدید، Thread جدید (یا بهتر: Executor).

## ۳.۳ سه شکل ساخت

**الف) Lambda / کلاس ناشناس با Runnable (ترجیحی):**

```java
Thread t = new Thread(() -> doWork(), "job-42");
t.start();
```

**ب) کلاس که `Runnable` را پیاده می‌کند:**

```java
public final class ResizeImage implements Runnable {
    private final Path input;

    public ResizeImage(Path input) {
        this.input = input;
    }

    @Override
    public void run() {
        // کار واقعی
    }
}

new Thread(new ResizeImage(path), "resize").start();
```

**ج) ارث‌بری از `Thread` (معمولاً نکنید):**

```java
public final class Worker extends Thread {
    @Override
    public void run() { /* ... */ }
}
```

ارث‌بری از `Thread` واحد کار را به مکانیزم اجرا قفل می‌کند و جا برای Composition نمی‌گذارد. فقط اگر واقعاً رفتار خود `Thread` را عوض می‌کنید (نادر) به ارث‌بری فکر کنید.

## ۳.۴ نام‌گذاری؛ از روز اول

Dump و لاگ بدون نام، دیوار متن است.

```java
new Thread(work, "payments-flush").start();
```

قرارداد خوب: `<pool-or-subsystem>-<role>-<index>` مثلاً `mail-sender-3`. Executor همین کار را با `ThreadFactory` می‌کند (فصل ۱۲).

## ۳.۵ صبر کردن تا پایان: اشاره به `join`

`start` غیرمسدودکننده است: `main` می‌تواند تمام شود و JVM تا وقتی Thread غیر-Daemon زنده است نمی‌میرد (فصل ۴). اگر `main` باید نتیجه را ببیند:

```java
Thread t = new Thread(this::loadCache, "cache-loader");
t.start();
t.join(); // جاری منتظر پایان t می‌ماند؛ جزئیات در فصل ۶
```

بدون `join` یا Future، «بعد از start کار تمام شده» یک دروغ رایج است.

## ۳.۶ `main` خودش یک Thread است

برنامه با Threadای به نام معمولاً `main` شروع می‌شود. Threadهای دیگر خواهر او هستند، فرزند Process — نه فرزند اجباری `main` در مدل OS. از نظر جاوا، همهٔ `Thread`های غیر-Daemon مانع خروج JVM می‌شوند.

## ۳.۷ چیزهایی که دیگر استفاده نکنید

- `Thread.stop()` / `suspend()` / `resume()`: deprecated و خطرناک؛ قفل را در وضعیت خراب رها می‌کنند.
- تکیه به `ThreadGroup` برای مدیریت مدرن: practically منسوخ؛ UncaughtExceptionHandler و Executor جایگزین‌اند.
- `new Thread` داخل حلقهٔ Request بدون سقف: الگوی ضدProduction (فصل ۱۱ و ۱۲).

## ۳.۸ آزمایش عملی

این کد را اجرا کنید؛ دو شکل خروجی را مقایسه کنید:

```java
public class StartVsRun {
    public static void main(String[] args) {
        Runnable r = () -> System.out.println(Thread.currentThread().getName());
        Thread t = new Thread(r, "worker");
        System.out.println("calling run:");
        t.run();
        System.out.println("calling start:");
        t.start();
    }
}
```

انتظار: اول `main`، بعد (پس از `start`) `worker`. ترتیب خط بعد از `start` نسبت به `worker` تضمین قطعی ندارد — همین اولین درس Timing است.

## ۳.۹ جمع‌بندی

`Runnable` کار است؛ `Thread` اجراکننده است. فقط `start` Thread جدید می‌سازد. نام بگذارید، یک‌بار start کنید، و برای Production به فصل Executor فکر کنید نه به `new Thread` در حلقه.

---

**قبلی:** [۲. مدل ذهنی](02-mental-model-why-threads-and-shared-memory.md) · **بعدی:** [۴. چرخهٔ حیات و State](04-lifecycle-states-daemon-priority-naming.md)
