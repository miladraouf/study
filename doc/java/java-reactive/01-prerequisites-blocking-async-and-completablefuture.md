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


# ۱. پیش‌نیازها: Blocking، Async و CompletableFuture

**هدف یادگیری:** قبل از ورود به Reactive Programming (برنامه‌نویسی واکنش‌گرا)، تفاوت اجرای هم‌زمان (Synchronous)، ناهم‌زمان (Asynchronous) و موازی (Parallel) را در Java بفهمید؛ هزینهٔ Blocking I/O (ورودی/خروجی مسدودکننده) و محدودیت مدل Thread-per-request (یک رشته به ازای هر درخواست) را بشناسید؛ و ببینید `CompletableFuture` چگونه پل می‌سازد و چرا به‌تنهایی «Reactive» نیست.

**پیش‌نیاز:** آشنایی با Java SE 8+ (lambda، `ExecutorService`)، مفهوم Thread (رشته) و I/O پایه در شبکه یا فایل.

**خروجی پایان فصل:** می‌توانید توضیح دهید چرا سرورهای پرترافیک I/O-bound به مدل blocking سنتی فشار می‌آورند؛ زنجیرهٔ `thenCompose` / `exceptionally` بنویسید؛ و سه شکاف اصلی CompletableFuture نسبت به Reactive Streams (جریان چندمقداری، Backpressure، قرارداد subscribe) را نام ببرید.

---

## ۱.۱ هم‌زمان، ناهم‌زمان و موازی — سه مدل ذهنی

| مفهوم | معنی عملی | مثال ذهنی |
|--------|-----------|-----------|
| **Synchronous (هم‌زمان)** | فراخوان‌کننده تا پایان کار منتظر می‌ماند | `Files.readAllBytes(path)` روی همان Thread |
| **Asynchronous (ناهم‌زمان)** | نتیجه بعداً (callback، Future) می‌رسد | `client.sendAsync(...)` |
| **Parallel (موازی)** | چند کار **هم‌زمان** روی چند هسته | `parallelStream()` روی CPU |

> **اشتباه رایج:** «Async = سریع‌تر» همیشه درست نیست. Async ارزشش وقتی است که Thread منتظر I/O نماند یا منابع را بهتر تقسیم کند؛ برای محاسبهٔ خالص CPU گاهی Parallel یا batch ساده کافی است.

```java
// Synchronous — Thread تا return بلاک است (در I/O شبکه)
String body = httpClient.send(request, HttpResponse.BodyHandlers.ofString()).body();

// Async — Thread فوراً آزاد می‌شود؛ ادامه در callback/Stage
CompletableFuture<HttpResponse<String>> future =
    httpClient.sendAsync(request, HttpResponse.BodyHandlers.ofString());
```

---

## ۱.۲ هزینهٔ Blocking I/O

وقتی Thread روی `read()` یا انتظار پاسخ HTTP **block** می‌شود:

- Thread از pool مصرف می‌شود اما **کاری انجام نمی‌دهد** (انتظار شبکه/دیسک).
- با هزاران اتصال هم‌زمان، pool تمام می‌شود یا حافظهٔ stack Threadها زیاد می‌شود.
- **Latency (تأخیر)** tail (صدک ۹۹) بدتر می‌شود چون درخواست‌ها در صف Thread می‌مانند.

مدل **Thread-per-request** در servlet کلاسیک ساده است اما برای concurrency بالای I/O مقیاس‌پذیری خطی ندارد: «۱۰٬۰۰۰ کاربر هم‌زمان» ≠ «۱۰٬۰۰۰ Thread».

---

## ۱.۳ CompletableFuture به‌عنوان پل

Java 8 `CompletableFuture<T>` را برای ترکیب کارهای async بدون callback hell عمیق معرفی کرد.

```java
CompletableFuture<User> loadUser(String id) {
    return CompletableFuture
        .supplyAsync(() -> userRepo.findById(id))
        .thenCompose(user ->
            billingClient.fetchBalance(user.getId())
                .thenApply(balance -> user.withBalance(balance)))
        .exceptionally(ex -> {
            log.warn("failed for {}", id, ex);
            return User.unknown(id);
        });
}
```

- **`thenCompose`:** وقتی مرحلهٔ بعد خودش `CompletableFuture` برمی‌گرداند (flatten؛ مثل `flatMap`).
- **`exceptionally`:** بازیابی یا مقدار جایگزین روی خطا (نه جایگزین کامل `onError` در stream).

