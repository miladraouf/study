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

# ۲۶. Performance: Contention، False Sharing و خرد کردن قفل

**هدف یادگیری:** گلوگاه همزمانی را از «قفل بد» به طراحی داده برگردانید و False Sharing را تشخیص دهید.

**پیش‌نیاز:** [فصل ۲۱](21-monitor-internals-mark-word-and-inflation.md) و [۲۳](23-cas-varhandle-aba-and-lock-free.md)

**خروجی پایان فصل:** چهار راه کاهش Contention را نام می‌برید، Cache Line را به Atomicهای کنار هم وصل می‌کنید، و می‌دانید قفل درشت کی عمداً بهتر است.

---

## ۱. Contention یعنی چه؟

چند Thread برای **یک** منبع همگام‌سازی رقابت می‌کنند. علائم:

- Throughput با افزایش Thread **بدتر** می‌شود؛
- Latency صدک بالا جهش می‌کند؛
- CPU متوسط است ولی کار مفید کم (انتظار قفل) یا CPU بالا با CAS شکست‌خورده (Spin).

ابزار تأیید: [فصل ۲۷](27-diagnostics-thread-dump-jfr-hot-locks.md) نه حدس.

## ۲. چهار اهرم (به ترتیب ترجیح)

1. **کم کردن اشتراک:** هر Thread/Shard دادهٔ خودش (striping، sharding بر اساس id).
2. **Immutable / Copy-on-write / Concurrent Collection** به‌جای قفل دور ساختار قدیمی.
3. **کوتاه کردن Critical Section:** I/O و تخصیص سنگین بیرون قفل؛ کپی داده، قفل را رها، بعد کار گران.
4. **عوض کردن نوع قفل:** RWLock، StampedLock، Atomic — فقط وقتی اشتراک اجتناب‌ناپذیر است.

عوض کردن `synchronized` به `ReentrantLock` بدون تغییر طراحی معمولاً معجزه نمی‌کند.

## ۳. خرد کردن (Lock Striping)

به‌جای یک قفل برای کل Map:

```java
private final Object[] locks = new Object[16];
{ for (int i = 0; i < locks.length; i++) locks[i] = new Object(); }

Object lockFor(Object key) {
    return locks[(key.hashCode() & 0x7fffffff) % locks.length];
}
```

`ConcurrentHashMap` همین ایده را داخلی و بهتر دارد. Striping دستی وقتی ساختار سفارشی است.

دام: عملیات «روی همهٔ سطل‌ها» باید همهٔ قفل‌ها را با **ترتیب ثابت** بگیرد وگرنه Deadlock.

## ۴. قفل درشت عمدی

گاهی **یک** قفل ساده:

- Invariant چندساختار را حفظ می‌کند؛
- از بن‌بست چندقفل جلوگیری می‌کند؛
- برای بار کم کاملاً کافی است.

بهینه‌سازی Contention را وقتی متریک نشان داد انجام دهید.

## ۵. False Sharing

CPU با **Cache Line** (معمولاً ۶۴ بایت) کار می‌کند. دو متغیر unrelated روی یک خط:

- Thread A روی `hits` می‌نویسد؛
- Thread B روی `errors` می‌نویسد؛
- هر نوشتن خط دیگری را Invalidate می‌کند → مثل Contention بدون قفل منطقی.

`AtomicLong`های پشت‌سرهم در یک شیء آمار کلاسیک‌اند. راه‌ها:

- `LongAdder` (سلول‌های پخش‌شده)؛
- `@jdk.internal.vm.annotation.Contended` (در JDK داخلی؛ در اپ با `--add-exports` یا فیلد پدینگ دستی — شکننده)؛
- جدا کردن شیءهای آمار per-thread و جمع دوره‌ای.

اندازه با JMH + profiler رویداد Cache Miss، نه با حس.

## ۶. نوشتن کمتر، خواندن بدون قفل

- آمار: `LongAdder`؛
- پیکربندی: `volatile` Reference به شیء Immutable؛
- کش: CHM یا CopyOnWrite.

## ۷. هزینهٔ بی‌دلیل همگام‌سازی

- `StringBuffer` محلی؛
- `Collections.synchronizedList` وقتی لیست Thread-confined است؛
- log با قفل سراسری در hot path (async appender).

JIT ممکن است قفل Thread-local را Elide کند؛ به آن تکیه نکنید.

## ۸. آزمایش فکری

سرویس شمارندهٔ بازدید per `userId`. یک `AtomicLong` جهانی؟ CHM از id به LongAdder؟ شارد بر اساس `id % N`؟ با نرخ ۱M/s و ۱۰k کلید داغ کدام Cache Line داغ می‌شود؟

## ۹. جمع‌بندی

- اول اشتراک را کم کنید، بعد قفل را عوض کنید.
- False Sharing = Contention پنهان سخت‌افزاری.
- قفل درشت تا وقتی اندازه نگرفته‌اید گناه نیست.

---

**قبلی:** [۲۵. Virtual Thread](25-virtual-threads-pinning-structured-concurrency.md) · **بعدی:** [۲۷. عیب‌یابی](27-diagnostics-thread-dump-jfr-hot-locks.md)
