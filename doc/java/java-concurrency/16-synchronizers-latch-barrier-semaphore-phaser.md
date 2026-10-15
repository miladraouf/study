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

# ۱۶. Synchronizerها: Latch، Barrier، Semaphore و Phaser

**هدف یادگیری:** هماهنگی «چند Thread به یک نقطه برسند / N مجوز / فاز چندمرحله‌ای» را با کلاس آماده بنویسید، نه با `wait` دست‌ساز.

**پیش‌نیاز:** [فصل ۹](09-reentrantlock-trylock-interrupt-fairness.md) و [۱۳](13-executorservice-submitting-tasks.md)

**خروجی پایان فصل:** برای هر سناریو یکی از Latch / Barrier / Semaphore / Phaser را انتخاب می‌کنید و محدودیت one-shot بودن Latch را می‌دانید.

---

## ۱. `CountDownLatch` — یک‌بار، N رویداد

```java
CountDownLatch ready = new CountDownLatch(nWorkers);
// هر کارگر در پایان:
ready.countDown();
// هماهنگ‌کننده:
ready.await();
```

شمارنده فقط پایین می‌آید؛ Reset ندارد. مناسب: «صبر کن تا همهٔ Workerها استارت/تمام شوند»، «صبر کن تا سرویس وابسته یک‌بار آماده شود».

`await(timeout)` را در Request وب فراموش نکنید.

## ۲. `CyclicBarrier` — چند دور، همه در خط پایان

```java
CyclicBarrier barrier = new CyclicBarrier(parties, () -> mergePhase());
// هر party:
doWork();
barrier.await(); // تا همه برسند؛ بعد اختیاری mergePhase روی آخرین Thread
```

قابل Reset. اگر یکی Timeout/Interrupt شود، Barrier می‌شکند (`BrokenBarrierException`) و بقیه هم باید فاز را رها کنند.

مناسب الگوریتم‌های موازی چندمرحله‌ای. برای «یک‌بار صبر برای شروع» Latch ساده‌تر است.

## ۳. `Semaphore` — N مجوز

```java
Semaphore permits = new Semaphore(10); // حداکثر ۱۰ همزمان
permits.acquire();
try {
    callLimitedApi();
} finally {
    permits.release();
}
```

- `acquire` Interruptپذیر است؛ `acquireUninterruptibly` خیر.
- Fair بودن در سازنده.
- `tryAcquire` برای رد کردن کار وقتی شلوغ است.

Semaphore قفل نیست (مالک Thread ندارد)؛ `release` اضافه اگر اشتباه شود مجوز جعلی می‌سازد. برای Mutual Exclusion با مالکیت، Lock بهتر است. برای محدود کردن اتصال JDBC/HTTP عالی است.

`new Semaphore(1)` ≈ Mutex غیر مالک‌دار؛ Reentrancy ندارد.

## ۴. `Phaser` — Barrier پویا

تعداد party می‌تواند وسط کار عوض شود (`register` / `arriveAndDeregister`). فاز عددی دارد. مناسب Pipeline چندمرحله‌ای با تعداد Thread متغیر.

سنگین‌تر از Barrier؛ اگر تعداد ثابت است `CyclicBarrier` کافی است.

## ۵. `Exchanger` — تعویض دو طرفه

دو Thread داده رد و بدل می‌کنند (`exchange`). نادر؛ برای بافرهای جفت‌شده. معمولاً صف ساده‌تر است.

## ۶. جدول انتخاب

| سؤال | ابزار |
|------|--------|
| صبر تا N رویداد یک‌بار | `CountDownLatch` |
| همه با هم وارد فاز بعد شوند، تکرار شود | `CyclicBarrier` |
| حداکثر N کار همزمان | `Semaphore` |
| فاز پویا، تعداد متغیر | `Phaser` |
| صف داده | `BlockingQueue` نه Latch |

## ۷. HB

`countDown` قبل از بازگشت `await` موفق، نوشته‌های قبل از countDown را برای awaitکننده منتشر می‌کند (طبق قرارداد j.u.c). پس Latch علاوه بر هماهنگی، انتشار حافظه هم هست.

## ۸. دام

- `await` بدون Timeout در Thread Pool محدود → اشباع.
- فراموش کردن `countDown` در `finally` → await ابدی.
- `CyclicBarrier` با تعداد party غلط (یکی کمتر) → خواب جمعی.
- Semaphore به‌عنوان قفل Recursion.

## ۹. جمع‌بندی

- Synchronizer یعنی هماهنگی گروهی، نه محافظت از Invariant شیء (آن کار Lock/Atomic است).
- Latch یک‌بار؛ Barrier چرخه‌ای؛ Semaphore ظرفیت.

---

**قبلی:** [۱۵. Safe Publication](15-safe-publication-immutability-and-dcl.md) · **بعدی:** [۱۷. Concurrent Collection](17-concurrent-collections-and-blocking-queues.md)
