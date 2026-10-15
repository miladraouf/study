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

# ۱۹. Interrupt، Cancellation و Timeout

**هدف یادگیری:** لغو کار را با قرارداد Interrupt جاوا پیاده کنید، نه با `Thread.stop`.

**پیش‌نیاز:** [فصل ۴](04-thread-api-start-join-sleep-daemon.md) و [۱۳](13-executorservice-submitting-tasks.md)

**خروجی پایان فصل:** حلقهٔ پاسخ‌گو به Interrupt می‌نویسید، وضعیت Interrupt را قورت نمی‌دهید، و `Future.cancel` را به Task وصل می‌کنید.

---

## ۱. Interrupt یک پرچم است، نه کشتار

`t.interrupt()` فقط **درخواست** است: پرچم Interrupt آن Thread ست می‌شود. اگر Thread در `sleep` / `wait` / `join` / `lockInterruptibly` / `take` مسدود باشد، معمولاً `InterruptedException` می‌گیرد و پرچم پاک می‌شود.

اگر در حلقهٔ CPU خالص باشد، باید خودش `Thread.currentThread().isInterrupted()` را چک کند.

## ۲. سیاست درست داخل کتابخانهٔ شما

وقتی `InterruptedException` گرفتید یکی از این‌ها:

1. **اعلام به بالا:** متد `throws InterruptedException` — بهترین برای Task لغوپذیر.
2. **بازیابی پرچم و خروج:** اگر نمی‌توانید throws کنید:

```java
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();
    return;
}
```

**غلط:** `catch (InterruptedException e) {}` خالی — پرچم از بین می‌رود و لایهٔ بالا هرگز لغو را نمی‌فهمد.

## ۳. حلقهٔ کار

```java
void processQueue(BlockingQueue<Job> q) {
    try {
        while (!Thread.currentThread().isInterrupted()) {
            Job j = q.take();
            j.run();
        }
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
    }
}
```

کار طولانی CPU داخل `j.run()` هم باید نقطه‌های چک Interrupt داشته باشد وگرنه لغو دیر می‌شود.

## ۴. `Future.cancel`

```java
Future<?> f = pool.submit(task);
f.cancel(true); // اگر true باشد interrupt روی کارگر
```

`cancel(false)` فقط اگر هنوز شروع نشده از صف بردارد (بسته به Executor). `cancel(true)` تضمین نمی‌کند کار **فوراً** بمیرد — Task باید همکاری کند.

`shutdownNow` روی Pool همان interrupt به کارگران است.

## ۵. Timeout

```java
future.get(2, TimeUnit.SECONDS);
```

با `TimeoutException` معمولاً `cancel(true)` کنید وگرنه کار در پس‌زمینه CPU/اتصال می‌خورد.

برای قفل: `tryLock(2, SECONDS)`. برای Latch/Queue: `await`/`poll` با مهلت.

Timeout بدون لغو = فقط Caller خسته شد؛ کارگر ادامه می‌دهد.

## ۶. پرچم `volatile` در برابر Interrupt

هر دو مکمل‌اند:

- Interrupt: قرارداد استاندارد JDK، بیدار کردن Blocking API.
- `volatile boolean shutdown`: واضح برای حلقه‌های خودتان؛ Blocking `take` را به‌تنهایی بیدار نمی‌کند مگر poison pill در صف بگذارید.

Poison pill: شیء ویژه در صف که Worker را با اختیار خودش تمام می‌کند. برای چند Worker به تعداد آن‌ها pill بفرستید یا Interrupt جمعی.

## ۷. Blocking غیر Interruptپذیر

بعضی I/O قدیمی (`socket.read` بدون کانال Interruptپذیر، قفل `synchronized` در ورود) به interrupt فوری جواب نمی‌دهند. راه‌ها: بستن Socket از Thread دیگر، NIO، `lockInterruptibly` به‌جای synchronized برای انتظار قفل.

Virtual Thread هم معجزهٔ لغو برای کد native مسدود غیرهمکار نیست.

## ۸. دام

- بلعیدن InterruptedException در لامبدای `Runnable` (نمی‌تواند throws کند) بدون restore.
- فرض اینکه بعد از cancel، `isDone` یعنی اثر جانبی rollback شده.
- Interrupt را «خطای کسب‌وکار» لاگ کردن در سطح ERROR برای هر Shutdown عادی.

## ۹. جمع‌بندی

- لغو = همکاری + پرچم + بیدار کردن Blocking.
- پرچم را Restore کنید اگر خودتان handle می‌کنید.
- Timeout بدون cancel کارگر را ول نکنید.

---

**قبلی:** [۱۸. Deadlock](18-deadlock-livelock-starvation.md) · **بعدی:** [۲۰. CompletableFuture](20-completablefuture-for-coordination.md)
