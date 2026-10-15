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

# ۲۰. `CompletableFuture` برای هماهنگی چند کار

**هدف یادگیری:** چند کار ناهمگام را بدون Callback جهنمی به هم وصل کنید و Executor را عمدی انتخاب کنید.

**پیش‌نیاز:** [فصل ۱۳](13-executorservice-submitting-tasks.md) و [۱۹](19-interruption-cancellation-and-timeouts.md)

**خروجی پایان فصل:** `supplyAsync`، `thenCompose`، `allOf` و خطا با `exceptionally` را می‌نویسید و می‌دانید `get` روی `commonPool` چه خطری دارد.

> Exception در CF: [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md).

---

## ۱. Future در برابر CompletableFuture

`Future` کلاسیک: Submit کن، بعد `get` مسدود. ترکیب دو Future سخت است.

`CompletableFuture<T>` هم Promise است هم CompletionStage: می‌توانید مرحله بچسبانید، دستی `complete` کنید، چندتا را join کنید.

## ۲. شروع کار

```java
ExecutorService pool = ...;

CompletableFuture<User> user =
    CompletableFuture.supplyAsync(() -> loadUser(id), pool);

CompletableFuture<List<Order>> orders =
    CompletableFuture.supplyAsync(() -> loadOrders(id), pool);
```

**همیشه Executor صریح** بدهید مگر دلیل داشته باشید. پیش‌فرض `ForkJoinPool.commonPool()` است؛ در کانتینر با Parallelism کم، و برای Blocking I/O اشباع می‌شود — [فصل ۲۴](24-thread-pool-internals-rejection-and-forkjoin.md).

## ۳. زنجیره: `thenApply` در برابر `thenCompose`

- `thenApply(f)`: T → U همگام (مثل map).
- `thenCompose(f)`: T → `CompletionStage<U>` (مثل flatMap) وقتی مرحلهٔ بعد خودش Async است.

```java
CompletableFuture<Profile> p = user.thenCompose(u -> loadProfile(u, pool));
```

`thenApplyAsync` مرحله را روی Executor جدا می‌اندازد؛ بدون Async ممکن است روی Threadای که `complete` کرده اجرا شود.

## ۴. ترکیب چند کار

```java
CompletableFuture<Void> both = CompletableFuture.allOf(user, orders);

CompletableFuture<View> view = both.thenApply(v ->
    new View(user.join(), orders.join()));
```

`join()` اینجا بعد از `allOf` مسدود نمی‌ماند (اگر در همان مرحله و کامل‌شده). `anyOf` اولی که تمام شود — نوع نتیجه `Object` است.

برای AND منطقی با مقدار: `user.thenCombine(orders, View::new)`.

## ۵. خطا

خطا در مرحله، زنجیره را complete exceptionally می‌کند مگر:

```java
cf.exceptionally(ex -> fallback);
cf.handle((val, ex) -> ex == null ? val : fallback);
cf.whenComplete((val, ex) -> log(ex));
```

`get()` خطا را در `ExecutionException` می‌پیچد؛ `join()` در `CompletionException`. Cause را باز کنید.

## ۶. Timeout و لغو

```java
cf.orTimeout(2, TimeUnit.SECONDS);           // Java 9+
cf.completeOnTimeout(fallback, 2, SECONDS);
```

Timeout CF را کامل می‌کند؛ کارگر زیرین را خودکار interrupt نمی‌کند مگر خودتان `cancel` و Task همکار طراحی کنید.

## ۷. دام‌ها

- Blocking داخل `thenApply` روی commonPool.
- `get()` در Thread Request در حالی که کار هم باید از همان Pool محدود بیاید.
- فراموش کردن Executor → رفتار متفاوت در تست (چند Core) و Production (یک Core در کانتینر).
- ایجاد هزاران CF برای کار CPU خرد بدون batch.

## ۸. کی CF، کی صف + Worker؟

- چند I/O مستقل که بعد Combine می‌شوند → CF مناسب است.
- جریان مداوم کار → `BlockingQueue` + Worker پایدار ساده‌تر و قابل‌کنترل‌تر است.
- جاوا ۲۱: گاهی Virtual Thread + کد همگام خواناتر از CF است — [فصل ۲۵](25-virtual-threads-pinning-structured-concurrency.md).

## ۹. جمع‌بندی

- CF ابزار هماهنگی است، نه جایگزین فکر کردن به Thread Pool.
- Compose برای Async تو در تو؛ Combine/allOf برای موازی.
- خطا و Timeout را بخشی از قرارداد API بگذارید.

---

**قبلی:** [۱۹. Interrupt](19-interruption-cancellation-and-timeouts.md) · **بعدی:** [۲۱. داخلی Monitor](21-monitor-internals-mark-word-and-inflation.md)