**محدودیت‌های طراحی:**

- معمولاً **یک مقدار** (۰ یا ۱ نتیجه)، نه جریان ۰..N رویداد.
- **Backpressure (فشار معکوس)** ندارد: تولیدکننده نمی‌داند مصرف‌کننده چند item می‌خواهد.
- قرارداد **Publisher / Subscriber** و `Subscription.request(n)` در spec نیست.

---

## ۱.۴ چرا CompletableFuture به‌تنهایی Reactive نیست

Reactive Streams (و کتابخانه‌هایی مثل Reactor) این قرارداد را استاندارد می‌کنند:

1. **چند مقدار در زمان:** رویدادهای پیاپی + `onComplete` / `onError`.
2. **Backpressure:** مصرف‌کننده با `request(n)` سرعت را کنترل می‌کند؛ تولیدکننده بیش از demand push نمی‌کند.
3. **Lifecycle اشتراک:** `onSubscribe`، `cancel`، قوانین serial بودن سیگنال‌ها.

`CompletableFuture` برای «یک درخواست — یک پاسخ» یا زنجیرهٔ چند مرحله‌ای عالی است؛ برای **stream** داده (لاگ زنده، SSE، message bus، cursor DB) مدل ذهنی و API کافی نیست.

```java
// CF: یک نتیجه
CompletableFuture<List<Order>> once = orderService.allForUser(userId);

// Reactive: همان منبع می‌تواند item به item emit کند
// Flux<Order> stream = orderService.streamForUser(userId);
```

---

## ۱.۵ جمع‌بندی و مسیر بعد

| موضوع | CompletableFuture | Reactive (Streams) |
|--------|-------------------|---------------------|
| تعداد مقادیر | عمدتاً ۱ | ۰..N |
| کنترل سرعت مصرف | ضعیف / غیررسمی | `request(n)` |
| لغو استاندارد | `cancel(true)` روی Future | `Subscription.cancel()` |
| اکوسystem Spring WebFlux | کمتر | Reactor-first |

در فصل بعد جریان داده را به‌صورت **رویداد در طول زمان** مدل می‌کنیم — پایهٔ marble diagram و تفاوت با `List` و `Stream` JDK.

---

## ۱.۶ ExecutorService و مرز async

`CompletableFuture.supplyAsync` بدون `Executor` از **ForkJoinPool.commonPool()** استفاده می‌کند. برای I/O، pool مشترک CPU می‌تواند گلوگاه شود؛ در production معمولاً `Executor` جدا برای blocking I/O (bounded) تعریف می‌شود — در Reactive بعداً **`Schedulers.boundedElastic()`** نقش مشابه دارد.

```java
ExecutorService ioPool = Executors.newFixedThreadPool(32);
CompletableFuture.supplyAsync(() -> callRemote(), ioPool)
    .thenAccept(result -> cache.put(key, result));
```

**نکته:** async بودن Future لزوماً Thread را آزاد نمی‌کند اگر داخل `supplyAsync` هنوز socket blocking باشد؛ فقط کار را به Thread دیگر منتقل کرده‌اید.

---

## ۱.۷ آزمایش فکری: ۵۰۰۰ درخواست هم‌زمان

فرض کنید هر درخواست ۲۰۰ ms روی شبکه block کند:

- **۵۰۰۰ Thread** ≈ چند GB stack + context switch → سیستم‌عامل و GC تحت فشار.
- **۵۰۰۰ Future** روی pool ۶۴تایی → صف طولانی؛ latency median خوب اما tail بد.
- **Reactive** با event loop کوچک: Threadها منتظر socket نمی‌مانند؛ work روی completion callback schedule می‌شود (جزئیات در فصل‌های Netty/WebFlux).

این مقایسه «بهتر بودن مطلق» نیست — **اندازه pool و مدل blocking** تعیین می‌کند کجا breaking point است.

---

## ۱.۸ چک‌لیست قبل از فصل ۲

- [ ] تفاوت sync و async در یک خط HTTP توضیح می‌دهم.
- [ ] می‌دانم Thread-per-request روی I/O چرا scale نمی‌کند.
- [ ] `thenCompose` را از `thenApply` تشخیص می‌دهم.
- [ ] سه دلیل «CF ≠ Reactive Stream» را نام می‌برم.

---

[فهرست](00-README.md) | [بعدی →](02-mental-model-streams-over-time.md)
