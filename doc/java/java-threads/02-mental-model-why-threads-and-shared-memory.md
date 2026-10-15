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

# ۲. مدل ذهنی: چرا Thread و حافظهٔ مشترک

**هدف یادگیری:** بفهمید Thread چه مسئله‌ای را حل می‌کند، هزینهٔ واقعی‌اش چیست، و چرا مدل پیش‌فرض جاوا Shared Memory است نه Message Passing.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-process-core-concurrency-vs-parallelism.md)

**خروجی پایان فصل:** برای یک سناریو می‌گویید «اینجا Thread لازم است / لازم نیست / باید Task باشد نه Thread خام»، و مسیر دادهٔ مشترک را روی کاغذ می‌کشید.

---

## ۲.۱ چرا اصلاً چند Thread؟

یک Thread یعنی برنامه در هر لحظه یک کار را تا ته می‌رود. چند Thread وقتی مفید است که:

1. **منتظر ماندن** را با کار دیگر پر کنید (I/O، قفل دیتابیس، Timer).
2. **چند Core** را برای محاسبهٔ موازی به کار بگیرید.
3. **جدا کردن نگرانی‌ها** در Runtime: مثلاً Thread قبول اتصال، Thread پردازش، Thread متریک — با مرز مشخص.

اگر برنامهٔ شما یک اسکریپت کوتاه ترتیبی است، Thread اضافه فقط پیچیدگی است.

## ۲.۲ مدل Shared Memory جاوا

جاوا به‌صورت پیش‌فرض Message Passing (ارسال پیام بین Actorهای ایزوله) نیست. Threadها **همان Objectها** را روی Heap می‌بینند:

```text
Thread A ──┐
           ├──► account.balance   (یک فیلد روی Heap)
Thread B ──┘
```

ارتباط «ارزان» است: یک Reference. هماهنگی «گران» است: باید قرارداد بگذارید چه کسی کی می‌خواند/می‌نویسد.

سه سبک هماهنگی که در این مجموعه می‌آید:

| سبک | ایده | ابزار نمونه |
|------|------|-------------|
| **جلوگیری از اشتراک** | هر Thread دادهٔ خودش | Thread Confinement، Stack محلی، Immutable |
| **هماهنگی با قفل** | ورود انحصاری به بخش بحرانی | `synchronized`، `ReentrantLock` |
| **هماهنگی بدون قفل سنگین** | عملیات اتمی یا ساختار Concurrent | `AtomicInteger`، `ConcurrentHashMap` |

اولین انتخاب درست معمولاً **کم کردن اشتراک** است، نه قفل پیچیده‌تر.

## ۲.۳ آنچه خصوصی است و آنچه نیست

```java
void compute(int n) {
    int local = n * 2;          // روی Stack این Thread؛ اشتراک نیست
    this.total += local;        // فیلد شیء روی Heap؛ اگر چند Thread به this برسند، اشتراک است
}
```

دام رایج: «متغیر محلی همیشه امن است». خود `local` امن است؛ اما اگر `local` یک Reference به List مشترک باشد، **محتوای آن List** مشترک است.

## ۲.۴ ترتیب اجرا تضمین نیست

بدون Synchronization، OS می‌تواند بین دو خط جاوا Context Switch کند. حتی «دو خط ساده» در Bytecode چند دستور است:

```java
counter++; // خواندن، جمع، نوشتن — سه گام منطقی؛ قابل شکستن بین Threadها
```

علاوه بر Interleaving (درهم‌تنیدن دستورات)، Cache و Reorder هم Visibility را خراب می‌کنند (فصل ۵ مقدماتی، فصل ۱۹ دقیق).

> شهود غلط: «روی ماشین من همیشه درست کار می‌کند». Raceها وابسته به Timing هستند؛ تست تک‌هسته‌ای یا Load کم آن‌ها را پنهان می‌کند.

## ۲.۵ هزینهٔ پنهان Thread

- **حافظه:** هر Platform Thread Stack صدها کیلوبایت تا مگابایت.
- **زمان ساخت:** `new Thread().start()` برای کار کوتاه، Overhead غالب می‌شود → Executor (فصل ۱۲).
- **پیچیدگی ذهنی:** Deadlock، نشت، ترتیب غیرقطعی، تست سخت.
- **منبع پایین‌دستی:** ۲۰۰۰ Thread یعنی تا ۲۰۰۰ Query هم‌زمان به DB — DB می‌میرد نه JVM.

## ۲.۶ چه وقت Thread نسازید؟

- کار کاملاً ترتیبی است و Latency مهم نیست.
- می‌توانید با یک حلقه یا Batch همان کار را ساده‌تر تمام کنید.
- فقط می‌خواهید «سریع‌تر شود» بدون اندازه‌گیری: موازی‌سازی کور اغلب کندتر است.
- Framework قبلاً Pool دارد (Servlet Container، Spring `@Async` با Executor). Thread خام روی Thread آن‌ها سوار کردن معمولاً اشتباه است.

## ۲.۷ Task در برابر Thread

از همین‌جا عادت کنید:

```text
«می‌خواهم این کار در پس‌زمینه انجام شود»
    ≠ «یک Thread جدید بسازم»
    = «یک Task به Executor / Virtual Thread بسپارم»
```

Thread منبع کمیاب است؛ Task واحد کار است. فصل ۳ ساخت خام را یاد می‌دهد چون باید مکانیزم را بفهمید؛ از فصل ۱۲ به بعد مسیر درست Production، Pool است.

## ۲.۸ آزمایش فکری

برنامهٔ گزارش شبانه: خواندن ۱۰ فایل بزرگ از دیسک، تبدیل، نوشتن یک فایل خروجی.

- اگر تبدیل CPU-heavy است: چند Worker محدود به تعداد Core + صف فایل‌ها.
- اگر دیسک یک HDD است: ۱۰ Thread موازی ممکن است Seek را بدتر کند.
- اگر خروجی یک فایل است: نوشتن موازی بدون هماهنگی فایل را خراب می‌کند — اشتراک روی Writer.

اول گلوگاه را نام ببرید (CPU، دیسک، قفل خروجی)، بعد Thread.

## ۲.۹ جمع‌بندی

Thread ابزار هم‌پوشانی کار و استفاده از چند Core است، روی Heap مشترک. ارزان‌ترین ایمنی، نساختن اشتراک است. Thread خام واحد کار نیست؛ Task است.

---

**قبلی:** [۱. پیش‌نیازها](01-prerequisites-process-core-concurrency-vs-parallelism.md) · **بعدی:** [۳. ساخت Thread](03-creating-threads-thread-runnable-start-vs-run.md)
