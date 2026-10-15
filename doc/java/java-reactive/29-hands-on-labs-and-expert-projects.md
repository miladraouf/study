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


# ۲۹. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** با پنج تمرین پیشرونده Pipeline، HTTP، API، BlockHound و طراحی سرویس، مهارت‌های فصل‌های ۷–۲۸ را **دست‌به‌کیبورد** تثبیت کنید؛ هر آزمایش **معیار پذیرش** (Acceptance Criteria) شفاف دارد.

**پیش‌نیاز:** [فصل ۱۷](17-testing-with-stepverifier.md) — StepVerifier؛ [فصل ۲۰](20-webclient-outbound-http.md) — WebClient؛ [فصل ۱۹](19-spring-webflux-nonblocking-request.md) — WebFlux؛ [فصل ۱۶](16-sinks-and-multicast.md) — Sink؛ [فصل ۲۸](28-performance-and-resource-tuning.md) — منابع.

**خروجی پایان فصل:** پنج artifact قابل اجرا/تحویل؛ آمادگی برای code review production-style روی سرویس notification.

---

## ۲۹.۰ آماده‌سازی محیط

```xml
<dependencies>
  <dependency>
    <groupId>io.projectreactor</groupId>
    <artifactId>reactor-core</artifactId>
  </dependency>
  <dependency>
    <groupId>io.projectreactor</groupId>
    <artifactId>reactor-test</artifactId>
    <scope>test</scope>
  </dependency>
  <dependency>
    <groupId>io.projectreactor.tools</groupId>
    <artifactId>blockhound</artifactId>
    <version>1.0.10.RELEASE</version>
    <scope>test</scope>
  </dependency>
  <!-- Lab 3–5: spring-boot-starter-webflux -->
</dependencies>
```

JDK 17+؛ برای Lab 5 یک `docker-compose` اختیاری (Redis/Kafka mock).

---

## Lab 1 — Pipeline `Flux` + StepVerifier

### سناریو

جریان سفارش: `orderId` → enrich با tax → فقط `status=OPEN` → حداکثر ۱۰۰ رکورد.

### کارها

1. `Flux<Order>` از `Flux.fromIterable` یا fake repository بسازید.
2. `map` برای محاسبهٔ `totalWithTax`؛ `filter` برای OPEN؛ `take(100)`.
3. خطای عمدی در یک `orderId` — با `onErrorContinue` یا `handle` skip کنید و ادامه دهید.
4. تست با `StepVerifier`: ترتیب، تعداد، و یک مورد skip شده.

### نمونهٔ اسکلت

```java
Flux<Order> pipeline = orders
    .map(o -> o.withTax(rateFor(o.getRegion())))
    .filter(o -> o.getStatus() == Status.OPEN)
    .handle((o, sink) -> {
        if (o.getId().equals("bad")) {
            sink.complete(); // skip
            return;
        }
        sink.next(o);
    })
    .take(100);

StepVerifier.create(pipeline)
    .expectNextCount(99)
    .verifyComplete();
```

### معیار پذیرش

- [ ] حداقل سه تست StepVerifier (happy path، empty، skip/error policy)
- [ ] هیچ `block()` در production code
- [ ] README یک پارagraph رفتار backpressure (`take` به‌عنوان limit)

---

## Lab 2 — WebClient fan-out با Timeout و Retry

### سناریو

برای `customerId` سه سرویس mock: profile، orders، loyalty — نتیجه با `zip`.

### کارها

1. `WebClient` با `baseUrl` به WireMock یا MockWebServer.
2. هر call `timeout(500ms)`؛ یک سرویس 30% fail → `retryWhen(Retry.backoff(3, 100ms))` فقط برای 503.
3. `Mono.zip`؛ اگر یک leg بعد از retry fail شد → `onErrorResume` با partial DTO.
4. تست integration با MockWebServer.

### معیار پذیرش

- [ ] سه call موازی (نه sequential block)
- [ ] retry فقط روی idempotent GET و کد مشخص
- [ ] تست: همه success؛ یک leg fail → partial؛ همه fail → error یا fallback document شده
- [ ] metric/log با `customerId` (بدون PII حساس)

---

## Lab 3 — WebFlux API + Sink broadcast

### سناریو

