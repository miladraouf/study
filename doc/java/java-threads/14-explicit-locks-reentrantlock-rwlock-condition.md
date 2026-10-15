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

# ۱۴. قفل صریح: ReentrantLock، ReadWriteLock و Condition

**هدف یادگیری:** وقتی `synchronized` کافی نیست (`tryLock`، Timeout، چند Condition، Fairness)، قفل صریح را با `finally` اجباری به کار ببرید.

**پیش‌نیاز:** [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md) و [فصل ۸](08-wait-notify-and-producer-consumer.md)

**خروجی پایان فصل:** یک بخش بحرانی با `lock/unlock` در `finally` می‌نویسید؛ `tryLock` برای جلوگیری از Deadlock نشان می‌دهید؛ و دو `Condition` برای بافر محدود می‌سازید.

---

## ۱۴.۱ چه وقت از `synchronized` فراتر بروید؟

`synchronized` ساده، Reentrant، و Exception-safe است. `Lock` وقتی لازم است که:

- `tryLock` یا Timed Lock بخواهید؛
- Interruptible lock acquisition (`lockInterruptibly`)؛
- چند صف انتظار جدا (`Condition`)؛
- Fairness اختیاری (معمولاً نخواهید — گران است).

پیش‌فرض طراحی: **اول synchronized**؛ قفل صریح با دلیل.

## ۱۴.۲ الگوی اجباری

```java
private final ReentrantLock lock = new ReentrantLock();

public void mutate() {
    lock.lock();
    try {
        // بخش بحرانی
    } finally {
        lock.unlock();
    }
}
```

فراموش کردن `unlock` = Deadlock دائمی برای بقیه. `lock()` Interrupt را گوش نمی‌دهد؛ برای لغوپذیر بودن: `lockInterruptibly()`.

اگر `unlock` بدون داشتن قفل صدا شود → `IllegalMonitorStateException`. هرگز unlock را خارج از مسیری که lock موفق بوده نگذارید.

## ۱۴.۳ `tryLock` و جلوگیری از Deadlock

```java
if (lockA.tryLock(50, TimeUnit.MILLISECONDS)) {
    try {
        if (lockB.tryLock(50, TimeUnit.MILLISECONDS)) {
            try {
                transfer();
            } finally {
                lockB.unlock();
            }
        } else {
            return false; // یا retry با backoff
        }
    } finally {
        lockA.unlock();
    }
}
```

هر دو طرف Timeout دارند؛ Circular Wait ابدی نمی‌ماند. بدون Backoff تصادفی، Livelock ممکن است.

## ۱۴.۴ `ReadWriteLock`

```java
private final ReentrantReadWriteLock rw = new ReentrantReadWriteLock();
private final Lock read = rw.readLock();
private final Lock write = rw.writeLock();
```

چند Reader هم‌زمان؛ Writer انحصاری. وقتی **خواندن زیاد، نوشتن کم، و بخش بحرانی واقعی** است مفید است. اگر بخش بحرانی چند نانوثانیه است، Overhead خود RWLock ممکن است از `synchronized` بدتر باشد.

دام: فراموش کردن اینکه ارتقا Read → Write بدون رها کردن Read معمولاً Deadlock با خودتان است. بعضی پیاده‌سازی‌ها Downgrade Write→Read را با ترتیب مشخص اجازه می‌دهند؛ مستند `ReentrantReadWriteLock` را بخوانید.

`StampedLock` (Optimistic Read) پیشرفته‌تر و پرخطاتر است؛ در فصل ۲۵ اشاره می‌شود — برای Daily Use لازم نیست.

## ۱۴.۵ `Condition` به‌جای `wait`/`notify` روی یک Monitor

هر `Condition` از `lock.newCondition()` به همان Lock وصل است:

```java
private final ReentrantLock lock = new ReentrantLock();
private final Condition notFull = lock.newCondition();
private final Condition notEmpty = lock.newCondition();

public void put(E e) throws InterruptedException {
    lock.lock();
    try {
        while (count == items.length) {
            notFull.await();
        }
        // insert ...
        notEmpty.signal();
    } finally {
        lock.unlock();
    }
}
```

`await` قفل را رها می‌کند (مثل `wait`). `signal` / `signalAll` مثل `notify` / `notifyAll`. باز هم **حلقه روی شرط**. جدا بودن Condition یعنی Producer فقط Consumerها را بیدار می‌کند.

## ۱۴.۶ Fairness

`new ReentrantLock(true)` FIFOتر است؛ Throughput معمولاً بدتر. فقط وقتی Starvation واقعی اندازه‌گیری شده.

## ۱۴.۷ Dump

منتظر `ReentrantLock` معمولاً `WAITING` روی `LockSupport.park` است نه `BLOCKED`. JVM Deadlock Detector قدیمی ممکن است این را به شکل Intrinsic نبیند. JFR و `jcmd Thread.print` با `locked ownable synchronizers` را بخوانید.

## ۱۴.۸ جمع‌بندی

قفل صریح قدرت `tryLock` و چند Condition می‌دهد و مسئولیت `finally` می‌گیرد. پیش‌فرض همان `synchronized` بماند. RWLock را فقط با پروفایل توجیه کنید.

---

**قبلی:** [۱۳. Future](13-callable-future-timeout-and-cancellation.md) · **بعدی:** [۱۵. Concurrent Collection](15-concurrent-collections-and-blocking-queues.md)
