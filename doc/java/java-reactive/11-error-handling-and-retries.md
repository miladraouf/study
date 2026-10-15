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


# ۱۱. Error Handling و Retry

**هدف یادگیری:** خطا را در Pipeline Reactive **صریح** مدیریت کنید؛ `onErrorReturn`، `onErrorResume`، `onErrorMap` و `doOnError` را در جای درست بگذارید؛ `retry`، `retryWhen` و backoff را بدون حلقهٔ بی‌پایان طراحی کنید؛ `timeout` را برای SLA به‌کار ببرید؛ و تفاوت **error** در برابر **empty** را حفظ کنید.

**پیش‌نیاز:** [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) — cancel و lifecycle؛ [فصل ۲](02-mental-model-streams-over-time.md) — `onError`.

**خروجی پایان فصل:** برای failure شبکه یا DB مسیر fallback می‌نویسید؛ retry فقط روی خطاهای موقت و با حداکثر تلاش؛ و خطا را بدون «بلعیدن» خاموش log و propagate می‌کنید.

---

## ۱۱.۱ خطا در Reactive Streams

یک `Throwable` روی `onError` جریان را **تمام** می‌کند مگر Operator بازیابی interven کند. Subscriber باید error را handle کند یا propagate کند.

```java
Flux.just(1, 2, 0, 4)
    .map(i -> 10 / i)
    .subscribe(
        System.out::println,
        err -> System.err.println("failed: " + err)
    );
```

---

## ۱۱.۲ `onErrorReturn` — مقدار ثابت به‌جای خطا

```java
Mono<String> mono = webClient.get()
    .uri("/profile")
    .retrieve()
    .bodyToMono(String.class)
    .onErrorReturn("{\"guest\":true}");
```

| مناسب | نامناسب |
|--------|---------|
| fallback UI ساده | پنهان کردن خطای امنیتی |
| default config | جایگزین audit log |

---

## ۱۱.۳ `onErrorResume` — Publisher جایگزین

```java
Mono<User> user = repository.findById(id)
    .onErrorResume(NotFoundException.class, e -> Mono.empty())
    .onErrorResume(e -> fallbackCache.get(id));
```

- **`onErrorReturn`:** یک value.
- **`onErrorResume`:** کل **بقیهٔ sequence** از منبع دیگر (ممکن است `Flux` طولانی).

> **دام:** `onErrorResume(e -> Mono.empty())` همهٔ خطاها را به «موفق خالی» تبدیل می‌کند — monitoring از بین می‌رود.

---

## ۱۱.۴ `onErrorMap` — تبدیل نوع خطا

```java
.flatMap(id -> client.fetch(id))
.onErrorMap(IOException.class, e -> new ServiceUnavailableException("upstream", e));
```

برای لایهٔ API: exception دامنه‌ای به‌جای stack داخلی.

---

## ۱۱.۵ `doOnError` — side effect بدون بلعیدن

```java
.doOnError(e -> log.warn("pipeline failed", e))
.onErrorResume(...)
```

`doOnError` خطا را ** propagate** می‌کند؛ فقط observe. برای metric و log قبل از resume.

هم‌خانواده: `doOnNext`، `doOnComplete`، `doFinally` (signalType شامل cancel).

---

## ۱۱.۶ `retry` — subscribe مجدد ساده

```java
Mono<String> call = unstableService.call()
    .retry(3); // حداکثر ۳ بار resubscribe کل chain
```

| نکته | توضیح |
|------|--------|
| Resubscribe | Cold source از **اول** دوباره اجرا می‌شود |
| Idempotency | POST بدون idempotency key → خطر duplicate |
| همهٔ خطاها | پیش‌فرض همه `Throwable` — محدود کنید |

```java
.retry(3, e -> e instanceof IOException)
```

---

## ۱۱.۷ `retryWhen` و backoff

```java
Retry backoff = Retry.backoff(5, Duration.ofMillis(200))
    .maxBackoff(Duration.ofSeconds(5))
    .filter(e -> e instanceof WebClientResponseException w
        && w.getStatusCode().is5xxServerError());

Mono<Result> result = service.invoke()
    .retryWhen(backoff);
```

`Retry` (Reactor 3.4+) jitter و max attempts دارد:

```java
Retry.fixedDelay(3, Duration.ofSeconds(1))
    .doBeforeRetry(sig -> log.info("retry #{}", sig.totalRetries()))
```

> **دام:** `retryWhen` بی‌نهایت روی خطای دائمی → CPU و log storm؛ همیشه `maxAttempts` یا filter.

---

## ۱۱.۸ `timeout`

```java
Mono<Data> data = source
    .timeout(Duration.ofSeconds(2))
    .onErrorResume(TimeoutException.class, e -> Mono.just(Data.cached()));
```

`timeout` معمولاً `TimeoutException` (یا `ReactiveException` wrap) می‌فرستد. برای هر item در `Flux`:

```java
Flux.eventStream()
    .timeout(Duration.ofMillis(500)) // gap بین onNext
```

---

## ۱۱.۹ Error در برابر Empty

| سیگنال | معنی برای consumer |
|--------|---------------------|
| `onComplete` بدون item | «نتیجه‌ای نبود» — `Mono.empty()` |
| `onError` | شکست — باید handle شود |
| `onErrorReturn` / resume | شکست تبدیل به success مصنوعی |

```java
// 404 → empty (موفق بدون داده)
.onErrorResume(WebClientResponseException.NotFound.class, e -> Mono.empty())

// 500 → error (شکست واقعی)
.onErrorMap(WebClientResponseException.InternalServerError.class, ...)
```

API طراحی: آیا «نداشتن» با «خرابی» یکی است؟

---

## ۱۱.۱۰ خطا را خاموش نبلعید

**Anti-pattern:**

```java
.onErrorResume(e -> Mono.empty()) // بدون log
```

**بهتر:**

```java
.doOnError(e -> meter.increment("errors"))
.onErrorResume(this::safeFallback)
```

یا `onErrorContinue` (Reactor 3.3+) برای **ادامهٔ Flux** بعد از خطای روی یک item (استفادهٔ محدود — state سخت می‌شود):

```java
Flux.fromIterable(ids)
    .flatMap(this::load)
    .onErrorContinue((err, badId) -> log.warn("skip {}", badId))
```

---

## ۱۱.۱۱ جدول انتخاب سریع

| هدف | Operator |
|-----|----------|
| default value | `onErrorReturn` |
| منبع جایگزین | `onErrorResume` |
| exception تمیز | `onErrorMap` |
| log/metric | `doOnError` |
| شبکهٔ موقت | `retry` / `Retry.backoff` |
| SLA زمانی | `timeout` |

---

## ۱۱.۱۲ جمع‌بندی

در Reactive، خطا **first-class** است؛ retry یعنی **اشتراک مجدد** نه فقط loop؛ error و empty قرارداد متفاوتی به consumer می‌دهند — قاطی نکنید.

---

[← قبلی](10-subscription-cold-hot-and-cancellation.md) | [فهرست](00-README.md) | [بعدی →](12-everyday-pitfalls.md)
