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

# ۲۳. CAS، `VarHandle`، ABA و الگوهای Lock-Free

**هدف یادگیری:** به‌روزرسانی بدون قفل را در سطح سخت‌افزار بفهمید و بدانید کی Lock-Free از قفل بدتر است.

**پیش‌نیاز:** [فصل ۱۲](12-atomic-classes-for-counters.md) و [۱۴](14-java-memory-model-and-happens-before.md)

**خروجی پایان فصل:** CAS را تعریف می‌کنید، ABA را با مثال لیست می‌گویید، و بین `Atomic*` و `VarHandle` انتخاب می‌کنید.

---

## ۱. Compare-And-Set

عمل اتمی سخت‌افزاری (تقریبی):

```text
اگر مقدار فعلی == expected آن‌گاه مقدار = update و موفق
وگرنه شکست (بدون تغییر)
```

در جاوا: `AtomicInteger.compareAndSet`، `AtomicReference.compareAndSet`، و `VarHandle.compareAndSet`.

حلقهٔ Retry تا موفقیت = پیشرفت قفل‌آزاد برای *آن متغیر*. تضمین پیشرفت سیستم‌وار (wait-free برای همه) سخت‌تر است.

## ۲. Memory Ordering در VarHandle

از Java 9، `VarHandle` جای `Unsafe` عمومی برای فیلد/آرایه است:

| حالت | شهود |
|------|------|
| `get`/`set` volatile | مثل `volatile` |
| `getAcquire` / `setRelease` | دژ یک‌طرفه؛ گاهی ارزان‌تر از full volatile |
| `getOpaque` | محدودیت Reorder ضعیف‌تر؛ تخصصی |
| `getAndAdd`، `compareAndExchange` | عملیات اتمی |

برای کد روزمره `Atomic*` کافی است. VarHandle وقتی فیلد داخل شیء داغ است و نمی‌خواهید جعبهٔ Atomic جدا، یا به Acquire/Release نیاز دارید.

```java
static final VarHandle X;
static {
    try {
        X = MethodHandles.lookup().findVarHandle(Point.class, "x", int.class);
    } catch (ReflectiveOperationException e) {
        throw new ExceptionInInitializerError(e);
    }
}
```

## ۳. مسئلهٔ ABA

Thread ۱ مقدار A می‌بیند. Thread ۲ A→B→A می‌کند. Thread ۱ CAS(A→C) موفق می‌شود در حالی که ساختار *معناً* عوض شده (مثلاً گره لیست آزاد و دوباره استفاده شده).

نشانه در لیست lock-free: اشاره به گرهٔ بازیافتی.

تخفیف:

- `AtomicStampedReference` (مقدار + نسخه)؛
- `AtomicMarkableReference` (مقدار + یک بیت)؛
- عدم بازیافت گره (GC جاوا خیلی از ABA اشاره‌گر را در عمل نرم می‌کند، ولی stamp هنوز در الگوریتم‌های پیچیده لازم می‌شود).

## ۴. کی Lock-Free؟

مناسب:

- شمارنده، پرچم، تعویض Reference به شیء Immutable؛
- ساختارهایی که JDK نوشته (`ConcurrentLinkedQueue`، CHM).

نامناسب به‌عنوان اولین انتخاب:

- Invariant چند شیء؛
- بخش طولانی با I/O؛
- Contention خیلی بالا روی یک Cache Line — CAS شکست‌خورده CPU می‌سوزاند؛ گاهی قفل با park بهتر است.

Lock-free ≠ سریع‌تر. یعنی «توقف یک Thread (مثلاً Scheduling) بقیه را پشت قفل او نگه نمی‌دارد». در عوض Retry.

## ۵. الگوی تعویض Immutable

```java
private final AtomicReference<Map<String, Integer>> ref =
    new AtomicReference<>(Map.of());

void put(String k, int v) {
    ref.updateAndGet(m -> {
        var n = new HashMap<>(m);
        n.put(k, v);
        return Map.copyOf(n);
    });
}
```

در نوشتن زیاد گران است؛ در خواندن زیاد و نوشتن کم زیبا و بدون قفل خواننده.

## ۶. False Sharing پیش‌نمایش

دو Atomic کنار هم روی یک Cache Line → CAS یکی خط دیگری را باطل می‌کند. `@Contended` / پدینگ — [فصل ۲۶](26-performance-contention-false-sharing.md).

## ۷. دام Unsafe

کد Production جدید نباید `sun.misc.Unsafe` برای CAS فیلد بزند. VarHandle API عمومی است.

## ۸. جمع‌بندی

- CAS آجر Atomic و AQS است.
- ABA را بشناسید؛ stamp وقتی هویت مقدار کافی نیست.
- Lock-free را برای تک‌متغیر و کتابخانهٔ آماده نگه دارید مگر تخصص الگوریتم دارید.

---

**قبلی:** [۲۲. AQS](22-aqs-state-queue-park-unpark.md) · **بعدی:** [۲۴. Thread Pool از داخل](24-thread-pool-internals-rejection-and-forkjoin.md)
