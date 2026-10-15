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

# ۶. `sleep`، `join`، Interrupt و `yield`

**هدف یادگیری:** انتظار، پیوستن به پایان Thread، و لغو تعاونی را درست پیاده کنید — به‌خصوص پرچم Interrupt که بیشترین باگ خاموش این فصل است.

**پیش‌نیاز:** [فصل ۵](05-shared-state-races-and-visibility-intro.md)

**خروجی پایان فصل:** یک Worker می‌نویسید که با `interrupt` حلقه‌اش را تمیز تمام کند و اگر `InterruptedException` گرفت پرچم را ببلعد یا درست Restore کند.

---

## ۶.۱ `sleep`: انتظار زمان‌دار بدون رها کردن قفل Monitor

```java
Thread.sleep(Duration.ofMillis(200)); // JDK 19+؛ یا sleep(200)
```

- Thread جاری به `TIMED_WAITING` می‌رود.
- **Intrinsic Lock را رها نمی‌کند.** اگر داخل `synchronized` بخوابید، بقیه پشت همان قفل می‌مانند — ضدالگو.
- برای «صبر تا شرط برقرار شود» از `sleep` در حلقه استفاده نکنید؛ `wait`/`notify`، `Condition`، یا `CompletableFuture` مناسب‌ترند.
- دقت میلی‌ثانیه تضمین real-time نیست؛ حداقل حدودی است.

`Thread.sleep` اگر Interrupt شود، `InterruptedException` می‌اندازد و پرچم Interrupt را **پاک می‌کند**.

## ۶.۲ `join`: صبر تا دیگری تمام شود

```java
worker.start();
worker.join();           // نامحدود
worker.join(1_000);      // حداکثر یک ثانیه؛ برگشت یعنی یا تمام شده یا timeout
```

`join` روی همان شیء `Thread` منتظر `TERMINATED` می‌ماند. بعد از `join` بدون timeout، می‌دانید `run` برگشته (عادی یا با Exception گرفته‌نشده).

`join` هم Interruptپذیر است.

برای چند کار، `join` دستی به‌سرعت زشت می‌شود → `ExecutorService.invokeAll` / Future (فصل ۱۳).

## ۶.۳ Interrupt یعنی لغو تعاونی، نه Kill

`t.interrupt()` Thread را نمی‌کشد. فقط:

1. پرچم Interrupt آن Thread را true می‌کند؛
2. اگر در `sleep`/`wait`/`join`/`BlockingQueue.take` و مشابه باشد، معمولاً با `InterruptedException` بیدار می‌شود.

Thread باید **همکاری** کند: پرچم را چک کند یا Exception را درست پیش ببرد.

```java
public void run() {
    while (!Thread.currentThread().isInterrupted()) {
        try {
            workOneBatch();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt(); // Restore
            break;
        }
    }
    closeQuietly();
}
```

`Thread.stop()` ممنوع است. لغو یعنی «لطفاً در نقطهٔ امن توقف کن».

## ۶.۴ قانون طلایی `InterruptedException`

وقتی این Exception را می‌گیرید، JVM پرچم Interrupt را پاک کرده است. دو کار درست:

1. **بازپرتاب** به Caller (اگر می‌توانید `throws InterruptedException` نگه دارید) — ترجیحی؛
2. یا **Restore پرچم** با `Thread.currentThread().interrupt()` و خروج از کار.

کار **غلط**:

```java
} catch (InterruptedException e) {
    // خالی، یا فقط log، بدون Restore
}
```

بعد از بلعیدن، حلقهٔ بالاتر `isInterrupted()` را false می‌بیند و لغو گم می‌شود. در Thread Pool این فاجعه است: Worker «دیگر لغو نمی‌شود» یا Pool در Shutdown گیر می‌کند.

اگر نمی‌توانید throws اعلام کنید (مثلاً داخل `Runnable`): Restore کنید و برگردید.

## ۶.۵ `interrupted()` در برابر `isInterrupted()`

| متد | اثر روی پرچم |
|------|----------------|
| `t.isInterrupted()` | فقط می‌خواند |
| `Thread.interrupted()` | پرچم **Thread جاری** را می‌خواند و **پاک می‌کند** |

`Thread.interrupted()` را در شرط حلقه فقط وقتی استفاده کنید که عمداً می‌خواهید پرچم را مصرف کنید. بیشتر اوقات `isInterrupted()` روشن‌تر است.

## ۶.۶ `yield`

`Thread.yield()` به Scheduler می‌گوید «اگر کسی آماده است، نوبت را بده». هیچ تضمینی نیست. برای Synchronization یا جلوگیری از Spin مفید **نیست**. در کد Production تقریباً جایی ندارد؛ حداکثر در آزمایش‌های مصنوعی Timing.

## ۶.۷ مسدود شدن I/O و Interrupt

بعضی I/O قدیمی (`InputStream.read` روی Socket بسته به پیاده‌سازی) با Interrupt به‌خوبی بیدار نمی‌شوند؛ باید Socket را ببندید. `InterruptibleChannel` و بسیاری APIهای `java.util.concurrent` Interrupt را رعایت می‌کنند. وقتی Task را cancel می‌کنید، بدانید نقطهٔ مسدود واقعاً Interruptپذیر است یا باید منبع را Close کنید.

Virtual Thread روی Blocking I/O مدرن معمولاً بهتر Unmount می‌شود (فصل ۲۳)؛ قرارداد Interrupt هنوز تعاونی است.

## ۶.۸ آزمایش فکری

متدی `catch (InterruptedException e) { throw new RuntimeException(e); }` می‌نویسد بدون Restore. آیا پرچم برای Caller Thread درست است؟ Exception می‌رود بالا، اما پرچم پاک مانده. اگر Caller فقط `isInterrupted` را چک کند، لغو را از دست می‌دهد. بهتر: Restore + Wrap، یا از `UncheckedIOException`-مانند الگوی صریح استفاده نکنید مگر Restore کرده باشید. بسیاری کدهای خوب:

```java
} catch (InterruptedException e) {
    Thread.currentThread().interrupt();
    throw new IllegalStateException("interrupted", e);
}
```

## ۶.۹ جمع‌بندی

`sleep` قفل Monitor را نگه می‌دارد. `join` برای همگام‌شدن با پایان است. Interrupt درخواست توقف است نه اعدام. هرگز `InterruptedException` را بدون Re-interrupt یا Re-throw قورت ندهید. `yield` را فراموش کنید.

---

**قبلی:** [۵. دادهٔ مشترک](05-shared-state-races-and-visibility-intro.md) · **بعدی:** [۷. synchronized و Monitor](07-synchronized-monitors-and-intrinsic-locks.md)
