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

# ۲۴. Thread Pool از داخل: صف، Rejection و ForkJoin

**هدف یادگیری:** پنج پارامتر `ThreadPoolExecutor` را طوری تنظیم کنید که سرویس تحت بار بمیرد یا Backpressure بدهد، نه اینکه بی‌صدا OOM شود.

**پیش‌نیاز:** [فصل ۱۳](13-executorservice-submitting-tasks.md)

**خروجی پایان فصل:** رابطهٔ core/max/queue را شرح می‌دهید، سیاست Rejection انتخاب می‌کنید، و `commonPool` را برای I/O Blocking کنار می‌گذارید.

---

## ۱. پنج‌تکهٔ `ThreadPoolExecutor`

1. **corePoolSize** — کارگران هسته که زنده می‌مانند (با `allowCoreThreadTimeOut` استثنا).
2. **maximumPoolSize** — سقف کارگران.
3. **keepAliveTime** — کارگران بالای core بعد از بیکاری می‌میرند.
4. **workQueue** — صف Task.
5. **handler** — وقتی هم صف پر است هم max رسیده.

Factory و `ThreadFactory` نام/Daemon را می‌سازند.

## ۲. قانون پر شدن که همه اشتباه می‌فهمند

شهود غلط: «اول تا max Thread بساز، بعد صف.»

رفتار واقعی `ThreadPoolExecutor`:

1. اگر کارگران < core → Thread جدید.
2. وگرنه Task را **offer به صف**.
3. اگر صف رد کرد و کارگران < max → Thread جدید.
4. وگرنه Rejection.

پس با `LinkedBlockingQueue` نامحدود، **هرگز به max نمی‌رسید**؛ فقط core کارگر و صف بی‌انتها. `newFixedThreadPool(n)` یعنی n کارگر + صف نامحدود.

با `SynchronousQueue` (ظرفیت صفر) هر Task سعی می‌کند دست‌به‌دست شود؛ اگر کارگر آزاد نباشد تا max Thread جدید. این `CachedThreadPool` است.

با `ArrayBlockingQueue(k)`: بعد از core، صف تا k پر می‌شود، *بعد* تا max رشد، بعد رد.

## ۳. سیاست Rejection

| Policy | رفتار |
|--------|--------|
| `AbortPolicy` (پیش‌فرض) | `RejectedExecutionException` |
| `CallerRunsPolicy` | Task روی Thread Submitکننده اجرا می‌شود (ترمز طبیعی) |
| `DiscardPolicy` | سکوت؛ Task گم |
| `DiscardOldestPolicy` | قدیمی‌ترین صف دور، این یکی را دوباره offer |

Discard در سیستم مالی/سفارش خطرناک است. CallerRuns ممکن است Thread HTTP را بگیرد — گاهی مطلوب برای فشار معکوس.

## ۴. اندازه

- **CPU-bound:** حدود `Runtime.availableProcessors()` (و کمی حاشیه).
- **Blocking I/O روی Thread پلتفرم:** بیشتر از Core، با اندازهٔ Latency و محدودیت اتصال پایین‌دست؛ حدس نزنید — متریک صف و زمان انتظار.
- فرمول Little's Law شهود می‌دهد: همزمانی ≈ نرخ × Latency.

کانتینر: `availableProcessors` ممکن است سهمیهٔ CPU را در نسخه‌های جدید JDK ببیند؛ بررسی کنید.

## ۵. ForkJoinPool و Parallel Stream

`ForkJoinPool` برای کار **تقسیم شو و تسخیر کن** با Work-Stealing: کارگر بیکار از صف دیگری Task می‌دزدد.

`ForkJoinPool.commonPool()` را Parallel Stream، بعضی `CompletableFuture`ها، و کتابخانه‌ها شریک‌اند. Blocking داخل `parallelStream` کارگران مشترک را می‌بندد → کل JVM کند می‌شود.

```java
ForkJoinPool custom = new ForkJoinPool(4);
custom.submit(() -> list.parallelStream().forEach(...)).join();
```

حتی با custom، Parallel Stream برای I/O یا کار با قفل سراسری معمولاً اشتباه است.

`ManagedBlocker` به FJP می‌گوید این کار Blocking است تا کارگر جبرانی بسازد؛ تخصصی.

## ۶. Deadlock اشباع — یادآوری طراحی

N کارگر، N تا `get()` منتظر Taskی که در صف است = بن‌بست. راه‌ها: Pool جدا برای مرحلهٔ بعد، CF با Async روی Pool دیگر، اندازهٔ بزرگ‌تر (شکننده)، یا کد همگام روی Virtual Thread.

## ۷. نظارت

متریک: اندازهٔ صف، `activeCount`، `completedTaskCount`، زمان در صف. بدون متریک، max را «۲۰» گذاشتن حدس است.

## ۸. جمع‌بندی

- نوع صف رفتار max را عوض می‌کند.
- صف کران‌دار + سیاست رد آگاهانه = پایداری.
- commonPool را با Blocking آلوده نکنید.

---

**قبلی:** [۲۳. CAS](23-cas-varhandle-aba-and-lock-free.md) · **بعدی:** [۲۵. Virtual Thread](25-virtual-threads-pinning-structured-concurrency.md)
