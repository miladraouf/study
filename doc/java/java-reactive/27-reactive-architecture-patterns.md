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


# ۲۷. الگوهای معماری Reactive

**هدف یادگیری:** **Hexagonal Architecture** (معماری شش‌ضلعی) را با **Port** (درگاه) / **Adapter** (آداپتر) Reactive پیاده کنید؛ تفاوت **Saga** (ساگا) **Orchestration** (ارکستراسیون) و **Choreography** (هم‌آهنگی رویدادمحور) را در سیستم واکنشی بدانید؛ **CQRS** (جداسازی Command/Query) با **Read Model** (مدل خواند) streaming بسازید؛ در **API Gateway** (درگاه API) با `zip` تجمیع کنید؛ **Backpressure** را از مرز سرویس عبور دهید؛ و **Failure Domain** (دامنهٔ شکست) را طراحی کنید.

**پیش‌نیاز:** [فصل ۱۹](19-spring-webflux-nonblocking-request.md) — WebFlux؛ [فصل ۲۰](20-webclient-outbound-http.md) — WebClient؛ [فصل ۱۵](15-combining-and-splitting-streams.md) — `zip` / `merge`؛ [فصل ۲۲](22-resilience-timeout-retry-circuit-breaker.md) — Resilience؛ [فصل ۱۳](13-backpressure-strategies.md) — Backpressure.

**خروجی پایان فصل:** یک سرویس Reactive را در لایهٔ دامنه از Netty جدا می‌کنید؛ جریان رویداد برای CQRS و notification طراحی می‌کنید؛ aggregation چند سرویس را با timeout و partial failure مدیریت می‌کنید؛ و می‌دانید Backpressure در HTTP/Messaging چگونه (و چگونه نه) منتقل می‌شود.

---

## ۲۷.۱ Hexagonal با Portهای Reactive

**Hexagonal** یعنی دامنهٔ کسب‌وکار به **Port** وابسته است، نه به Framework:

```text
        ┌─────────────────────────────────┐
        │         Domain (Core)           │
        │  OrderService, policies         │
        └───────────┬─────────────────────┘
                    │ Port (interfaces)
     ┌──────────────┼──────────────┐
     ▼              ▼              ▼
 WebFlux        R2DBC Port    Messaging Port
 Adapter        Adapter       Adapter
```

Portهای Reactive معمولاً `Mono` / `Flux` برمی‌گردانند:

```java
public interface OrderRepository {
    Mono<Order> save(Order order);
    Flux<Order> findByCustomerId(String customerId);
}

public interface PaymentGatewayPort {
    Mono<PaymentResult> charge(Money amount, String idempotencyKey);
}
```

**Adapter** پیاده‌سازی را با WebClient، R2DBC، Kafka Reactive انجام می‌دهد. مزیت: تست دامنه با `StepVerifier` روی fake Port؛ تعویض infra بدون تغییر قوانین.

**Anti-pattern:** Controller مستقیم `WebClient` صدا بزند — منطق orchestration به لایهٔ application service برود، Port فقط IO.

---

## ۲۷.۲ Saga — Orchestration در برابر Choreography

تراکنش توزیع‌شده در Reactive معمولاً **۲PC** کلاسیک نیست؛ **Saga** compensating action دارد.

| سبک | توضیح | Reactive |
|-----|--------|----------|
| **Orchestration** | یک coordinator ترتیب stepها را `flatMap` می‌کند | `Mono` زنجیره‌ای با `onErrorResume` → compensate |
| **Choreography** | هر سرویس رویداد publish/consume می‌کند | `Flux` از broker، idempotent consumer |

**Orchestration** (در یک سرویس):

```java
return reserveInventory(order)
    .flatMap(r -> chargePayment(order).map(p -> Tuples.of(r, p)))
    .flatMap(t -> confirmShipment(order))
    .onErrorResume(e -> compensate(order, e));
```

**Choreography** (یادداشت): مناسب وقتی coupling loose و حجم رویداد بالاست؛ **ordering** و **debugging** سخت‌تر. Reactive به Choreography می‌خورد اگر consumerها `concatMap` / idempotency key / dedup داشته باشند.

> Saga این مجموعه را کامل پوشش نمی‌دهد؛ برای الگوهای compensating و outbox به [message-brokers](../../network/message-brokers/00-README.md) مراجعه کنید.

---

## ۲۷.۳ CQRS و Read Model با Streaming

**CQRS:** Command side (write) و Query side (read) جدا. در Reactive:

- **Write:** `Mono<Void>` یا `Mono<CommandResult>` پس از persist؛
- **Read:** `Flux<ReadModel>` از projection یا materialized view.

```java
// Projection consumer — events → read store
Flux<DomainEvent> events = eventStream.consume("orders");

events.concatMap(this::applyToReadModel)
    .onErrorContinue((e, ev) -> log.warn("skip bad event {}", ev, e))
    .subscribe();
```

