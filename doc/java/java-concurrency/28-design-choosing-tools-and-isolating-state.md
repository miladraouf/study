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

# ۲۸. طراحی: انتخاب ابزار، انزوای State و قرارداد API

**هدف یادگیری:** قبل از کدنویسی قفل، معماری همزمانی را روی کاغذ ثابت کنید تا API عمومی شما تلهٔ Deadlock نشود.

**پیش‌نیاز:** سطح دوم و سوم؛ [فصل ۲۶](26-performance-contention-false-sharing.md)

**خروجی پایان فصل:** برای یک سرویس کوچک جدول انتخاب ابزار می‌نویسید، Thread-safety را در Javadoc قرارداد می‌کنید، و `ThreadLocal` را بی‌نشت به‌کار می‌برید.

---

## ۱. سؤال‌های طراحی (به ترتیب)

1. آیا می‌توان State را **Thread-confined** کرد؟ (یک Thread مالک)
2. آیا می‌توان **Immutable** منتشر کرد؟
3. آیا ساختار **j.u.c** همان Invariant را می‌دهد؟
4. آیا یک **AtomicReference** به snapshot کافی است؟
5. حالا قفل — کوچک‌ترین Invariant، شیء خصوصی، ترتیب مستند.
6. آیا اصلاً این کار باید در-process باشد یا صف پیام بین فرایند؟

اگر به ۶ رسیدید، قفل جاوا مسئلهٔ توزیع‌شدگی را حل نمی‌کند.

## ۲. جدول انتخاب فشرده

جزئیات در فصل‌های مربوط؛ اینجا تصمیم سریع:

| مسئله | ابزار اول |
|--------|-----------|
| شمارنده / پرچم تکی | `Atomic*` / `volatile` |
| Map مشترک | `ConcurrentHashMap` |
| دست‌به‌دست کردن کار | `BlockingQueue` کران‌دار |
| بخش چندفیلدی کوتاه | `synchronized` روی قفل خصوصی |
| tryLock / چند Condition | `ReentrantLock` |
| خواندن >> نوشتن سفارشی | `ReadWriteLock` |
| هماهنگی گروهی | Latch / Barrier / Semaphore |
| I/O زیاد، جاوا ۲۱ | Virtual Thread + Semaphore برای منبع محدود |
| CPU موازی تقسیم‌پذیر | `ForkJoinPool` اختصاصی نه commonPool برای I/O |

## ۳. قرارداد Thread-safety در API

مستند کنید:

- شیء **immutable** است؛
- یا **thread-safe** (همهٔ متدهای public)؛
- یا **نه** — Caller باید همگام کند (مثل `ArrayList`).
- اگر قفل می‌گیرید: آیا Client مجاز است همان قفل را بگیرد؟ (ترجیحاً خیر — قفل خصوصی).

مثال بد: `getMap()` که `HashMap` داخلی زنده برمی‌گرداند. یا برگردانید snapshot غیرقابل‌تغییر، یا `ConcurrentHashMap` را به‌عنوان بخشی از قرارداد اعلام کنید.

متد callback داخل قفل (`listeners.forEach` با قفل نگه داشته) → Client در callback دوباره API شما را صدا می‌زند → Deadlock. الگو: کپی Listenerها، قفل را رها، بعد صدا بزن.

## ۴. ThreadLocal

```java
private static final ThreadLocal<SimpleDateFormat> FMT =
    ThreadLocal.withInitial(() -> new SimpleDateFormat("yyyy-MM-dd"));
```

مناسب: شیء غیرthread-safe که می‌خواهید per-thread بماند (`SimpleDateFormat` قدیمی؛ امروز `DateTimeFormatter` immutable بهتر است).

دام Pool: مقدار از Request قبلی می‌ماند. همیشه در `finally`: `tl.remove()` در مرز Request.

در VT، ThreadLocal برای دادهٔ بزرگ پرهزینه است — فصل ۲۵.

## ۵. انزوا با صف (Actor سبک)

یک Thread (یا یک کارگر) تنها کسی است که `AccountState` را عوض می‌کند. بقیه پیام `Deposit` در صف می‌گذارند. Race روی موجودی حذف می‌شود؛ Throughput محدود به یک Actor است — برای یک حساب کافی، برای میلیون حساب با partition بر اساس `accountId`.

## ۶. امنیت و عملیات (تهدید / پاسخ)

| تهدید | پاسخ |
|--------|------|
| `CachedThreadPool` بی‌کران زیر ترافیک | سقف Thread + صف کران‌دار + Rejection |
| قفل روی Object قابل‌دسترس Client | قفل خصوصی |
| Interrupt خورده‌شده | Restore پرچم؛ Shutdown آویزان نماند |
| نشت ThreadLocal در Pool | `remove` در مرز |
| I/O داخل قفل | Timeout خارجی هیچ‌وقت قفل را باز نمی‌کند |

این‌ها Exploitنویسی نیست؛ دفاع از Availability سرویس خودتان است.

## ۷. تست همزمانی

- تست واحد معمولی Race را نمی‌گیرد.
- `CountDownLatch` برای شروع هم‌زمان، چند Thread، تکرار، Timeout.
- ابزارهایی مثل jcstress برای JMM؛ برای تیم روزمره حداقل تست استرس + assertion Invariant.
- هرگز `Thread.sleep` را به‌عنوان همگام‌سازی تست تکیه نکنید.

## ۸. جمع‌بندی

- کمترین قدرت لازم؛ قرارداد API صریح؛ Callback بیرون قفل.
- جدول فصل ۳۰ را هنگام طراحی کنار دست بگذارید.

---

**قبلی:** [۲۷. عیب‌یابی](27-diagnostics-thread-dump-jfr-hot-locks.md) · **بعدی:** [۲۹. آزمایشگاه](29-hands-on-labs-and-expert-projects.md)
