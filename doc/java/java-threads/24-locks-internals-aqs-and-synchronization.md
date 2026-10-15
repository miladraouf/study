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

# ۲۴. داخل قفل‌ها: Monitor، AQS و Synchronization

**هدف یادگیری:** تصویر داخلی Intrinsic Lock و `AbstractQueuedSynchronizer` را داشته باشید تا Dump، Contention و تفاوت `synchronized` با `ReentrantLock` را از روی مکانیزم توضیح دهید — نه از روی حفظ API.

**پیش‌نیاز:** [فصل ۷](07-synchronized-monitors-and-intrinsic-locks.md)، [فصل ۱۴](14-explicit-locks-reentrantlock-rwlock-condition.md)، [فصل ۱۹](19-java-memory-model-and-happens-before.md). جزئیات HotSpot: [java-internals — فصل ۱۶](../java-internals/16-locks-internals-monitors-synchronized-aqs.md)

**خروجی پایان فصل:** مسیر سریع بدون Contention را از Inflating به ObjectMonitor جدا می‌کنید؛ صف CLH-مانند AQS و نقش `LockSupport.park` را شرح می‌دهید؛ و می‌گویید چرا `BLOCKED` مخصوص Monitor است.

---

## ۲۴.۱ دو دنیا، یک هدف

هر دو Mutual Exclusion + HB می‌خواهند:

- **Intrinsic / Monitor:** bytecode `monitorenter`/`monitorexit`؛ سخت‌افزار و JVM روی Mark Word Object بهینه کرده‌اند.
- **AQS:** کتابخانهٔ جاوا؛ state عددی + صف Waiter؛ `ReentrantLock`، `Semaphore`، `CountDownLatch`، `FutureTask`، خیلی از Queueها روی آن سوارند.

انتخاب API اغلب سادگی در برابر قابلیت است؛ از نظر حافظه هر دو Fence دارند.

## ۲۴.۲ Monitor در HotSpot (مدل ذهنی)

Object Header شامل **Mark Word** است که در مسیر بدون رقابت، قفل را «سبک» نگه می‌دارد (تاریخچه: Thin Lock؛ Biased Locking در JDKهای جدیدتر deprecate/حذف شده — Exact نسخه را بخوانید).

وقتی رقابت واقعی می‌شود، قفل **Inflate** می‌شود به `ObjectMonitor` با صف ورود و صف `wait`. Thread منتظر ورود در Dump: `BLOCKED (on object monitor)`.

`wait`/`notify` روی همین ObjectMonitor است؛ صف Wait با صف Entry جدا است. به همین دلیل `notify` اشتباه می‌تواند Waiter شرط غلط را بیدار کند (فصل ۸).

Reentrancy: شمارنده در Monitor؛ همان Thread دوباره `monitorenter` می‌کند بدون خواب.

## ۲۴.۳ AQS در یک تصویر

`AbstractQueuedSynchronizer` یک `int state` (یا long در نسخهٔ Long) و یک صف دوطرفه از Nodeهای Thread منتظر دارد.

زیرکلاس معنی `state` را تعریف می‌کند:

| کلاس | معنی تقریبی state |
|--------|-------------------|
| `ReentrantLock` | ۰ آزاد؛ >۰ تعداد hold (و owner جدا) |
| `Semaphore` | تعداد مجوز باقی |
| `CountDownLatch` | شمارندهٔ باقی؛ ۰ یعنی باز |
| `ReentrantReadWriteLock` | بیت‌های reader/writer فشرده در state |

عملیات:

1. تلاش CAS روی `state` (مسیر سریع، بدون صف).
2. شکست → Node بساز، به صف وصل کن، در صورت نیاز `LockSupport.park`.
3. Unlock: `state` را آزاد کن، Successor را `unpark`.

Fair lock: فقط اگر صف خالی یا نوبت تو است CAS بزن — Throughput کمتر، Starvation کمتر.

## ۲۴.۴ `LockSupport.park` / `unpark`

Park یعنی «این Thread را تا unpark یا Interrupt یا (گاهی) spurious بخوابان». برخلاف `wait`، به Monitor شیء کاربر وصل نیست. به همین دلیل Dump می‌گوید `WAITING (parking)` و `parking to wait for <0x…> (a ReentrantLock$NonfairSync)`.

`unpark` مجوز را «از قبل» هم می‌تواند بگذارد (permit یک‌تایی) تا park بعدی فوری برگردد — طراحی برای جلوگیری از Lost Wakeup بین «می‌خواهم بخوابم» و park.

## ۲۴.۵ ConditionObject

`Condition` در AQS صف جدا از صف قفل است. `await`: قفل را کاملاً رها کن (همهٔ holdها)، برو صف Condition، park؛ بعد از signal دوباره باید قفل را مثل ورود اولیه بگیری. شمارندهٔ reentrant حفظ می‌شود.

## ۲۴.۶ چرا هنوز `synchronized` سریع است؟

مسیر بدون رقابت Monitor در JVM با CAS روی Mark Word بسیار کوتاه است و JIT آن را خوب می‌شناسد (قفل‌زدایی، Coarsening، Inflating فقط در رقابت). `ReentrantLock` انعطاف دارد ولی یک لایهٔ شیء و فراخوانی جاوا اضافه می‌کند.

قانون تجربی تکرارشده در ادبیات: بدون نیاز به `tryLock`/Condition، `synchronized` را ترجیح دهید مگر پروفایل خلاف بگوید.

## ۲۴.۷ خواندن Dump با این مدل

- `BLOCKED` + `waiting to lock <addr>` → ObjectMonitor؛ owner را با همان addr پیدا کنید.
- `parking to wait for <sync>` → AQS؛ `locked ownable synchronizers` در dump بعضی JDKها owner را نشان می‌دهد.
- `wait()` → `WAITING (on object monitor)` در صف wait نه entry.

اگر همه در `park` روی یک `ArrayBlockingQueue` هستند، ظرفیت صفر شده یا Consumer مرده — قفل طراحی شما نیست، Backpressure است.

## ۲۴.۸ نوشتن Synchronizer سفارشی

تقریباً نکنید. اگر کردید: فقط با ارث از AQS، `tryAcquire`/`tryRelease` صحیح، و تست jcstress. باگ Lost Wakeup در park دستی بسیار آسان است.

## ۲۴.۹ جمع‌بندی

Monitor = قفل داخل Object و JVM؛ AQS = state+صف+park در کتابخانه. هر دو در رقابت Thread را می‌خوابانند. Dump زبان این دو دنیا را متفاوت حرف می‌زند. مسیر بدون رقابت را مقدس بدانید؛ رقابت را با دانه‌بندی و طراحی کم کنید نه با «قفل هوشمندتر» به‌تنهایی.

---

**قبلی:** [۲۳. Virtual Thread](23-virtual-threads-and-structured-concurrency.md) · **بعدی:** [۲۵. Performance و Contention](25-performance-contention-false-sharing-and-tuning.md)
