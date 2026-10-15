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

# ۷. `wait`، `notify` و `notifyAll`: هماهنگی روی Monitor

**هدف یادگیری:** تفاوت قفل‌کردن (Exclusion) با منتظر شرط ماندن (Coordination) را بفهمید و الگوی صحیح wait در حلقه را حفظ نکنید — درونی کنید.

**پیش‌نیاز:** [فصل ۶](06-synchronized-monitors-and-reentrancy.md)

**خروجی پایان فصل:** یک بافر کران‌دار با `wait`/`notifyAll` می‌نویسید و می‌دانید چرا `if` به‌جای `while` باگ است.

---

## ۱. Exclusion در برابر Coordination

`synchronized` می‌گوید: «در این لحظه تنها من State را عوض می‌کنم».

گاهی باید بگویید: «State هنوز آماده نیست؛ قفل را رها کن و بیدارم کن وقتی شد». این کار `wait` / `notify` است.

`sleep` داخل قفل Coordination نیست: قفل را نگه می‌دارد و شرط را چک نمی‌کند.

## ۲. قرارداد اجباری

`obj.wait()` / `notify()` / `notifyAll()` فقط وقتی قانونی‌اند که Thread **همان** `obj` را synchronized کرده باشد. وگرنه `IllegalMonitorStateException`.

```java
synchronized (lock) {
    while (!condition) {
        lock.wait(); // قفل را رها می‌کند؛ بعد از بیداری دوباره قفل می‌گیرد
    }
    // شرط برقرار است و قفل در دست ماست
}
```

## ۳. `wait` چه می‌کند؟

1. Thread وارد مجموعهٔ Waiterهای آن Monitor می‌شود.
2. Intrinsic Lock **کاملاً رها** می‌شود (شمارندهٔ Reentrant صفر می‌شود).
3. Thread در `WAITING` یا `TIMED_WAITING` می‌ماند.
4. پس از `notify`/`notifyAll`، Interrupt، یا timeout، برای **ورود مجدد به Monitor** رقابت می‌کند.
5. بعد از گرفتن دوبارهٔ قفل، از `wait` برمی‌گردد — **بدون تضمین که شرط هنوز درست باشد**.

به همین دلیل حلقهٔ `while` اجباری است.

## ۴. Spurious Wakeup و چند Waiter

JVM مجاز است `wait` را بدون notify هم برگرداند (Spurious Wakeup). علاوه بر آن، `notify` یک Waiter را انتخاب می‌کند — شاید کسی که شرطش هنوز غلط است.

```java
// غلط
if (!ready) lock.wait();

// درست
while (!ready) lock.wait();
```

## ۵. `notify` در برابر `notifyAll`

| | `notify` | `notifyAll` |
|--|----------|-------------|
| اثر | یک Waiter (انتخاب نامشخص) | همهٔ Waiterها |
| خطر | اگر چند نوع شرط روی یک Monitor باشد، ممکن است «آدم غلط» بیدار شود و بقیه خواب بمانند | Contention بیشتر؛ همه برای قفل بیدار می‌شوند |
| توصیه | فقط وقتی **همه** Waiterها یک شرط یکسان دارند و یکی کافی است | پیش‌فرض ایمن برای یادگیری و بیشتر کدها |

چند شرط متفاوت روی یک Monitor → یا `notifyAll`، یا بهتر: چند `Condition` روی `ReentrantLock` — [فصل ۱۰](10-condition-await-signal.md).

## ۶. الگوی Producer / Consumer

```java
public final class BoundedBuffer<T> {
    private final Object lock = new Object();
    private final T[] items;
    private int putIdx, takeIdx, count;

    @SuppressWarnings("unchecked")
    public BoundedBuffer(int cap) {
        items = (T[]) new Object[cap];
    }

    public void put(T x) throws InterruptedException {
        synchronized (lock) {
            while (count == items.length) {
                lock.wait();
            }
            items[putIdx] = x;
            putIdx = (putIdx + 1) % items.length;
            count++;
            lock.notifyAll();
        }
    }

    public T take() throws InterruptedException {
        synchronized (lock) {
            while (count == 0) {
                lock.wait();
            }
            T x = items[takeIdx];
            items[takeIdx] = null;
            takeIdx = (takeIdx + 1) % items.length;
            count--;
            lock.notifyAll();
            return x;
        }
    }
}
```

در Production معمولاً `ArrayBlockingQueue` همین کار را کرده — [فصل ۱۷](17-concurrent-collections-and-blocking-queues.md). این کد برای فهم Monitor است.

## ۷. Interrupt و `wait`

`wait` پرتاب `InterruptedException` می‌کند و وضعیت Interrupt را پاک می‌کند. قفل را قبل از خروج از بلوک synchronized رها می‌کنید. سیاست لغو: [فصل ۱۹](19-interruption-cancellation-and-timeouts.md).

## ۸. دام‌ها

- `wait` روی شیء A، `notify` روی شیء B؛
- فراموش کردن `notify` بعد از تغییر شرط → خواب ابدی؛
- `notify` قبل از تغییر State (Waiter بیدار می‌شود، شرط هنوز غلط، دوباره wait — معمولاً زنده می‌ماند ولی الگوی کثیف است)؛ بهتر: اول State، بعد notify؛
- استفاده از `this.wait` وقتی Client هم روی `this` wait/notify می‌کند.

## ۹. جمع‌بندی

- `wait` قفل را رها می‌کند؛ `sleep` نه.
- همیشه `while (!condition) wait`.
- برای کد جدید، اغلب `BlockingQueue` یا `Condition` خواناتر از wait/notify خام است؛ ولی Monitor را باید بخوانید چون Dump و کتابخانه‌ها پر از آن است.

---

**قبلی:** [۶. synchronized](06-synchronized-monitors-and-reentrancy.md) · **بعدی:** [۸. volatile](08-volatile-flags-and-safe-publication.md)
