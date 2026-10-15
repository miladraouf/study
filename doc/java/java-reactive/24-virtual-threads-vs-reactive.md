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


# ۲۴. Virtual threads (رشته‌های مجازی) در برابر Reactive

**هدف یادگیری:** مدل ذهنی virtual threads در JDK (Project Loom)؛ چه زمانی Spring MVC کلاسیک با virtual threads کافی است؛ چه زمانی Reactive هنوز برنده است (streaming، backpressure، fan-out اتصال idle)؛ معماری hybrid (ترکیبی)؛ چک‌لیست تصمیم.

**پیش‌نیاز:** [فصل ۲۳](23-observability-and-debugging.md)؛ [فصل ۴](04-why-reactive-and-when-not-to.md) — چرا Reactive.

**خروجی پایان فصل:** برای پروژهٔ جدید با معیار روشن بین MVC+virtual threads، WebFlux، یا ترکیب هر دو انتخاب می‌کنید.

---

## ۲۴.۱ Virtual thread — مدل ذهنی

Virtual thread (رشتهٔ مجازی) Thread سبک JVM است که روی **carrier thread** (Platform thread) mount/unmount می‌شود.

```java
try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
    executor.submit(() -> {
        String body = httpClient.send(request, BodyHandlers.ofString()).body();
        return parse(body);
    });
}
```

وقتی I/O block می‌کند، carrier آزاد می‌شود → **هزاران** request concurrent با کد **blocking/imperative** (امری).

| Platform thread | Virtual thread |
|-----------------|----------------|
| ~۱ MiB stack معمول | سبک |
| تعداد محدود pool | مقیاس بالا |
| block = اشغال thread | block = unmount |

---

## ۲۴.۲ Spring MVC + virtual threads

Spring Boot 3.2+:

```yaml
spring:
  threads:
    virtual:
      enabled: true
```

Controller سنتی:

```java
@GetMapping("/users/{id}")
public User get(@PathVariable UUID id) {
    return jdbcUserRepository.findById(id); // blocking JDBC OK
}
```

برای تیم‌هایی که JDBC، JPA و کد sync دارند، **مهاجرت به Reactive اجباری نیست**.

---

## ۲۴.۳ کجا Loom «کافی» است؟

- CRUD REST با JDBC/JPA و latency متوسط.
- تعداد connection هم‌زمان بالا ولی **بدون** streaming پیچیده به client.
- تیم کوچک و هزینهٔ یادگیری Reactive بالا.
- اکوسystem blocking (SDK قدیمی) بدون جایگزین reactive.

---

## ۲۴.۴ کجا Reactive هنوز برنده است؟

| نیاز | Reactive | Virtual threads |
|------|----------|-----------------|
| **Backpressure** end-to-end | `Flux`، demand مشتری | ندارد — TCP buffer |
| **Streaming** بزرگ (NDJSON، SSE) | طبیعی | ممکن ولی Servlet buffer |
| **ترکیب** هزار Publisher/event | Operator algebra | manual |
| **Fan-out** بسیار idle connection | event loop کم‌Thread | virtual threads زیاد — OK ولی RAM |
| **Functional pipeline** transform | `map`/`flatMap` chain | imperative |

مثال: dashboard realtime با `Flux<Metric>` از چند منبع merge — Reactive خواناتر و کنترل فشار بهتر.

---

## ۲۴.۵ محدودیت‌های virtual threads

- **CPU-bound** روی virtual thread هنوز carrier را می‌گیرد — `parallelStream` سنگین یا crypto بدون pool مناسب.
- **Pinning** (سنجاق): `synchronized` طولانی یا native code ممکن است carrier را block کند (JDK بهبود یافته ولی watch کنید).
- **Pinning به memory:** میلیون thread → footprint (ردپای حافظه) بیشتر از event loop.

---

## ۲۴.۶ معماری hybrid (ترکیبی)

```text
                    ┌─ MVC + VT + JDBC (core domain)
Internet ──► Gateway ─┤
                    └─ WebFlux edge (SSE, BFF aggregation reactive)
                              │
                         WebClient → microservice
```

- **Edge** reactive برای aggregation و timeout/rate.
- **Core** blocking با virtual threads و JPA.
- **پیام:** Kafka sync consumer در VT vs Reactor Kafka در سرویس stream.

قرارداد: مرز واضح — `block()` فقط پشت gateway داخلی، نه روی Netty loop بیرونی.

---

## ۲۴.۷ چک‌لیست تصمیم

1. آیا **کل** stack I/O non-blocking دارید (R2DBC، reactive client)؟ → WebFlux قوی.
2. آیا JDBC/JPA bulk دارید و تیم Reactive ندارید؟ → MVC + virtual threads.
3. آیا client **stream** با rate control می‌خواهد؟ → Reactive.
4. آیا فقط «many concurrent blocking HTTP» است؟ → virtual threads کافی.
5. آیا latency tail و observability Operator-level لازم است؟ → Reactive + Micrometer.
6. آیا SDK فقط blocking است؟ → VT یا `boundedElastic` محدود، نه کل stack Flux.

---

## ۲۴.۸ جمع‌بندی

Virtual threads **ساده‌سازی blocking**؛ Reactive **مدل دادهٔ جریانی و backpressure**. رقبا نیستند — overlap دارند. انتخاب بر اساس شکل بار، تیم و ecosystem است؛ hybrid در سازمان‌های بزرگ رایج است.

---

[← قبلی](23-observability-and-debugging.md) | [فهرست](00-README.md) | [بعدی →](25-operator-internals-and-fusion.md)
