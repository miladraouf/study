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

# ۱۰. `Condition`: چند صف انتظار روی یک قفل

**هدف یادگیری:** به‌جای یک Monitor با `notifyAll` شلوغ، برای هر شرط یک صف جدا بسازید.

**پیش‌نیاز:** [فصل ۷](07-wait-notify-and-monitor-coordination.md) و [۹](09-reentrantlock-trylock-interrupt-fairness.md)

**خروجی پایان فصل:** بافر کران‌دار را با دو `Condition` (`notFull` / `notEmpty`) می‌نویسید و `await`/`signal` را با `wait`/`notify` نقشه می‌کنید.

---

## ۱. محدودیت Monitor واحد

روی Intrinsic Lock فقط **یک** صف wait دارید. اگر هم Producer منتظر «جا» باشد هم Consumer منتظر «داده»، `notify` ممکن است هم‌نوع را بیدار کند. راه ایمن `notifyAll` است — همه بیدار می‌شوند، اکثرشان دوباره می‌خوابند.

`Condition` همان ایدهٔ wait/notify است اما **چند صف** روی یک `Lock`.

## ۲. ساخت

```java
private final ReentrantLock lock = new ReentrantLock();
private final Condition notEmpty = lock.newCondition();
private final Condition notFull = lock.newCondition();
```

هر `Condition` به همان قفل وابسته است. `await` بدون در اختیار داشتن قفل: رفتار تعریف‌نشده / Exception.

## ۳. نقشهٔ API

| Monitor | Condition |
|---------|-----------|
| `obj.wait()` | `condition.await()` |
| `obj.wait(ms)` | `await(time, unit)` / `awaitNanos` |
| `obj.notify()` | `condition.signal()` |
| `obj.notifyAll()` | `condition.signalAll()` |
| باید synchronized(obj) | باید `lock.lock()` |

`await` قفل را رها می‌کند، منتظر می‌ماند، دوباره قفل را می‌گیرد، بعد برمی‌گردد. باز هم **حلقهٔ while** روی شرط.

## ۴. بافر با دو شرط

```java
public void put(T x) throws InterruptedException {
    lock.lock();
    try {
        while (count == items.length) {
            notFull.await();
        }
        // درج...
        count++;
        notEmpty.signal(); // فقط مصرف‌کننده‌ها
    } finally {
        lock.unlock();
    }
}

public T take() throws InterruptedException {
    lock.lock();
    try {
        while (count == 0) {
            notEmpty.await();
        }
        // برداشتن...
        count--;
        notFull.signal();
        return x;
    } finally {
        lock.unlock();
    }
}
```

اینجا `signal` به‌جای `signalAll` منطقی است: یک جا آزاد شد → یک Producer؛ یک عنصر آمد → یک Consumer. اگر منطق پیچیده‌تر شد و شک داشتید، `signalAll`.

## ۵. `awaitUninterruptibly` و مهلت

- `await()` Interrupt را با Exception اعلام می‌کند و معمولاً باید قفل را در finally رها کنید (الگوی استاندارد).
- `awaitUninterruptibly()` تا signal صبر می‌کند؛ وضعیت Interrupt حفظ/بازمی‌گردد — فقط وقتی سیاست لغو را خوب فهمیده‌اید.
- نسخهٔ timed `false` برمی‌گرداند اگر مهلت تمام شود؛ باز هم شرط را در while چک کنید.

## ۶. دام‌ها

- `signal` روی Condition غلط؛
- فراموش کردن signal بعد از تغییر — همان خواب ابدی wait/notify؛
- `await` و بعد کار بدون اینکه قفل هنوز مال شما باشد (نباید unlock زودهنگام).
- مخلوط کردن `lock.wait()` (Object.wait روی خود Lock) با Condition — دو دنیای جدا.

## ۷. کی Condition، کی BlockingQueue؟

اگر فقط صف داده می‌خواهید، `ArrayBlockingQueue` / `LinkedBlockingQueue` را خودتان دوباره ننویسید. Condition وقتی State شما صف ساده نیست: مثلاً «صبر کن تا موجودی ≥ X و پرچم باز باشد».

## ۸. جمع‌بندی

- هر شرط معنادار → یک `Condition`.
- `await` داخل while؛ signal بعد از تغییر State.
- قدرت بیشتر از Monitor واحد، با همان مسئولیت Unlock.

---

**قبلی:** [۹. ReentrantLock](09-reentrantlock-trylock-interrupt-fairness.md) · **بعدی:** [۱۱. ReadWriteLock و StampedLock](11-readwritelock-and-stampedlock.md)
