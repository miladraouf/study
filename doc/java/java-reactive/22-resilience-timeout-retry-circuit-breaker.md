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


# ۲۲. Resilience — timeout، retry، circuit breaker

**هدف یادگیری:** Operator `timeout` در Reactor؛ `retryWhen` با فیلتر خطا؛ آداپترهای Resilience4j برای `Mono` / `Flux`؛ bulkhead (جداسازی بار)؛ idempotency (تکرارپذیری)؛ و fallback با `onErrorResume`.

**پیش‌نیاز:** [فصل ۲۱](21-reactive-data-r2dbc-and-messaging.md) — I/O outbound؛ [فصل ۲۰](20-webclient-outbound-http.md) — WebClient.

**خروجی پایان فصل:** برای فراخوانی downstream شکننده، سیاست timeout + retry محدود + circuit breaker + پاسخ degrade (تنزل) طراحی می‌کنید.

---

## ۲۲.۱ `timeout` — مهلت روی Publisher

```java
return webClient.get().uri("/api/x").retrieve()
    .bodyToMono(Data.class)
    .timeout(Duration.ofSeconds(3));
```

با fallback timer:

```java
.timeout(Duration.ofSeconds(3), Mono.just(Data.cachedDefault()))
```

| رفتار | توضیح |
|--------|--------|
| بدون item در مهلت | `TimeoutException` |
| با alternate `Mono` | آن Publisher جایگزین می‌شود |

در Virtual time تست: [فصل ۱۷](17-testing-with-stepverifier.md).

---

## ۲۲.۲ `retry` و `retryWhen`

`retry(n)` ساده برای خطاهای transient (گذرا):

```java
return callRemote()
    .retry(3);
```

`retryWhen` کنترل دقیق — backoff، jitter، فیلتر:

```java
return callRemote()
    .retryWhen(Retry.backoff(5, Duration.ofMillis(100))
        .maxBackoff(Duration.ofSeconds(2))
        .filter(ex -> ex instanceof WebClientRequestException
            || ex instanceof TimeoutException)
        .onRetryExhaustedThrow((spec, signal) -> signal.failure()));
```

> **دام:** retry روی **همه** خطاها شامل 400/404 → بار اضافه و دادهٔ خراب.

---

## ۲۲.۳ Idempotency (تکرارپذیری)

| عملیات | retry امن؟ |
|--------|------------|
| GET، PUT با id ثابت | معمولاً بله |
| POST ایجاد منبع | خیر — مگر idempotency key |
| پرداخت | فقط با کلید یکتا سمت سرور |

```java
return paymentClient.charge(request.withIdempotencyKey(key))
    .retryWhen(Retry.max(2).filter(this::isSafeToRetry));
```

بدون idempotency، retry ممکن است duplicate (تکراری) ایجاد کند.

---

## ۲۲.۴ Resilience4j — نمای کلی

```xml
<dependency>
  <groupId>io.github.resilience4j</groupId>
  <artifactId>resilience4j-reactor</artifactId>
</dependency>
```

Beanها: `CircuitBreakerRegistry`، `RetryRegistry`، `TimeLimiter`، `Bulkhead`.

**Circuit Breaker (قطع‌کننده مدار):**

```java
CircuitBreaker cb = circuitBreakerRegistry.circuitBreaker("payments");

return webClient.post()...
    .bodyToMono(PaymentResult.class)
    .transform(CircuitBreakerOperator.of(cb));
```

حالت‌ها: CLOSED → OPEN (خطا زیاد) → HALF_OPEN (آزمایش).

**Retry:**

```java
.transform(RetryOperator.of(retry));
```

**TimeLimiter** (با Scheduler):

```java
.transform(TimeLimiterOperator.of(timeLimiter));
```

ترکیب با `andThen` روی registry یا decorator دستی.

---

## ۲۲.۵ Bulkhead — محدودیت هم‌زمانی

جلوگیری از اشغال همهٔ Thread/connection توسط یک سرویس:

```java
Bulkhead bulkhead = Bulkhead.of("inventory",
    BulkheadConfig.custom().maxConcurrentCalls(25).build());

return inventoryClient.fetch(sku)
    .transform(BulkheadOperator.of(bulkhead));
```

معادل Reactor: `flatMap` با concurrency پایین — bulkhead سیاست cross-cutting در سطح سرویس است.

---

## ۲۲.۶ Fallback با `onErrorResume`

```java
return primaryService.getRecommendations(userId)
    .timeout(Duration.ofSeconds(2))
    .onErrorResume(TimeoutException.class,
        e -> cachedRecommendations(userId))
    .onErrorResume(CallNotPermittedException.class, // circuit open
        e -> Flux.just(Recommendation.fallbackBanner()));
```

| Operator | کاربرد |
|----------|--------|
| `onErrorReturn` | مقدار ثابت |
| `onErrorResume` | Publisher جایگزین |
| `onErrorMap` | wrap exception |

ترتیب مهم است — اول خطاهای خاص، بعد عمومی.

---

## ۲۲.۷ ترتیب پیشنهادی decorator

```text
request → timeout → circuitBreaker → bulkhead → retry → call
                ↓ onErrorResume (fallback)
```

Retry **بعد** از circuit breaker که در حالت OPEN بی‌فایده retry نشود.

---

## ۲۲.۸ Observability

Circuit breaker events → Micrometer؛ metric `resilience4j.circuitbreaker.state` برای alert.

---

## ۲۲.۹ جمع‌بندی

- timeout همیشه برای outbound.
- retry فیلترشده + idempotency.
- Resilience4j با `transform` روی `Mono`/`Flux`.
- fallback تجربهٔ کاربر را از hard fail نجات می‌دهد.

---

[← قبلی](21-reactive-data-r2dbc-and-messaging.md) | [فهرست](00-README.md) | [بعدی →](23-observability-and-debugging.md)
