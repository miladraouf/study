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

# ۱۶. Synchronizerها: Latch، Barrier، Semaphore، Phaser

**هدف یادگیری:** هماهنگی «چند Thread به یک نقطه برسند / مجوز محدود / یک‌بار شروع» را با ابزار آماده بنویسید، نه با `wait` دست‌ساز.

**پیش‌نیاز:** [فصل ۱۳](13-callable-future-timeout-and-cancellation.md) و [فصل ۱۵](15-concurrent-collections-and-blocking-queues.md)

**خروجی پایان فصل:** برای هر سناریو (شروع همزمان، پایان کارها، محدودیت اتصال، مرحلهٔ چندفازی) کلاس درست را انتخاب می‌کنید.

---

## ۱۶.۱ نقشهٔ انتخاب

| نیاز | ابزار |
|------|--------|
| یک‌بار صبر تا N اتفاق بیفتد (شروع یا پایان) | `CountDownLatch` |
| N Thread به هم برسند، بارها تکرار | `CyclicBarrier` |
| حداکثر N مجوز هم‌زمان (Bulkhead) | `Semaphore` |
| فازهای پویا، ثبت/لغو Party | `Phaser` |
| تبادل دادهٔ دو Thread | `Exchanger` |

این‌ها قفل داده نیستند؛ **هماهنگی جریان**اند. دادهٔ مشترک هنوز به قفل/Concurrent Structure نیاز دارد.

## ۱۶.۲ `CountDownLatch`

شمارنده یک‌بارمصرف. `countDown()` کم می‌کند؛ `await()` تا صفر بلوکه می‌شود.

```java
int n = jobs.size();
CountDownLatch done = new CountDownLatch(n);
for (Job job : jobs) {
    pool.execute(() -> {
        try {
            job.run();
        } finally {
            done.countDown(); // حتی در شکست
        }
    });
}
if (!done.await(1, TimeUnit.MINUTES)) {
    throw new TimeoutException("jobs incomplete");
}
```

`countDown` در `finally` حیاتی است وگرنه `await` ابدی می‌ماند.

Latch دیگر: «دروازهٔ شروع» با count=1؛ Workerها `await` می‌کنند؛ `main` بعد از آماده‌سازی `countDown` می‌کند تا همه با هم شروع کنند (برای تست Contention).

بعد از صفر، Latch دیگر Reset نمی‌شود → برای تکرار از Barrier/Phaser.

## ۱۶.۳ `CyclicBarrier`

N Party به `await` می‌رسند؛ همه با هم رد می‌شوند؛ می‌توان دوباره استفاده کرد. Constructor اختیاری یک `barrierAction` دارد که توسط آخرین Thread اجرا می‌شود.

اگر یکی Timeout/Interrupt شود، Barrier می‌شکند (`BrokenBarrierException`) و بقیه هم باید Reset یا رها شوند. برای کار شکننده، Latch ساده‌تر است.

مناسب الگوریتم موازی مرحله‌ای ثابت، نه Request وب.

## ۱۶.۴ `Semaphore`

مجوزها. `acquire()` می‌گیرد؛ `release()` پس می‌دهد. برای محدود کردن دسترسی به منبع با ظرفیت معلوم: Connection، فراخوانی API بیرونی، CPU سنگین.

```java
private final Semaphore dbPermits = new Semaphore(20);

public Result query() throws InterruptedException {
    dbPermits.acquire();
    try {
        return db.call();
    } finally {
        dbPermits.release();
    }
}
```

`new Semaphore(n, true)` fair. `tryAcquire(timeout)` برای رد کردن درخواست به‌جای صف بی‌نهایت.

Semaphore با ۱ مجوز ≈ Mutex، اما **مالکیت Thread ندارد**: هر Thread می‌تواند `release` کند — قدرت و خطر. برای Mutex واقعی همان Lock.

## ۱۶.۵ `Phaser`

Barrier قابل‌ثبت: Partyها می‌توانند وسط کار `register` / `arriveAndDeregister` کنند. فاز با شماره جلو می‌رود. مناسب Pipeline چندمرحله‌ای پویا. API سنگین‌تر است؛ اگر N ثابت است CyclicBarrier کافی است.

## ۱۶.۶ `Exchanger<V>`

دو Thread به نقطه می‌رسند و یک شیء رد و بدل می‌کنند (مثلاً بافر پر با بافر خالی). الگوی کلاسیک پر کردن/خالی کردن بافر بدون صف. کمتر در کد تجاری دیده می‌شود؛ BlockingQueue معمولاً خواناتر است.

## ۱۶.۷ دام مشترک: فراموش کردن `release`/`countDown`

هر مسیر Exception باید مجوز/شمارنده را آزاد کند. همان قانون `finally`. تست Timeout روی `await` اجباری است تا در تست واحد آویزان نشوید.

## ۱۶.۸ ترکیب با Executor

Latch برای «همه Taskهای submitشده تمام شدند» وقتی Futureها را نگه نمی‌دارید. اگر Future دارید، `invokeAll` اغلب روشن‌تر است. Semaphore دور `submit` برای کنترل **کار در پرواز** علاوه بر اندازهٔ Pool:

```text
Pool=100 Worker اما فقط 10 Query DB → Semaphore(10) داخل Task
```

اندازهٔ Pool و اندازهٔ منبع پایین‌دستی دو کران جدا هستند.

## ۱۶.۹ جمع‌بندی

Latch یک‌بار؛ Barrier تکرارشوندهٔ ثابت؛ Semaphore سقف منبع؛ Phaser فاز پویا. هماهنگی جریان را با محافظت داده قاطی نکنید. `finally` قانون بقا است.

---

**قبلی:** [۱۵. Concurrent Collection](15-concurrent-collections-and-blocking-queues.md) · **بعدی:** [۱۷. Atomic و CAS](17-atomics-cas-and-lock-free-basics.md)