`POST /events` رویداد را بپذیرد؛ `GET /events/stream` (SSE) همان رویدادها را به همهٔ subscriberهای متصل broadcast کند.

### کارها

1. `Sinks.Many<Event>` با `multicast().onBackpressureBuffer(1000, DROP_OLDEST)`.
2. Controller POST → `tryEmitNext`؛ stream → `sink.asFlux()`.
3. shutdown hook → complete sink.
4. تست WebTestClient: دو subscriber همزمان هر دو event را ببینند.

### معیار پذیرش

- [ ] `TEXT_EVENT_STREAM` یا `APPLICATION_NDJSON`
- [ ] overflow policy document شده
- [ ] disconnect client → cancel subscription (log cancel)
- [ ] تست WebTestClient حداقل ۲ subscriber

---

## Lab 4 — BlockHound: شکار Blocking

### سناریو

یک `Mono` اشتباه `Thread.sleep` روی `Schedulers.parallel()` دارد؛ یک مسیر درست روی `boundedElastic`.

### کارها

```java
@BeforeAll
static void enableBlockHound() {
    BlockHound.install();
}

@Test
void blockingOnParallelFails() {
    StepVerifier.create(
        Mono.fromCallable(() -> { Thread.sleep(10); return "x"; })
            .subscribeOn(Schedulers.parallel())
    ).expectErrorMatches(e -> e.getMessage().contains("Blocking"));
}

@Test
void blockingOnElasticOk() {
    StepVerifier.create(
        Mono.fromCallable(() -> { Thread.sleep(10); return "x"; })
            .subscribeOn(Schedulers.boundedElastic())
    ).expectNext("x").verifyComplete();
}
```

### معیار پذیرش

- [ ] BlockHound در `@BeforeAll` test فعال
- [ ] حداقل یک تست fail برای parallel و یک pass برای elastic
- [ ] در README توضیح: چرا Netty event loop باید clean بماند

---

## Lab 5 — Mini Project: Reactive Notification Service (طراحی + پیاده‌سازی جزئی)

### توضیح

سرویس **Notification** (اعلان) رویداد `OrderPlaced` را consume می‌کند؛ channelهای email/sms/push را **parallel** با concurrency محدود صدا می‌زند؛ idempotency با `eventId`؛ dead-letter برای شکست دائمی.

### معماری پیشنهادی

```text
Kafka/Rabbit (Flux) ──► dedupe (eventId) ──► flatMap(notify, 8)
                              │                      │
                              ▼                      ▼
                         metrics              WebClient adapters
```

### تحویل‌ها

1. **ADR کوتاه** (۱ صفحه): Hexagonal ports، failure domain، backpressure (prefetch consumer).
2. **ماژول Java:** consumer fake (`Flux.interval` + sample event)؛ `NotificationService`؛ adapter mock.
3. **Resilience:** timeout 2s per channel؛ circuit breaker روی یک adapter.
4. **Observability:** Micrometer counter `notifications.sent` / `failed`.

### معیار پذیرش

- [ ] Port `NotificationSender` با `Mono<Void>`؛ حداقل دو adapter
- [ ] idempotency: همان `eventId` دوباره → no duplicate side effect (test)
- [ ] `flatMap` concurrency صریح (مثلاً 8)؛ نه unbounded
- [ ] cancel: dispose consumer در `@PreDestroy` یا test `@AfterEach`
- [ ] چک‌لیست فصل ۳۰ (code review) پر شده در `REVIEW.md`

---

## ۲۹.۶ ترتیب پیشنهادی و زمان

| Lab | سطح | زمان تقریبی |
|-----|------|-------------|
| 1 | Foundations+ | 2–3 h |
| 2 | Intermediate | 3–4 h |
| 3 | WebFlux | 3–4 h |
| 4 | Quality | 1 h |
| 5 | Expert | 8–12 h |

---

## ۲۹.۷ جمع‌بندی

این فصل پل بین تئوری و production است. Labs 1–4 مهارت atomic را می‌سنجند؛ Lab 5 integrator است. معیار پذیرش را قبل از شروع بخوانید — همان معیار دفاع پروژه است.

---

[← قبلی](28-performance-and-resource-tuning.md) | [فهرست](00-README.md) | [بعدی →](30-reference-glossary-and-checklists.md)
