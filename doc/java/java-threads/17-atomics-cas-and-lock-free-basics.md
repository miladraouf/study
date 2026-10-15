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

# ۱۷. Atomic، CAS و مبانی Lock-Free

**هدف یادگیری:** عملیات اتمی تک‌متغیر را با کلاس‌های `java.util.concurrent.atomic` بنویسید، CAS را به‌عنوان «مقایسه کن و عوض کن» بفهمید، و حد Lock-Free را با Invariant چندفیلدی قاطی نکنید.

**پیش‌نیاز:** [فصل ۹](09-volatile-publication-and-immutability.md)؛ شمارندهٔ ناامن از [فصل ۵](05-shared-state-races-and-visibility-intro.md)

**خروجی پایان فصل:** `AtomicInteger` و `compareAndSet` را درست به کار می‌برید؛ می‌گویید چرا `AtomicInteger` جایگزین قفل برای انتقال دو حساب نیست؛ و `LongAdder` را برای آمار داغ انتخاب می‌کنید.

---

## ۱۷.۱ مشکل قفل برای یک `int`

برای `++`، `synchronized` صحیح است ولی تحت Contention شدید ممکن است Threadها park شوند. Atomicها معمولاً با CAS سخت‌افزاری (Compare-And-Swap) بدون Monitor جلو می‌روند: یک متغیر، یک عملیات.

```java
private final AtomicInteger nextId = new AtomicInteger();

int id = nextId.incrementAndGet(); // اتمی
```

خانواده: `AtomicBoolean`، `AtomicInteger`، `AtomicLong`، `AtomicReference<V>`، آرایه‌ها، `AtomicIntegerFieldUpdater` (کمتر در کد جدید؛ VarHandle).

## ۱۷.۲ CAS یعنی چه؟

«اگر مقدار هنوز همان `expected` است، بگذار `update`؛ بگو موفق شدی یا نه.»

```java
AtomicInteger n = new AtomicInteger(10);
boolean ok = n.compareAndSet(10, 11); // true اگر هنوز 10 بود
```

حلقهٔ Retry:

```java
int cur;
do {
    cur = ref.get();
} while (!ref.compareAndSet(cur, cur + 1));
```

`incrementAndGet` همین الگو را داخل خود دارد. اگر بین `get` و CAS کسی عوض کند، Retry — پیشرفت بقیه تضمین می‌شود (Lock-Free در معنای «سیستم به‌خاطر یک Thread خوابیده نمی‌ایستد»؛ یک Thread ممکن است گرسنه بماند).

## ۱۷.۳ `updateAndGet` / `accumulateAndGet`

به‌جای حلقهٔ دستی:

```java
balance.updateAndGet(b -> Math.min(b + delta, CAP));
```

تابع باید **بدون Side Effect** و ترجیحاً کوتاه باشد چون ممکن است چند بار اجرا شود.

## ۱۷.۴ ABA

CAS فقط مقدار را می‌بیند. مقدار از A به B و دوباره A برگردد؛ CAS فکر می‌کند هیچ نشده. گاهی مهم است (گرهٔ لیست آزادشده و دوباره allocate شده). درمان: `AtomicStampedReference` / `AtomicMarkableReference` (نسخه + مقدار). در شمارندهٔ ساده ABA مسئله نیست.

## ۱۷.۵ `AtomicReference` و Immutable Holder

برای تعویض اتمی کل وضعیت:

```java
private final AtomicReference<State> state = new AtomicReference<>(State.initial());

public void activate() {
    state.updateAndGet(s -> s.activated());
}
```

هر `State` Immutable است. خواننده `get()` یک Snapshot سازگار می‌گیرد بدون قفل. اگر به‌روزرسانی به چند شیء جدا مربوط است، یک Holder آن‌ها را با هم عوض کند.

## ۱۷.۶ `LongAdder` و `LongAccumulator`

تحت Write خیلی داغ (متریک)، `AtomicLong` همه را روی یک Cache Line می‌زند. `LongAdder` سلول‌ها را پخش می‌کند؛ `sum()` تقریبی/گران‌تر در لحظه. برای شمارندهٔ آمار عالی؛ برای شمارهٔ فاکتور یکتا که باید دقیق و یکنواخت باشد، `AtomicLong` یا DB Sequence.

## ۱۷.۷ VarHandle (اشارهٔ Expert)

از Java 9، `VarHandle` مدل یکنواخت برای volatile/CAS/ordered access روی فیلد و آرایه است. Atomic کلاس‌ها روی همین زیرساخت‌اند. برای کد کاربردی، Atomic* کافی است؛ برای کتابخانهٔ قفل‌زدایی، VarHandle.

## ۱۷.۸ Lock-Free یعنی بدون Invariant چند‌کلمه؟

یک CAS یک Word (یا Reference) را اتمی می‌کند. انتقال پول بین دو حساب دو متغیر است — یک CAS کافی نیست. گزینه‌ها: قفل هر دو حساب؛ یا یک ساختار که هر دو موجودی را در یک Immutable State نگه دارد و CAS روی Reference؛ یا STM که در JDK استاندارد نیست.

«Lock-Free بنویس چون سریع‌تر است» بدون پروفایل معمولاً غلط و پر از ABA/Retry است.

## ۱۷.۹ `volatile` در برابر Atomic

`volatile int` خواندن/نوشتن تک‌دسترسی اتمی + Visibility. `AtomicInteger` همان به‌علاوهٔ `increment`/`CAS`. اگر فقط پرچم: volatile. اگر `++`: Atomic.

## ۱۷.۱۰ جمع‌بندی

CAS قلب Atomic است: تلاش، شکست، Retry. برای یک شمارنده یا Reference به شیء Immutable عالی است. برای Invariant چندفیلدی یا قفل بگذارید یا کل Snapshot را یک‌جا عوض کنید. آمار داغ: `LongAdder`.

---

**قبلی:** [۱۶. Synchronizerها](16-synchronizers-latch-barrier-semaphore-phaser.md) · **بعدی:** [۱۸. CompletableFuture](18-completablefuture-everyday-async.md)
