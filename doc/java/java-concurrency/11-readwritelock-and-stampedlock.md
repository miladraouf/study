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

# ۱۱. `ReadWriteLock` و `StampedLock`

**هدف یادگیری:** وقتی خواندن غالب است، قفل انحصاری سراسری را با قفل خواندن/نوشتن عوض کنید — و محدودیت‌های StampedLock را جدی بگیرید.

**پیش‌نیاز:** [فصل ۹](09-reentrantlock-trylock-interrupt-fairness.md)

**خروجی پایان فصل:** سناریوی مناسب `ReentrantReadWriteLock` را می‌شناسید، الگوی try/finally هر دو قفل را می‌نویسید، و Optimistic Read در `StampedLock` را با خطر Pin/Reentrancy توضیح می‌دهید.

---

## ۱. ایده

اگر Invariant با **چند خوانندهٔ همزمان** سازگار است و نویسنده‌ها کم‌اند، قفل انحصاری همهٔ خواننده‌ها را پشت سر هم می‌کند. **ReadWriteLock**:

- چند Thread همزمان Read Lock؛
- Write Lock انحصاری (نه خواننده، نه نویسندهٔ دیگر).

اگر تقریباً همیشه می‌نویسید، RWLock فقط هزینهٔ اضافه است — همان `ReentrantLock` یا `synchronized`.

## ۲. `ReentrantReadWriteLock`

```java
private final ReentrantReadWriteLock rw = new ReentrantReadWriteLock();
private final Lock readLock = rw.readLock();
private final Lock writeLock = rw.writeLock();

public V get(K k) {
    readLock.lock();
    try {
        return map.get(k);
    } finally {
        readLock.unlock();
    }
}

public void put(K k, V v) {
    writeLock.lock();
    try {
        map.put(k, v);
    } finally {
        writeLock.unlock();
    }
}
```

Fairness مثل `ReentrantLock` سازنده دارد. Writer ممکن است پشت انبوه Reader گرسنه بماند (Writer starvation) مگر سیاست fair یا طراحی دیگر.

## ۳. ارتقا و کاهش سطح قفل

- گرفتن Read و بعد Write **بدون رها کردن Read** معمولاً Deadlock با خود/دیگران است (همان Thread دو نقش).
- الگوی رایج: Read را unlock، بعد Write را lock، دوباره شرط را چک کنید (ممکن است وسط کار عوض شده باشد).
- `tryConvertToWriteLock` مال StampedLock است نه RWLock کلاسیک.

خواندن ساختار `ConcurrentHashMap` معمولاً بهتر از RWLock دور `HashMap` است — [فصل ۱۷](17-concurrent-collections-and-blocking-queues.md). RWLock برای State سفارشی (مثلاً درخت، کش با Invariant پیچیده) است.

## ۴. `StampedLock` چیست؟

قفل Java 8 با **مهر (stamp)** به‌جای مالکیت Thread-محور:

- `writeLock` / `readLock` مهر برمی‌گردانند؛ همان مهر را به `unlockWrite`/`unlockRead` بدهید.
- **Optimistic Read:** `tryOptimisticRead` قفل نمی‌گیرد؛ بعد از خواندن `validate(stamp)` می‌گوید آیا وسط کار Write آمده یا نه.

```java
private final StampedLock sl = new StampedLock();
private double x, y;

public double length() {
    long stamp = sl.tryOptimisticRead();
    double lx = x, ly = y;
    if (!sl.validate(stamp)) {
        stamp = sl.readLock();
        try {
            lx = x;
            ly = y;
        } finally {
            sl.unlockRead(stamp);
        }
    }
    return Math.hypot(lx, ly);
}
```

اگر validate شکست بخورد، به قفل خواندن واقعی برگردید. فیلدها را در مسیر optimistic **فقط یک‌بار** بخوانید و روی کپی محلی کار کنید.

## ۵. دام‌های StampedLock

- **Reentrant نیست.** همان Thread اگر دوباره قفل بخواهد، ممکن است با خودش Deadlock شود.
- در `synchronized` یا قفل دیگر صدا زدن بدون دقت ترتیب.
- فراخوانی متدهایی که دوباره همین StampedLock را می‌گیرند از داخل بخش قفل‌شده.
- Virtual Thread: قفل‌های طولانی هنوز Pinning/مسدودسازی دارند؛ StampedLock جادوی Loom نیست — [فصل ۲۵](25-virtual-threads-pinning-structured-concurrency.md).
- اگر Invariant چند فیلدی است، optimistic read باید همه را بخواند بعد validate؛ وگرنه ترکیب پاره می‌بینید.

StampedLock برای ساختارهای خواندنیِ خیلی داغ (مثل مختصات، آمار) عالی است؛ برای API عمومی پیچیده معمولاً `ReentrantReadWriteLock` یا Concurrent Collection امن‌تر است.

## ۶. جدول انتخاب

| وضعیت | ابزار |
|--------|--------|
| خواندن ≈ نوشتن، State ساده | `synchronized` / `ReentrantLock` |
| خواندن >> نوشتن، State سفارشی | `ReentrantReadWriteLock` |
| خواندن خیلی داغ، داده کوچک، نویسنده‌ها نادر، کد محتاط | `StampedLock` optimistic |
| Map/Set استاندارد | `ConcurrentHashMap` نه RWLock دور HashMap |

## ۷. جمع‌بندی

- RWLock یعنی موازی‌سازی خواننده‌ها، نه جادوی سرعت رایگان.
- StampedLock قدرت و تیغ تیز: stamp، optimistic، غیر Reentrant.
- همیشه try/finally؛ مهر را گم نکنید.

---

**قبلی:** [۱۰. Condition](10-condition-await-signal.md) · **بعدی:** [۱۲. Atomic](12-atomic-classes-for-counters.md)
