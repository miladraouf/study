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

# ۸. `wait`/`notify` و الگوی Producer–Consumer

**هدف یادگیری:** صبر شرطی روی Monitor را درست بنویسید (همیشه در حلقه)، و صف محدود کلاسیک را با `wait`/`notifyAll` پیاده کنید — بعد بدانید در Production معمولاً `BlockingQueue` جایش را می‌گیرد.

**پیش‌نیاز:** [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md)

**خروجی پایان فصل:** یک بافر محدود thread-safe با `wait`/`notifyAll` می‌نویسید و می‌گویید چرا `if` به‌جای `while` غلط است و چرا `notify` گاهی از `notifyAll` خطرناک‌تر است.

---

## ۸.۱ صبر برای شرط، نه برای زمان

`sleep` یعنی «حدس می‌زنم بعداً خوب می‌شود». `wait` یعنی «روی این Monitor خوابیدم تا کسی `notify` کند که شاید شرط عوض شده».

سه متد روی `Object`:

| متد | نقش |
|------|------|
| `wait()` / `wait(timeout)` | قفل Monitor را **رها می‌کند** و منتظر می‌ماند |
| `notify()` | یک Waiter روی **همین** Monitor را بیدار می‌کند |
| `notifyAll()` | همهٔ Waiterهای همین Monitor را بیدار می‌کند |

هر سه باید داخل `synchronized` روی **همان** شیء صدا زده شوند وگرنه `IllegalMonitorStateException`.

## ۸.۲ چرا `wait` قفل را رها می‌کند؟

اگر رها نکند، Thread دیگر هرگز نمی‌تواند شرط را عوض کند و `notify` بدهد — بن‌بست فوری. مسیر:

1. قفل را دارم؛ شرط غلط است.
2. `wait` → می‌روم به صف انتظار Monitor؛ قفل آزاد است.
3. دیگری قفل می‌گیرد، داده را عوض می‌کند، `notifyAll`، قفل را رها می‌کند.
4. من دوباره برای قفل رقابت می‌کنم؛ بعد از گرفتن قفل از `wait` برمی‌گردم.
5. **دوباره شرط را چک می‌کنم.**

## ۸.۳ همیشه `while`، هرگز فقط `if`

```java
synchronized (lock) {
    while (!condition) {   // نه if
        lock.wait();
    }
    // شرط با داشتن قفل برقرار است
}
```

دلایل:

- **Spurious Wakeup:** بیداری بدون notify تضمینی (مجاز در JVM).
- **چند Waiter، چند شرط:** یک `notify` ممکن است کسی را بیدار کند که شرطش هنوز غلط است.
- بین notify و گرفتن دوبارهٔ قفل، Thread سوم شرط را خراب کرده.

`if (empty) wait();` باگ کلاسیک است.

## ۸.۴ بافر محدود (Producer–Consumer)

```java
public final class BoundedBuffer<E> {
    private final Object lock = new Object();
    private final E[] items;
    private int putIdx, takeIdx, count;

    @SuppressWarnings("unchecked")
    public BoundedBuffer(int capacity) {
        this.items = (E[]) new Object[capacity];
    }

    public void put(E e) throws InterruptedException {
        synchronized (lock) {
            while (count == items.length) {
                lock.wait();
            }
            items[putIdx] = e;
            putIdx = (putIdx + 1) % items.length;
            count++;
            lock.notifyAll();
        }
    }

    public E take() throws InterruptedException {
        synchronized (lock) {
            while (count == 0) {
                lock.wait();
            }
            E e = items[takeIdx];
            items[takeIdx] = null;
            takeIdx = (takeIdx + 1) % items.length;
            count--;
            lock.notifyAll();
            return e;
        }
    }
}
```

Producer وقتی پر است می‌خوابد؛ Consumer وقتی خالی است. هر تغییر `count` باید Waiterهای طرف دیگر را بیدار کند.

## ۸.۵ `notify` در برابر `notifyAll`

`notify` یک Waiter تصادفی (از دید شما) را بیدار می‌کند. اگر روی **یک** Monitor هم Producer هم Consumer با **شروط مختلف** خوابیده باشند، ممکن است Consumer بیدار شود در حالی که بافر هنوز خالی است و Producer همچنان خواب بماند — Lost Wakeup منطقی.

- چند شرط روی یک قفل → معمولاً `notifyAll`.
- یک شرط، همه Waiterها هم‌نوع → `notify` ممکن است کافی باشد.
- در Production: `BlockingQueue` یا `Condition` جدا برای «پر» و «خالی» (فصل ۱۴) تا همه را بی‌جهت بیدار نکنید.

## ۸.۶ `wait` و Interrupt

`wait` با Interrupt با `InterruptedException` برمی‌گردد؛ پرچم پاک می‌شود. قفل را دوباره در اختیار دارید وقتی Exception پرتاب می‌شود — می‌توانید Restore کنید و بیرون بروید. Invariant بافر را خراب نکنید.

## ۸.۷ در Production این را دست‌نویس نکنید

`ArrayBlockingQueue` / `LinkedBlockingQueue` همین الگو را پخته‌اند (فصل ۱۵). این فصل برای فهم Dump (`wait` روی Object) و مصاحبه و کد قدیمی است. کد جدید: صف آماده + Executor.

## ۸.۸ دام‌ها

- `wait` روی `this` و `notify` روی شیء دیگر.
- فراموش کردن `notifyAll` بعد از تغییر شرط.
- نگه داشتن قفل و صدا زدن کد Consumer داخل همان `synchronized` (Alien Method).
- Busy-wait با حلقهٔ خالی به‌جای `wait`.

## ۸.۹ جمع‌بندی

صبر شرطی = `synchronized` + `while (!cond) wait` + تغییر شرط + `notifyAll`. `wait` قفل را رها می‌کند؛ `sleep` نه. برای صف واقعی از `BlockingQueue` استفاده کنید.

---

**قبلی:** [۷. synchronized](07-synchronized-monitors-and-intrinsic-locks.md) · **بعدی:** [۹. volatile و Immutability](09-volatile-publication-and-immutability.md)
