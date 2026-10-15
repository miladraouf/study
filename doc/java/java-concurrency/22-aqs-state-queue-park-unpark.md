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

# ۲۲. AQS: State، صف، `park` / `unpark`

**هدف یادگیری:** اسکلت مشترک `ReentrantLock`، `Semaphore`، `CountDownLatch` و `ReentrantReadWriteLock` را بفهمید تا کد و Dump برایتان خوانا شود.

**پیش‌نیاز:** [فصل ۹](09-reentrantlock-trylock-interrupt-fairness.md) و [۱۶](16-synchronizers-latch-barrier-semaphore-phaser.md)

**خروجی پایان فصل:** نقش `state`، CAS، صف CLH-مانند و `LockSupport.park` را شرح می‌دهید و Exclusive را از Shared جدا می‌کنید.

---

## ۱. AbstractQueuedSynchronizer چیست؟

**AQS** یک چارچوب در `java.util.concurrent.locks` است. شما (یا JDK) یک عدد `int state` اتمی و دو قالب روش تعریف می‌کنید:

- آیا می‌توانم منبع را بگیرم؟ (`tryAcquire` / `tryAcquireShared`)
- رها کردن (`tryRelease` / `tryReleaseShared`)

اگر try شکست بخورد، AQS Thread جاری را در صف می‌گذارد و **park** می‌کند. موفقیت Release، successor را **unpark** می‌کند.

## ۲. state یعنی چه؟ (نمونه‌ها)

| کلاس | معنی تقریبی state |
|------|-------------------|
| `ReentrantLock` | ۰ آزاد؛ n>0 شمارندهٔ hold (مالک جدا ذخیره می‌شود) |
| `Semaphore` | تعداد مجوز باقی |
| `CountDownLatch` | شمارندهٔ باقی؛ ۰ یعنی باز |
| `ReentrantReadWriteLock` | بیت‌های بالا خواننده، پایین نویسنده (بستهٔ پیاده‌سازی) |

تغییر state با CAS است تا بدون قفلِ جدا اتمی بماند.

## ۳. صف انتظار

AQS یک صف دوطرفه از Node (هر Node یک Thread + waitStatus) نگه می‌دارد؛ از خانوادهٔ **CLH**. Threadها برای بیدار شدن به predecessor وابسته‌اند.

حالت‌های Node (شهود): CANCELLED (Timeout/Interrupt)، SIGNAL (باید successor را بیدار کنی)، CONDITION (منتقل به صف Condition)، PROPAGATE (حالت shared).

Fair acquire: فقط اگر صف خالی یا نوبت شماست try کن. Nonfair: اول barge با CAS، بعد صف.

## ۴. `LockSupport.park` / `unpark`

لایهٔ پایین‌تر از wait/notify:

```java
LockSupport.park();           // تا unpark یا interrupt
LockSupport.unpark(thread);   // مجوز یک‌باره؛ حتی قبل از park
```

`unpark` «مجوز» است نه شمارندهٔ نامحدود: دو unpark پشت‌سرهم مثل یکی است اگر park وسط نباشد. Interrupt هم park را برمی‌گرداند؛ وضعیت Interrupt را چک کنید.

در Dump: `WAITING (parking)` و Frameی در `LockSupport.park` / `AbstractQueuedSynchronizer`.

## ۵. Exclusive در برابر Shared

- **Exclusive:** یک مالک (`ReentrantLock.write`، mutex). Acquire بعدی فقط بعد از Release کامل.
- **Shared:** چند نفر همزمان (`Semaphore`، `CountDownLatch.await` وقتی باز شد، ReadLock). Release می‌تواند چند successor را بیدار کند (propagate).

`ConditionObject` داخل AQS صف جدا دارد؛ `await` Node را از صف قفل به صف شرط می‌برد و برعکس.

## ۶. الگوی ذهنی پیاده‌سازی قفل سفارشی

فقط اگر کلاس‌های آماده کافی نبودند:

1. subclass AQS (معمولاً به‌صورت inner private).
2. `tryAcquire` با CAS روی state و ثبت مالک.
3. `isHeldExclusively` برای Condition.
4. API عمومی فقط `acquire`/`release` را صدا بزند.

اشتباه در `tryRelease` (state غلط) = قفل ابدی یا بیداری الکی. تست همزمانی سخت است — ترجیح با کلاس JDK.

## ۷. چرا این برای Debug مهم است؟

وقتی سرویس می‌ماند:

- `BLOCKED` + monitor → فصل ۲۱.
- `parking` + AQS → ببینید کدام Lock/Latch/Semaphore؛ Owner را از Frameهای `locked` یا از `AbstractOwnableSynchronizer` در بعضی Dumpها.

JFR رویداد `JavaMonitor*` مال synchronized است؛ برای AQS به stack و گاهی `jdk.JavaMonitorWait` نه — به `ThreadPark` نگاه کنید.

## ۸. جمع‌بندی

- AQS = state اتمی + صف + park.
- تفاوت ابزارهای j.u.c بیشتر Semantics `tryAcquire` است نه چرخ جدا.
- park را در Dump به‌عنوان «منتظر قفل/مجوز j.u.c» بخوانید.

---

**قبلی:** [۲۱. Monitor](21-monitor-internals-mark-word-and-inflation.md) · **بعدی:** [۲۳. CAS و Lock-Free](23-cas-varhandle-aba-and-lock-free.md)