**Streaming read:** WebFlux `text/event-stream` یا WebSocket برای push به UI:

```java
@GetMapping(value = "/dashboard", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
public Flux<DashboardRow> stream() {
    return readModelStore.watchChanges();
}
```

مرزها:

- Read model **eventually consistent** است — UI باید lag را نشان دهد؛
- Backpressure روی SSE: client کند → buffer یا cancel connection.

---

## ۲۷.۴ API Gateway — تجمیع با `zip`

Gateway چند سرویس downstream را برای یک صفحه صدا می‌زند:

```java
public Mono<ProductPage> aggregate(String productId) {
    Mono<Product> product = catalogClient.getProduct(productId)
        .timeout(Duration.ofMillis(800));
    Mono<Reviews> reviews = reviewClient.getReviews(productId)
        .timeout(Duration.ofMillis(800));
    Mono<Price> price = pricingClient.getPrice(productId)
        .timeout(Duration.ofMillis(800));

    return Mono.zip(product, reviews, price)
        .map(t -> new ProductPage(t.getT1(), t.getT2(), t.getT3()))
        .onErrorResume(e -> Mono.just(ProductPage.partial(e)));
}
```

| الگو | وقتی |
|------|------|
| `Mono.zip` | همهٔ بخش‌ها لازم؛ کندترین سرویس latency کل را تعیین می‌کند |
| `zipDelayError` | چند خطا را جمع کنید |
| `merge` + cache | بخش‌ها مستقل stream شوند (progressive loading) |
| Circuit Breaker (فصل ۲۲) | سرویس sick → fallback |

**Parallel fan-out** روی Event Loop OK است اگر IO non-blocking باشد؛ Blocking client در Gateway ممنوع.

---

## ۲۷.۵ Backpressure از مرز سرویس

Backpressure در **in-process** `Flux` با `request(n)` کار می‌کند. **بین سرویس‌ها** معمولاً:

| مرز | Backpressure واقعی |
|-----|---------------------|
| HTTP request/response | یک پاسخ؛ streaming با `APPLICATION_NDJSON` / SSE — محدود |
| gRPC streaming | flow control در HTTP/2 |
| Kafka / Rabbit reactive | prefetch / ack / credit |
| TCP socket | buffer kernel |

**طراحی عملی:**

- consumer کند → **کاهش prefetch** messaging، **429/503** با Retry-After در HTTP، یا **drop** با metric؛
- از «بی‌نهایت buffer» در Gateway بین سرویس‌ها پرهیز کنید — **bounded queue** + shed load.

```java
return upstreamFlux
    .onBackpressureBuffer(10_000, BufferOverflowStrategy.DROP_LATEST)
    .publishOn(Schedulers.parallel(), 256);
```

Document کنید: DROP برای analytics OK، برای billing NOK.

---

## ۲۷.۶ Failure Domain و Bulkhead

**Failure Domain:** گروهی از سرویس/Pool که شکست یکی نباید همه را زمین بزند.

- **Scheduler جدا** برای CPU-heavy vs IO ([فصل ۱۴](14-schedulers-subscribeon-publishon.md))؛
- **Connection pool** جدا برای read vs write DB؛
- **Circuit breaker** per downstream (Resilience4j + Reactor)؛
- **Timeout** per hop در `flatMap`، نه فقط global.

```text
Gateway ──breaker A──► Catalog
        ──breaker B──► Reviews
        ──breaker C──► Pricing
```

Reactive **cascade cancel:** اگر client disconnect کرد، `Subscription` cancel باید به WebClient downstream برسد (Spring معمولاً propagate می‌کند — در custom client تست کنید).

---

## ۲۷.۷ مرز Context و Trace

در معماری چند سرویس، **Context** (traceId، tenant) باید در Portها propagate شود — `WebClient` filter با `ContextView` (فصل ۱۸). بدون آن، log reactive شما orphan می‌ماند.

---

## ۲۷.۸ چک‌لیست معماری

- [ ] Domain فقط Port می‌بیند، نه `WebClient`
- [ ] Saga: compensating action تست شده
- [ ] CQRS: lag read model برای کاربر شفاف است
- [ ] Gateway: timeout + fallback + breaker
- [ ] Backpressure بین سرویس‌ها با prefetch/bound مشخص
- [ ] Failure domain با pool/breaker جدا

---

## ۲۷.۹ جمع‌بندی

معماری Reactive همان اصول Hexagonal و distributed system است، با **Mono/Flux** به‌عنوان قرارداد non-blocking. Saga orchestration با `flatMap` و compensate؛ choreography با event stream. CQRS read side با `Flux` push می‌شود. Gateway با `zip` و resilience تجمیع می‌کند. Backpressure cross-service با buffer، prefetch و shed load — نه با فرض `request` end-to-end در HTTP ساده.

---

[← قبلی](26-custom-operators-and-adapters.md) | [فهرست](00-README.md) | [بعدی →](28-performance-and-resource-tuning.md)
