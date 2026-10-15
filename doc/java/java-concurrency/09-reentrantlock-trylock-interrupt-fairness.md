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

# ۹. `ReentrantLock`: tryLock، Interruptible و Fairness

**هدف یادگیری:** وقتی `synchronized` کم می‌آید، `Lock` را درست — با `finally` — به‌کار ببرید.

**پیش‌نیاز:** [فصل ۶](06-synchronized-monitors-and-reentrancy.md)

**خروجی پایان فصل:** الگوی `lock`/`unlock`، `tryLock`، `lockInterruptibly` و قفل Fair را با دلیل انتخاب می‌کنید.

---

## ۱. چرا API جدا از synchronized؟

`java.util.concurrent.locks.Lock` قابلیت‌هایی می‌دهد که Intrinsic Lock ندارد:

- تلاش بدون انتظار ابدی (`tryLock`)؛
- قفل با Timeout؛
- گرفتن قفل Interruptپذیر؛
- Fairness اختیاری؛
- چند `Condition` روی یک قفل — [فصل ۱۰](10-condition-await-signal.md).

پیاده‌سازی رایج: `ReentrantLock` روی AQS — [فصل ۲۲](22-aqs-state-queue-park-unpark.md).

در Dump معمولاً `WAITING` روی `LockSupport.park` می‌بینید نه `BLOCKED`.

## ۲. الگوی اجباری unlock

```java
private final ReentrantLock lock = new ReentrantLock();

void mutate() {
    lock.lock();
    try {
        // Critical Section
    } finally {
        lock.unlock();
    }
}
```

فراموش کردن `unlock` = قفل ابدی برای دیگران. Exception وسط کار هم باید unlock شود؛ `finally` تنها شکل قابل‌اعتماد است.

`lock()` Interrupt را پاسخ نمی‌دهد (مثل ورود به synchronized). اگر لغو مهم است: `lockInterruptibly()`.

## ۳. Reentrancy و `isHeldByCurrentThread`

مثل Monitor: همان Thread می‌تواند دوباره `lock` کند؛ باید به همان تعداد `unlock` کند. `getHoldCount()` برای Debug است نه منطق کسب‌وکار.

Unlock توسط Threadی که مالک نیست: `IllegalMonitorStateException`.

## ۴. `tryLock`

```java
if (lock.tryLock()) {
    try {
        work();
    } finally {
        lock.unlock();
    }
} else {
    // مسیر جایگزین: رد کن، لاگ کن، بعداً Retry
}
```

`tryLock(time, unit)` تا مهلت صبر می‌کند و Interruptپذیر است.

کاربرد: جلوگیری از Deadlock با «اگر قفل دوم نشد، اولی را رها کن و از نو» — مکمل ترتیب قفل در [فصل ۱۸](18-deadlock-livelock-starvation.md).

کاربرد غلط: حلقهٔ شلوغ `while (!tryLock())` بدون Backoff = Spin سوزاندن CPU.

## ۵. `lockInterruptibly`

```java
lock.lockInterruptibly();
try {
    work();
} finally {
    lock.unlock();
}
```

اگر قبل یا حین انتظار Interrupt شوید، قفل را نگرفته `InterruptedException` می‌گیرید. برای سرویس‌هایی که Shutdown باید Thread منتظر قفل را ول کند ضروری است. `synchronized` ورود Interruptپذیر ندارد (فقط `wait` داخلش Interruptپذیر است).

## ۶. Fairness

```java
new ReentrantLock(true);  // fair
new ReentrantLock(false); // غیرعادلانه — پیش‌فرض
```

- **Fair:** تقریباً FIFO؛ Starvation کمتر؛ Throughput معمولاً بدتر (جلوگیری از barge).
- **Nonfair:** Thread تازه‌وارد ممکن است قبل از صف‌ایستاده‌ها قفل را بقاپد؛ در عمل اغلب سریع‌تر.

پیش‌فرض nonfair را عوض نکنید مگر Starvation را اندازه گرفته باشید.

## ۷. کی synchronized، کی ReentrantLock؟

| نیاز | انتخاب |
|-----|--------|
| بخش کوتاه، کد ساده | `synchronized` |
| tryLock / timed / interruptible acquire | `ReentrantLock` |
| چند صف شرط | `ReentrantLock` + `Condition` |
| فقط خواندن زیاد / نوشتن کم | فصل ۱۱ |
| شمارندهٔ تک‌فیلدی | Atomic، نه Lock |

قانون Brian Goetz هنوز مفید است: اگر `synchronized` کافی است، همان را بمانید.

## ۸. دام رایج

- `lock()` در یک متد، `unlock` در متد دیگر بدون ساختار try — مسیر Exception قفل را می‌خورد.
- قفل را به Client برگرداندن (`getLock()`) بدون مستند قرارداد.
- مخلوط کردن synchronized روی `this` و `ReentrantLock` برای همان State — دو قفل جدا، هیچ Mutual Exclusionای نیست.

## ۹. جمع‌بندی

- `ReentrantLock` قدرت بیشتر با مسئولیت `finally`.
- `tryLock` و Interruptible برای سیستم‌های واقعی‌اند، نه زیبایی API.
- Fair بودن پیش‌فرض نیست و رایگان نیست.

---

**قبلی:** [۸. volatile](08-volatile-flags-and-safe-publication.md) · **بعدی:** [۱۰. Condition](10-condition-await-signal.md)
