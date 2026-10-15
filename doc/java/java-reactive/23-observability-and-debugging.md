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


# ۲۳. Observability (مشاهده‌پذیری) و debugging (عیب‌یابی)

**هدف یادگیری:** `log()`، `checkpoint()` و هزینهٔ `Hooks.onOperatorDebug`؛ متریک Micrometer برای Reactor؛ tracing و baggage در Context؛ BlockHound برای تشخیص block روی non-blocking Thread؛ خواندن stack trace خطاهای pipeline.

**پیش‌نیاز:** [فصل ۲۲](22-resilience-timeout-retry-circuit-breaker.md)؛ [فصل ۱۸](18-context-propagation.md) — Context.

**خروجی پایان فصل:** pipeline production را با log/metric/trace قابل فهم می‌کنید و در dev stack trace «Assembly trace» Reactor را تفسیر می‌کنید.

---

## ۲۳.۱ `log()` — سیگنال‌ها در log

```java
return userRepository.findById(id)
    .log("user-by-id", Level.FINE)
    .map(UserMapper::toDto);
```

خروجی شامل `onSubscribe`، `request`، `onNext`، `onComplete` / `onError` است — برای فهم backpressure مفید.

| سطح | کاربرد |
|------|--------|
| DEBUG/FINE | dev |
| INFO | production معمولاً زیاد است |

---

## ۲۳.۲ `checkpoint()` — برچسب در stack

```java
return flux
    .map(this::transform)
    .checkpoint("after-transform", true)
    .flatMap(this::loadRemote);
```

پارامتر دوم `true` = **lightweight** — Assembly trace کوتاه‌تر. در خطا، Reactor snapshot موقعیت را نشان می‌دهد.

```java
.onErrorMap(e -> new DomainException("failed after transform", e))
// پیام checkpoint در suppressed exceptions
```

---

## ۲۳.۳ `Hooks.onOperatorDebug()` — هزینه

```java
// فقط development — هرگز default در production
Hooks.onOperatorDebug();
```

- هر Operator wrapper اضافه می‌کند → **CPU و memory** بالا.
- stack trace کامل «کجا subscribe شده» — عالی برای باگ‌های «خطا دور از منبع».

```java
Hooks.resetOnOperatorDebug(); // خاموش
```

Spring Boot: `spring.reactor.debug-agent.enabled` (در نسخه‌های پشتیبان) — با احتیاط.

---

## ۲۳.۴ Micrometer و Reactor

`Metrics` از `reactor-core`:

```java
return flux
    .name("orders.stream")
    .tag("region", "eu")
    .metrics();
```

متریک‌های رایج: latency، throughput، error rate per sequence.

Spring Boot Actuator + Micrometer registry → Prometheus/Grafana.

```java
// Timer روی سرویس
@Timed(value = "user.fetch", extraTags = {"op", "byId"})
public Mono<User> findById(UUID id) { ... }
```

---

## ۲۳.۵ Tracing و baggage

OpenTelemetry / Micrometer Tracing:

- Span (بازه) روی WebFlux filter شروع می‌شود.
- `WebClient` exchange filter span child می‌سازد.
- **Baggage** (بار همراه trace) برای propagate tenant در Context:

```java
.contextWrite(ctx -> ctx.put("tenantId", tenant))
```

هم‌ترازی با [فصل ۱۸](18-context-propagation.md) — traceId در MDC از طریق context propagation.

---

## ۲۳.۶ BlockHound

کتابخانهٔ تشخیص block روی Threadهای ممنوع:

```java
BlockHound.install();
```

```java
Mono.fromCallable(() -> jdbcTemplate.query(...)) // بدون subscribeOn
    .subscribe();
// BlockHoundException: Blocking call on thread parallel-1
```

در CI یا local dev برای catch regression (پسرفت) blocking.

---

## ۲۳.۷ خواندن stack trace Reactive

نمونهٔ خطا:

```text
java.lang.IllegalStateException: boom
  at com.app.Service.transform
  ...
  Suppressed: reactor.core.publisher.FluxMap$MapSubscriber.onNext
  Assembly trace:
    reactor.core.publisher.Flux.map ⇢ at com.app.Service.pipeline(Service.java:42)
    reactor.core.publisher.Mono.flatMap ⇢ at com.app.Service.pipeline(Service.java:45)
```

| بخش | معنی |
|-----|------|
| بالای stack | محل throw واقعی |
| Assembly trace | زنجیره Operator Reactor |
| `checkpoint` message | برچسب شما |

**بدون** debug hook، فقط آخرین Operator دیده می‌شود — `checkpoint` ارزان‌تر از global debug.

---

## ۲۳.۸ الگوی debug عملی

1. reproduce با `StepVerifier` یا integration test.
2. یک `checkpoint` نزدیک محل مشکوک.
3. `log()` موقت روی segment.
4. اگر assembly مبهم است → dev کوتاه با `onOperatorDebug`.
5. production → metrics + trace؛ نه verbose log کل stream.

---

## ۲۳.۹ جمع‌بندی

| ابزار | محیط | هزینه |
|--------|------|--------|
| `log()` | dev/stage | متوسط |
| `checkpoint` | همه | کم |
| `onOperatorDebug` | dev فقط | بالا |
| BlockHound | test/dev | hook JVM |
| Micrometer/Tracing | prod | پیکربندی‌شده |

---

[← قبلی](22-resilience-timeout-retry-circuit-breaker.md) | [فهرست](00-README.md) | [بعدی →](24-virtual-threads-vs-reactive.md)
