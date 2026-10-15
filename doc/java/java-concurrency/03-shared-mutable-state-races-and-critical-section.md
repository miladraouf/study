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

# ۳. Shared Mutable State: Race، Lost Update و Critical Section

**هدف یادگیری:** ریشهٔ تقریباً همهٔ باگ‌های همزمانی را بشناسید: چند Thread، یک دادهٔ قابل‌تغییر، بدون قرارداد دسترسی.

**پیش‌نیاز:** [فصل ۲](02-process-thread-core-and-scheduling.md)

**خروجی پایان فصل:** یک Lost Update را خط‌به‌خط شرح می‌دهید، Critical Section را مشخص می‌کنید، و Race Condition را از Data Race جدا می‌کنید.

---

## ۱. فرمول مشکل

باگ همزمانی معمولاً این است:

```text
بیش از یک Thread  +  دادهٔ مشترک  +  حداقل یک نویسنده  +  بدون همگام‌سازی کافی
```

اگر داده مشترک نباشد (هر Thread کپی خودش را دارد) یا Immutable باشد، بسیاری از قفل‌ها حذف می‌شوند. این اصل را در [فصل ۱۵](15-safe-publication-immutability-and-dcl.md) و [۲۸](28-design-choosing-tools-and-isolating-state.md) دوباره می‌بینید.

## ۲. مثال کلاسیک: شمارنده

```java
class Counter {
    int n;

    void inc() {
        n = n + 1; // خواندن، جمع، نوشتن — سه قدم منطقی
    }
}
```

دو Thread همزمان `inc` را صدا می‌زنند. هر دو `n == 0` می‌خوانند، هر دو `1` می‌نویسند؛ نتیجهٔ نهایی `1` است نه `2`. به این **Lost Update (به‌روزرسانی ازدست‌رفته)** می‌گویند.

`n++` در جاوا اتمی نیست — حتی روی `int`. جزئیات Atomicity در [فصل ۵](05-atomicity-visibility-and-ordering.md) و ابزار `AtomicInteger` در [فصل ۱۲](12-atomic-classes-for-counters.md).

## ۳. Check-Then-Act

الگوی دوم:

```java
if (!map.containsKey(id)) {
    map.put(id, create(id));
}
```

بین `containsKey` و `put` Thread دیگر همان `id` را درج می‌کند. هر دو «نبود» را دیده‌اند. حتی `HashMap` معمولی Concurrent-safe نیست و ممکن است حلقه یا فساد ساختار بدهد. راه‌حل روزمره: `ConcurrentHashMap.computeIfAbsent` — [فصل ۱۷](17-concurrent-collections-and-blocking-queues.md).

## ۴. Read-Modify-Write

هر عملیات «بخوان، تغییر بده، بنویس» روی State مشترک مشکوک است: موجودی حساب، اندازهٔ بافر، شمارهٔ نسخه. یا باید کل سه‌قدمی در یک Critical Section باشد، یا از CAS/Atomic استفاده کنید.

## ۵. Critical Section چیست؟

**Critical Section (بخش بحرانی)** قطعه‌کدی است که در هر لحظه باید حداکثر یک Thread (یا تعداد مشخصی، مثلاً چند Reader) به آن Invariant دست بزند.

Invariant مثال: «`size` برابر تعداد عناصر واقعی لیست است». اگر یک Thread عنصر اضافه کند و دیگری `size` را بخواند وسط کار، Invariant می‌شکند.

قفل باید **همان Invariant** را بپوشاند، نه بیشتر. قفل کردن کل متد ۵۰خطی در حالی که فقط دو خط State را عوض می‌کنند Contention می‌سازد.

## ۶. Race Condition در برابر Data Race

دو اصطلاح که قاطی می‌شوند:

| اصطلاح | معنی |
|--------|------|
| **Data Race** | دو Thread به یک مکان حافظه بدون Happens-Before دسترسی دارند و حداقل یکی Write است. رفتار از دید JMM تعریف‌نشده/خلاف شهود می‌شود. |
| **Race Condition** | نتیجهٔ منطقی به Timing بستگی دارد. ممکن است بدون Data Race هم باشد (مثلاً دو قفل جدا برای دو فیلد وابسته). |

مثال Race بدون Data Race: هر فیلد با `synchronized` جدا محافظت شود، اما «انتقال پول» باید هر دو حساب را با هم ببیند. جزئیات JMM: [فصل ۱۴](14-java-memory-model-and-happens-before.md).

## ۷. Thread Confinement (انزوا)

ساده‌ترین قفل، قفل نداشتن است:

- متغیر محلی و Stack فقط مال همان Thread است؛
- شیء را از سازنده تا انتها فقط یک Thread ببیند؛
- یا State را از طریق صف به Thread مالک بفرستید (مثل Actor ساده / Thread یک رویداد).

`ThreadLocal` انزوا می‌دهد اما دام نشت در Thread Pool دارد — [فصل ۲۸](28-design-choosing-tools-and-isolating-state.md).

## ۸. تمرین سریع

این کد را روی کاغذ Interleave کنید (A وسط B):

```java
void transfer(Account from, Account to, int amount) {
    from.balance -= amount;
    to.balance += amount;
}
```

چه Invariantای می‌شکند اگر Thread دیگر جمع کل حساب‌ها را بخواند؟ چه قفلی لازم است (ترتیب قفل: [فصل ۱۸](18-deadlock-livelock-starvation.md))؟

## ۹. جمع‌بندی

- مشکل = Shared + Mutable + هم‌زمانی بدون قرارداد.
- Lost Update و Check-Then-Act دو چهرهٔ رایج‌اند.
- Critical Section را حول Invariant بکشید، نه حول «کل کلاس».

---

**قبلی:** [۲. Process و Thread](02-process-thread-core-and-scheduling.md) · **بعدی:** [۴. APIی Thread](04-thread-api-start-join-sleep-daemon.md)
