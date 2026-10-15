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

# ۱۵. Concurrent Collection و BlockingQueue

**هدف یادگیری:** ساختار دادهٔ آمادهٔ `java.util.concurrent` را به‌جای `synchronized(list)` انتخاب کنید و محدودیت «عملیات تکی امن است، ترکیب دو عمل نه» را جدی بگیرید.

**پیش‌نیاز:** [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md)؛ Producer–Consumer از [فصل ۸](08-wait-notify-and-producer-consumer.md)

**خروجی پایان فصل:** برای سناریوهای Map، صف کار، و Snapshot خواندنی، کلاس درست را نام می‌برید و یک Pipeline با `BlockingQueue` می‌نویسید.

---

## ۱۵.۱ اصل: Concurrent ≠ ترکیب اتمی

`map.containsKey(k)` سپس `map.put(k, v)` روی `ConcurrentHashMap` هنوز Race دارد. متدهای اتمی مرکب استفاده کنید: `putIfAbsent`، `compute`، `computeIfAbsent`، `merge`.

```java
cache.computeIfAbsent(id, this::loadFromDb);
```

`loadFromDb` ممکن است هم‌زمان برای یک کلید در برخی سناریوها دو بار صدا شود؟ در CHM جاوا، برای یک کلید معمولاً محاسبات هم‌زمان serialize می‌شوند — اما تابع را **گران و با Side Effect قفل‌دار** ننویسید (خطر Deadlock اگر تابع همان Map را قفل کند).

## ۱۵.۲ `ConcurrentHashMap`

- Thread-safe برای عملیات تکی؛ Iteration weakly consistent (ConcurrentModificationException نمی‌دهد؛ ممکن است تغییر حین پیمایش را ببیند یا نبیند).
- `null` کلید/مقدار مجاز نیست.
- جایگزین `Hashtable` و `Collections.synchronizedMap` برای خواندن زیاد.
- `size()` تقریبی/گران‌تر از `HashMap` تک‌نخی است؛ برای منطق کسب‌وکار به `size == 0` حساس نباشید؛ `isEmpty` هم لحظه‌ای است.

برای شمارندهٔ per-key: `merge(k, 1, Integer::sum)` یا `LongAdder` داخل value با دقت.

## ۱۵.۳ CopyOnWrite

`CopyOnWriteArrayList` / `CopyOnWriteArraySet`: هر Write یک کپی از آرایه. Iteration روی Snapshot پایدار، بدون قفل خواننده.

مناسب: Listenerهای کم‌تغییر، لیست کانفیگ نادر. نامناسب: Write زیاد — هزینهٔ O(n) هر add.

## ۱۵.۴ صف‌های Blocking

| کلاس | ویژگی |
|--------|--------|
| `ArrayBlockingQueue` | کران‌دار، آرایه، یک قفل (ساده) |
| `LinkedBlockingQueue` | اختیاری کران‌دار؛ دو قفل put/take |
| `SynchronousQueue` | ظرفیت صفر؛ تحویل دست‌به‌دست |
| `PriorityBlockingQueue` | اولویت؛ **بی‌کران** |
| `DelayQueue` | عنصر فقط بعد از Delay قابل take |
| `LinkedTransferQueue` | Transfer فوری در صورت وجود Consumer |

عملیات:

- `put` / `take`: مسدود تا جا/عنصر.
- `offer` / `poll`: غیرمسدود یا با Timeout.
- `add` روی صف پر → Exception.

Pipeline کلاسیک:

```java
BlockingQueue<Job> q = new ArrayBlockingQueue<>(256);

new Thread(() -> {
    try {
        while (true) q.put(nextJob());
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
    }
}, "producer").start();

new Thread(() -> {
    try {
        while (!Thread.currentThread().isInterrupted()) {
            process(q.take());
        }
    } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
    }
}, "consumer").start();
```

کران صف = Backpressure. صف بی‌کران یعنی Producer می‌تواند حافظه را پر کند.

## ۱۵.۵ `ConcurrentLinkedQueue`

Non-blocking، unbounded، `offer`/`poll` بدون park. برای وقتی مسدود شدن نمی‌خواهید و خودتان اندازه را کنترل می‌کنید. `size()` پیمایش است — O(n).

## ۱۵.۶ `Collections.synchronizedX` هنوز کجاست؟

پوشش قفل درشت روی Collection معمولی. Iteration باید `synchronized (wrapper)` باشد. برای کد جدید معمولاً CHM یا CopyOnWrite یا Confinement بهتر است.

`Vector` و `Hashtable` میراث‌اند؛ API قدیمی، قفل درشت.

## ۱۵.۷ Weakly Consistent Iterator

در Dump و باگ‌های «گاهی عنصر نیست»: Iterator Concurrent ممکن است عنصری را که بعد از ساخت Iterator اضافه شده نبیند. اگر Snapshot دقیق لازم است: کپی زیر قفل، یا ساختار Immutable منتشرشده.

## ۱۵.۸ انتخاب سریع

```text
Map پرخواندن/پرنوشتن هم‌زمان     → ConcurrentHashMap
لیست Listener نادر-تغییر         → CopyOnWriteArrayList
کار بین Threadها با سقف          → ArrayBlockingQueue
تحویل بدون بافر                  → SynchronousQueue
اولویت                          → PriorityBlockingQueue (+ سقف بیرونی)
```

## ۱۵.۹ جمع‌بندی

Concurrent Collection عملیات تکی را امن می‌کند نه منطق کسب‌وکار چندگامه را. صف کران‌دار Backpressure است. `compute*` را به contains+put ترجیح دهید.

---

**قبلی:** [۱۴. قفل صریح](14-explicit-locks-reentrantlock-rwlock-condition.md) · **بعدی:** [۱۶. Synchronizerها](16-synchronizers-latch-barrier-semaphore-phaser.md)
