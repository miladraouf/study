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

# ۱۸. `CompletableFuture` روزمره

**هدف یادگیری:** زنجیرهٔ Async بدون بلوکه کردن بی‌مورد Worker بنویسید، Executor را صریح بدهید، و خطا و Timeout را در Pipeline گم نکنید.

**پیش‌نیاز:** [فصل ۱۳](13-callable-future-timeout-and-cancellation.md)؛ Lambda: [java-functional](../java-functional/00-README.md)

**خروجی پایان فصل:** دو سرویس را با `thenCombine` موازی می‌کنید؛ `exceptionally`/`handle` می‌گذارید؛ و می‌دانید `get()` روی Request Thread آخرین راه است نه اول.

---

## ۱۸.۱ چرا فراتر از `Future`؟

`Future.get()` Thread را می‌خواباند. `CompletableFuture` هم `Future` است هم CompletionStage: «وقتی تمام شد، این تابع را اجرا کن».

```java
CompletableFuture<String> f = CompletableFuture.supplyAsync(() -> fetch(), ioPool);
```

بدون Executor، `supplyAsync` روی `ForkJoinPool.commonPool()` می‌رود — برای Blocking I/O در سرور اغلب **غلط** است (Pool مشترک کوچک را خفه می‌کند). همیشه Pool مناسب پاس دهید.

## ۱۸.۲ ساخت و تکمیل

| روش | نقش |
|------|------|
| `supplyAsync` / `runAsync` | شروع کار |
| `completedFuture(v)` | از قبل آماده |
| `new CompletableFuture<>()` سپس `complete` / `completeExceptionally` | پل با Callback قدیمی |
| `orTimeout` / `completeOnTimeout` (Java 9+) | Deadline داخل خود CF |

هرگز یک CF را از دو جای بی‌هماهنگی `complete` نکنید مگر `complete` اول برنده شود (بقیه false برمی‌گردانند).

## ۱۸.۳ زنجیره: `thenApply`، `thenCompose`، `thenAccept`

- `thenApply`: نگاشت مقدار (`Function<T,R>`).
- `thenCompose`: صاف کردن `CompletionStage` تودرتو (مثل `flatMap`) — وقتی مرحلهٔ بعد خودش Async است.
- `thenAccept` / `thenRun`: Side Effect، بدون مقدار خروجی.

```java
CompletableFuture<Profile> profile =
        userIdAsync(req)
                .thenCompose(id -> loadUser(id, ioPool))
                .thenApply(User::toProfile);
```

اگر `loadUser` خودش CF برمی‌گرداند، `thenApply` به `CF<CF<User>>` می‌رسید؛ `thenCompose` درست است.

پسوند `Async` (`thenApplyAsync`) اجرا را به Executor می‌سپارد؛ بدون آن ممکن است روی Thread تکمیل‌کنندهٔ قبلی اجرا شود (گاهی Threadای که `complete` کرده). برای I/O بعدی، Async + Pool صریح.

## ۱۸.۴ ترکیب چند کار

```java
CompletableFuture<Price> price = fetchPrice(id, ioPool);
CompletableFuture<Stock> stock = fetchStock(id, ioPool);

CompletableFuture<View> view = price.thenCombine(stock, View::of);
```

`allOf` برای «همه تمام شوند» (نتیجه `Void`؛ خودتان `join` روی هر کدام). `anyOf` برای اولی که برسد (نوع `Object`؛ Cast با احتیاط).

موازی‌سازی واقعی فقط اگر هر شاخه Async روی Pool/VT جدا شروع شود؛ دو `thenApply` پشت‌سرهم Sequentialاند.

## ۱۸.۵ خطا

خطا Pipeline را skip می‌کند تا یک بازیابی:

```java
.fetch()
.exceptionally(ex -> fallback())
.handle((ok, ex) -> ex == null ? ok : fallback(ex));
```

`whenComplete` برای لاگ بدون تغییر نتیجه. اگر در `thenApply` پرتاب کنید، CF exceptionally complete می‌شود.

Checked Exception داخل Lambda باید Wrap شود. مجموعهٔ [exceptions — فصل ۱۵](../exceptions/15-exceptions-in-threads-async-completablefuture.md).

## ۱۸.۶ بلوکه کردن: `join` در برابر `get`

`join()` مثل `get` است ولی Unchecked می‌پیچد (`CompletionException`). هر دو Thread جاری را می‌خوابانند. در Callback داخل commonPool، `join` روی کار دیگری از همان Pool → خطر اشباع.

الگوی بهتر در وب سنتی: زنجیره را تا لایهٔ Adapter ببرید و یک‌بار در مرز (با Timeout) منتظر بمانید؛ یا از ابتدا Virtual Thread و کد ترتیبی (فصل ۲۳).

## ۱۸.۷ لغو

`cancel(true)` روی CF ممکن است کارهای `supplyAsync` را interrupt نکند اگر پیاده‌سازی روی آن Worker وصل نباشد. Timeout با `orTimeout` + قطع منبع (HTTP client cancel) را صریح طراحی کنید. CF جادوی لغو سراسری نیست.

## ۱۸.۸ دام‌های روزمره

- فراموش کردن Executor → commonPool + Blocking I/O.
- `thenApply(x -> otherCf)` به‌جای `thenCompose`.
- `get()` در حلقهٔ داغ Servlet Thread.
- بلعیدن خطا بدون `exceptionally`؛ `join` در انتها با غافلگیری.
- شروع نوبتی دو CF که فکر می‌کردید موازی‌اند.

## ۱۸.۹ جمع‌بندی

CF برای ترکیب Async و خطا است، نه برای مخفی کردن Pool. Executor صریح، `thenCompose` برای تودرتو، `thenCombine`/`allOf` برای موازی، Timeout اجباری. اگر کد ترتیبی روی Virtual Thread ساده‌تر است، به زور CF ننویسید.

---

**قبلی:** [۱۷. Atomic](17-atomics-cas-and-lock-free-basics.md) · **بعدی:** [۱۹. Java Memory Model](19-java-memory-model-and-happens-before.md)
