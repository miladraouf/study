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

# ۲۵. Performance: Contention، False Sharing و Tuning

**هدف یادگیری:** گلوگاه Concurrent را با مدل هزینه (قفل، Cache Line، تخصیص) پیدا کنید؛ False Sharing را بشناسید؛ و قبل از «قفل lock-free بنویس» اندازه‌گیری کنید.

**پیش‌نیاز:** [فصل ۱۲](12-executors-thread-pools-and-rejection-policies.md)، [فصل ۱۷](17-atomics-cas-and-lock-free-basics.md)، [فصل ۲۴](24-locks-internals-aqs-and-synchronization.md)

**خروجی پایان فصل:** سه سطح بهینه‌سازی (کم کردن اشتراک، دانه‌بندی، ساختار مناسب) را به ترتیب اعمال می‌کنید؛ False Sharing را تعریف می‌کنید؛ و متریک Contention را از Throughput جدا می‌کنید.

---

## ۲۵.۱ ترتیب بهینه‌سازی (اجباری)

1. **درست بودن** با JMM و تست.
2. **کم کردن اشتراک** — Confinement، Immutable، Shard.
3. **کوتاه کردن بخش بحرانی** — I/O بیرون، کپی، Commit کوتاه.
4. **دانه‌بندی قفل** — یک قفل سراسری → قفل per-account / striped.
5. **ساختار آماده** — CHM، LongAdder، Queue مناسب.
6. **آخر:** CAS دستی، Pad برای False Sharing، StampedLock.

بدون پروفایل از پلهٔ ۶ شروع کردن، سرگرمی است نه مهندسی.

## ۲۵.۲ Contention یعنی چه؟

رقابت: چند Thread هم‌زمان همان قفل/Cache Line/CAS را می‌خواهند. نشانه:

- CPU در `kernel` / `sys` بالا یا Threadها در BLOCKED/park؛
- JFR `Java Monitor Blocked` / `Lock Contention`؛
- Throughput با زیاد کردن Thread **کم** می‌شود.

اگر CPU ۱۰۰٪ در کد شماست و قفل نیست، شاید اصلاً Concurrent نیستید — محاسبه‌اید؛ Parallelism سالم. اگر CPU پایین و Latency بالا، اغلب قفل یا I/O است.

## ۲۵.۳ هزینهٔ Cache Line و False Sharing

CPU حافظه را با خط‌های معمولاً ۶۴ بایت جابه‌جا می‌کند. دو متغیر unrelated اگر روی یک Line باشند و دو Core جدا بنویسند، خط بین Cacheها **Ping-pong** می‌شود — مثل Contention روی یک متغیر.

```java
class Counters {
    volatile long a; // Thread-1 می‌نویسد
    volatile long b; // Thread-2 می‌نویسد — ممکن است همسایهٔ a در Layout
}
```

درمان: فاصله انداختن (`@Contended` در `jdk.internal.vm.annotation` یا فیلدهای padding)، یا `LongAdder` که خودش سلول پخش می‌کند، یا شیء جدا روی Heap (Alignment تضمین مطلق نیست ولی اغلب جدا می‌شوند).

False Sharing را حدس نزنید؛ با JMH + `perf` / JFR cache miss ببینید. در کد تجاری نادر است مگر شمارنده‌های داغ در یک شیء.

## ۲۵.۴ Striped Lock و ConcurrentHashMap

به‌جای یک قفل برای کل Map، چند قفل روی `hash(key) % N`. CHM داخلی از همین خانواده (Bucket/Tree + CAS) استفاده می‌کند. خودتان Stripe بنویسید فقط اگر ساختار سفارشی دارید.

قانون Stripe: خیلی کم → هنوز داغ؛ خیلی زیاد → حافظه و پیچیدگی. N توان ۲ برای ماسک.

## ۲۵.۵ `LongAdder` در برابر `AtomicLong`

Write داغ متریک: Adder. خواندن مکرر `sum()` در مسیر Request: ممکن است گران‌تر از Atomic باشد. برای id یکتا: Atomic/Sequence.

## ۲۵.۶ `StampedLock` (با احتیاط)

Optimistic Read بدون park: stamp می‌گیری، می‌خوانی، `validate`. اگر کسی نوشته، Retry یا رفتن به Read Lock. بسیار پرخطا (ABA منطقی، فراموش validate، ارتقا). فقط بعد از اینکه RWLock پروفایل شد و Optimistic ارزش داشت.

## ۲۵.۷ تخصیص و GC زیر Concurrency

هر Thread بافرهای موقت می‌سازد. موازی‌سازی Throughput تخصیص را بالا می‌برد → GC بیشتر. Escape Analysis ممکن است تخصیص را حذف کند اگر شیء از Thread فرار نکند (java-internals فصل ۱۸).

صف بزرگ از Object = فشار Heap + Backpressure خوب. اندازهٔ صف را با Latency GC معامله کنید.

## ۲۵.۸ اندازهٔ Pool دوباره، این‌بار با عدد

- زیاد کردن Thread وقتی CPU ۱۰۰٪ است معمولاً **بدتر** است.
- زیاد کردن وقتی همه در I/O‌اند ممکن است تا سقف منبع پایین‌دستی کمک کند.
- متریک: `queue depth`، `active threads`، `p99 latency`، `db pool wait`.

یک Load test با سه اندازهٔ Pool بهتر از فرمول وبلاگ است.

## ۲۵.۹ Microbenchmark دروغگو

`System.nanoTime` دور یک حلقهٔ کوتاه با JIT و Warmup غلط، دروغ می‌گوید. JMH با `@Threads` و `Blackhole`. هرگز در CI یک عدد نانوثانیه بدون Warmup را معیار قفل نکنید.

## ۲۵.۱۰ جمع‌بندی

سریع‌ترین قفل، قفلی است که گرفته نمی‌شود. False Sharing رقابت پنهان روی Cache Line است. LongAdder و CHM را قبل از قفل دست‌نویس بیاورید. Thread بیشتر ≠ سریع‌تر. اندازه بگیرید: Contention، I/O، CPU، GC چهار داستان متفاوت‌اند.

---

**قبلی:** [۲۴. AQS](24-locks-internals-aqs-and-synchronization.md) · **بعدی:** [۲۶. الگوهای طراحی](26-concurrent-design-patterns-and-architecture.md)
