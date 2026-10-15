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

# ۱۲. کلاس‌های Atomic برای شمارنده و به‌روزرسانی تک‌فیلدی

**هدف یادگیری:** `java.util.concurrent.atomic` را برای متغیر تکی به‌جای قفل به‌کار ببرید و حد آن را بشناسید.

**پیش‌نیاز:** [فصل ۵](05-atomicity-visibility-and-ordering.md) و [۸](08-volatile-flags-and-safe-publication.md)

**خروجی پایان فصل:** `incrementAndGet`، `compareAndSet` و `updateAndGet` را درست می‌نویسید و می‌دانید دو Atomic جدا یک Invariant مرکب نمی‌سازند.

---

## ۱. خانواده

| کلاس | نقش |
|------|-----|
| `AtomicInteger` / `AtomicLong` / `AtomicBoolean` | مقدار تکی |
| `AtomicReference<V>` | اشاره به شیء |
| `AtomicIntegerArray` و دوستان | خانه‌های آرایه با Semantics اتمی |
| `AtomicIntegerFieldUpdater` و … | فیلد volatile موجود در شیءهای زیاد (کمتر رایج؛ شکننده) |
| `LongAdder` / `LongAccumulator` | شمارندهٔ خیلی داغ با خرد کردن داخلی |
| `AtomicMarkableReference` / `AtomicStampedReference` | کمک به ABA — [فصل ۲۳](23-cas-varhandle-aba-and-lock-free.md) |

همه روی CAS (Compare-And-Set) سخت‌افزاری سوارند.

## ۲. شمارندهٔ درست

```java
private final AtomicInteger hits = new AtomicInteger();

void hit() {
    hits.incrementAndGet();
}

int snapshot() {
    return hits.get();
}
```

`get` و `set` Semantics شبیه volatile دارند؛ `incrementAndGet` حلقهٔ CAS است تا موفق شود.

## ۳. CAS دستی

```java
int prev, next;
do {
    prev = hits.get();
    next = prev + 1;
} while (!hits.compareAndSet(prev, next));
```

`incrementAndGet` همین است. اگر `next` از روی `prev` حساب شود و وسط کار کسی عوض کند، CAS شکست می‌خورد و Retry می‌کنید.

`weakCompareAndSet*` ممکن است بدون دلیل واقعی شکست بخورد (برای اسپین خیلی داغ). در کد روزمره `compareAndSet` کافی است.

## ۴. به‌روزرسانی تابعی (Java 8+)

```java
atomic.updateAndGet(v -> Math.max(v, candidate));
atomic.getAndUpdate(v -> v * 2);
atomic.accumulateAndGet(delta, Integer::sum);
```

لامبدا باید **بدون اثر جانبی** و روی مقدار فعلی خالص باشد؛ ممکن است چند بار اجرا شود.

## ۵. `AtomicReference` و ساختار Immutable

```java
private final AtomicReference<State> ref = new AtomicReference<>(State.INITIAL);

void transition(Function<State, State> f) {
    ref.updateAndGet(f);
}
```

اگر `State` Immutable باشد، تعویض کل شیء اتمی است. این الگوی قوی برای چند فیلد وابسته بدون قفل است — تا وقتی ساخت `State` جدید ارزان و تابع خالص باشد.

## ۶. حد: دو متغیر Atomic

```java
AtomicInteger x = new AtomicInteger();
AtomicInteger y = new AtomicInteger();
// x و y را «با هم» عوض کردن اتمی نیست
```

خواننده می‌تواند ترکیب پاره ببیند. راه‌حل: یک AtomicReference به رکورد، یا یک قفل.

## ۷. `LongAdder` کی؟

`AtomicLong.increment` روی یک Cache Line در Contention خیلی بالا می‌سوزد. `LongAdder` مقدار را بین سلول‌ها پخش می‌کند؛ `sum()` تقریبی/گران‌تر است. برای آمار Throughput عالی است؛ برای شمارهٔ نسخه یا موجودی حساب که باید دقیق و فوری باشد معمولاً نه.

## ۸. دام‌ها

- `get()` سپس منطق سپس `set()` بدون CAS: Check-Then-Act.
- فرض اینکه `Atomic*` کل متد را اتمی می‌کند.
- استفاده از FieldUpdater روی فیلد غیرvolatile یا غیرقابل‌دسترسی.

## ۹. جمع‌بندی

- یک متغیر، Read-Modify-Write → Atomic.
- چند متغیر وابسته → قفل یا یک Reference اتمی به شیء Immutable.
- داخلی CAS در [فصل ۲۳](23-cas-varhandle-aba-and-lock-free.md).

---

**قبلی:** [۱۱. ReadWriteLock](11-readwritelock-and-stampedlock.md) · **بعدی:** [۱۳. ExecutorService](13-executorservice-submitting-tasks.md)
