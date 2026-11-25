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

**خروجی پایان فصل:** سفارش موجودی را با `start` روی نخ دوم می‌برید و می‌دانید چرا صدای مستقیم `run` هنوز روی `main` است.

---

## ۳.۱ کار و رشتهٔ اجرا دو قطعه‌اند و فقط `start` دومی را می‌سازد

`Runnable` می‌گوید چه کاری انجام شود. یک متد `void run()`. `Thread` می‌گوید این کار روی کدام رشتهٔ اجرا برود. جدا نگه‌داشتن این دو یعنی بعداً همان کار را به Executor می‌دهید بدون بازنویسی. `Thread.currentThread()` همیشه نخی را برمی‌گرداند که همین حالا این خط را اجرا می‌کند.

```java
Runnable work = () -> System.out.println(
        "running on " + Thread.currentThread().getName());

Thread t = new Thread(work, "worker-1");
t.start();
```

`t.start()` از JVM یک نخ جدید می‌سازد، معمولاً نخ سیستم‌عامل، و `run` را آن‌جا صدا می‌زند. `t.run()` همان `run` را روی نخ فعلی اجرا می‌کند و نخ جدید نمی‌سازد. دام کلاسیک همین است. کد درست به نظر می‌رسد و همه‌چیز ترتیبی می‌ماند. `run` هنوز روی `main` چاپ می‌کند. `start` روی نخ جدید چاپ می‌کند. `start` بار دوم روی همان نمونه `IllegalThreadStateException` می‌دهد. هر نمونه را فقط یک بار می‌توان شروع کرد. بعد از پایان، همان شیء قابل راه‌اندازی دوباره نیست. کار تازه یعنی نخ تازه، یا بهتر، Executor.

## ۳.۲ شکل ساخت را از واحد کار جدا کنید و از روز اول نام بگذارید

شکل ترجیحی لامبدا یا کلاس ناشناس با `Runnable` است. `new Thread(() -> doWork(), "job-42")` و بعد `start`. شکل دوم کلاسی است که `Runnable` را پیاده می‌کند، مثلاً کاری که مسیر تصویر را در سازنده می‌گیرد و در `run` انجام می‌دهد، و بعد `new Thread(new ResizeImage(path), "resize").start()`. شکل سوم ارث‌بری از `Thread` و بازنویسی `run` است. معمولاً نکنید. واحد کار را به مکانیزم اجرا قفل می‌کند و جا برای ترکیب نمی‌گذارد. فقط اگر واقعاً رفتار خود `Thread` را عوض می‌کنید، که نادر است، به ارث‌بری فکر کنید.

دامپ و لاگ بدون نام دیوار متن است. `new Thread(work, "payments-flush").start()`. قرارداد خوب `pool-or-subsystem-role-index` است، مثل `mail-sender-3`. Executor همین کار را با `ThreadFactory` در فصل ۱۲ می‌کند. برای فروشگاه نام `stock-decrement-1` در دامپ می‌گوید کدام درخواست پشت موجودی مانده، نه `Thread-7`.

`start` مسدودکننده نیست. `main` می‌تواند برگردد و JVM تا وقتی نخ غیر Daemon زنده است نمی‌میرد. جزئیات در فصل ۴ است. اگر `main` باید نتیجه را ببیند، بعد از `start` باید `join` کند. جزئیات `join` در فصل ۶ است. بدون `join` یا Future، جملهٔ «بعد از start کار تمام شده» دروغ رایج است. بار کردن کش موجودی اگر فقط `start` شود، درخواست بعدی ممکن است کش خالی را بخواند.

## ۳.۳ `main` خواهر نخ‌های دیگر است نه پدر آن‌ها در مدل سیستم‌عامل

برنامه با نخی که معمولاً `main` نام دارد شروع می‌شود. نخ‌های دیگر خواهر او هستند و فرزند فرآیند، نه فرزند اجباری `main` در مدل سیستم‌عامل. از نظر جاوا همهٔ نخ‌های غیر Daemon مانع خروج JVM می‌شوند. `Thread.stop` و `suspend` و `resume` منسوخ و خطرناک‌اند. قفل را در وضعیت خراب رها می‌کنند. تکیه به `ThreadGroup` برای مدیریت مدرن عملاً منسوخ است. جایگزینش `UncaughtExceptionHandler` و Executor است. `new Thread` داخل حلقهٔ درخواست بدون سقف الگوی ضدتولید است. فصل ۱۱ و ۱۲ همان سقف را می‌گذارند.

این برنامه را اجرا کنید و دو شکل خروجی را مقایسه کنید.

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

انتظار این است که اول `main` چاپ شود، چون `run` روی همان نخ است، و بعد از `start` نام `worker` بیاید. ترتیب خط بعد از `start` نسبت به چاپ `worker` تضمین قطعی ندارد. همین اولین درس زمان‌بندی است.

## ۳.۴ جمع‌بندی

`Runnable` کار است و `Thread` اجراکننده است. فقط `start` نخ جدید می‌سازد و هر نمونه یک بار. نام بگذارید. برای تولید به Executor فکر کنید نه به `new Thread` در حلقهٔ سفارش.

فصل بعد می‌گوید این نخ بعد از `start` در کدام حالت است، و چرا یک Daemon ضربان قلب را قبل از اولین تیک می‌کشد.

---

**قبلی:** [۲. مدل ذهنی](02-mental-model-why-threads-and-shared-memory.md) · **بعدی:** [۴. چرخهٔ حیات و State](04-lifecycle-states-daemon-priority-naming.md)
