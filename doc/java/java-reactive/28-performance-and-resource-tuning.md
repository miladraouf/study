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


# ۲۸. Performance و تنظیم منابع

**هدف یادگیری:** **prefetch** و اندازهٔ **buffer** را برای Operatorهای Reactor تنظیم کنید؛ دام‌های **`parallel()`** را بشناسید؛ فشار **GC** (Garbage Collection — جمع‌آوری زباله) از objectهای کوچک زیاد را کاهش دهید؛ **Connection Pool** (استخر اتصال) را با مدل Reactive هم‌تراز کنید؛ با **Micrometer** و **JFR** (Java Flight Recorder — ضبط پرواز جاوا) اندازه بگیرید؛ **memory leak** (نشت حافظه) از **Hot Sink** را پیدا و ببندید.

**پیش‌نیاز:** [فصل ۲۵](25-operator-internals-and-fusion.md) — Fusion و prefetch؛ [فصل ۱۴](14-schedulers-subscribeon-publishon.md) — Scheduler؛ [فصل ۲۳](23-observability-and-debugging.md) — Observability؛ [فصل ۲۱](21-reactive-data-r2dbc-and-messaging.md) — R2DBC pool.

**خروجی پایان فصل:** برای یک pipeline گلوگاه را با metric/JFR شناسایی می‌کنید؛ prefetch/buffer/concurrency را با rationale تغییر می‌دهید؛ pool DB و HTTP را سایز می‌کنید؛ و Sink hot را بدون subscriber رها نمی‌کنید.

---

## ۲۸.۱ Prefetch — پیش‌واکشی چیست؟

**Prefetch** تعداد عناصری است که Operator **قبل از demand downstream** از upstream در صف نگه می‌دارد (اغلب هم‌راستا با fusion — فصل ۲۵).

| Operator | پارامتر معمول | پیش‌فرض (تقریبی) |
|----------|---------------|------------------|
| `publishOn` / `subscribeOn` | prefetch | 32 |
| `flatMap` | prefetch + concurrency | 32 / 256 |
| `concatMap` | prefetch | 32 |
| `parallel()` rails | prefetch per rail | 32 |

```java
flux.publishOn(Schedulers.parallel(), 64)
    .flatMap(this::callRemote, 32, 16) // concurrency=32, prefetch=16
```

**تنظیم:**

- **Latency پایین، burst کوچک:** prefetch کمتر → حافظه کمتر، ممکن است throughput کم شود.
- **Throughput بالا، batch بزرگ:** prefetch بیشتر → حافظه بیشتر، CPU بهتر اشباع می‌شود.

همیشه با **load test** تأیید کنید؛ پیش‌فرض Reactor برای همهٔ workload نیست.

---

## ۲۸.۲ Buffer size و Backpressure صریح

```java
flux.onBackpressureBuffer(
    50_000,
    dropped -> metrics.counter("dropped").increment(),
    BufferOverflowStrategy.DROP_LATEST
);
```

| استراتژی | حافظه | ریسک |
|----------|--------|------|
| بدون buffer | کم | slow consumer → cancel/error upstream |
| bounded buffer | متوسط | overflow policy تعیین‌کننده |
| unbounded | نامحدود | OOM تحت spike |

**قاعده:** هر buffer نامحدود باید **SLO** و **alert** روی اندازه داشته باشد.

---

## ۲۸.۳ دام‌های `parallel()` و `runOn`

```java
Flux.range(1, 1_000_000)
    .parallel(8)
    .runOn(Schedulers.parallel())
    .map(i -> heavyCpu(i))
    .sequential()
    .subscribe();
```

| دام | توضیح |
|-----|--------|
| `parallel()` روی IO | Thread pool parallel برای blocking مناسب نیست — `flatMap` + elastic |
| rails زیاد | context switch؛ معمولاً ≤ تعداد core |
| فراموش کردن `sequential()` | نوع downstream اشتباه |
| ترتیب | `parallel` ترتیب را حفظ نمی‌کند مگر `ordered()` |

برای **CPU-bound** pure روی دادهٔ in-memory `parallel` منطقی است؛ برای **WebClient** از `flatMap` با concurrency محدود استفاده کنید.

---

## ۲۸.۴ GC و objectهای کوچک

Reactive pipeline ممکن است per-event allocation داشته باشد:

- boxing `Integer` در `map`؛
- `Tuple` در `zip`؛
- lambda capture سنگین؛
- `Context` merge مکرر.

**کاهش فشار:**

- primitive stream وقتی ممکن (خارج از Reactor: پردازش batch)؛
- reuse immutable object؛
- کم کردن تعداد Operator (فصل ۲۵)؛
- `-XX:+UseZGC` / G1 tuning در JDK 21 برای latency (سیاست سازمانی).

**نشانه در JFR:** `Allocation in new TLAB` بالا در متدهای `onNext` / `Operators`.

---

## ۲۸.۵ Connection Pool در Reactive

R2DBC / reactive driver: pool **async** است — تعداد connection ≈ حداکثر query همزمان **non-blocking**، نه «یک thread یک connection».

| اشتباه | درست |
|--------|------|
| pool = 500 چون thread=500 | concurrency واقعی `flatMap` و latency |
| connection held در `flatMap` بی‌پایان | timeout + cancel |
| mix blocking JDBC روی loop | JDBC فقط elastic جدا |

```yaml
# مثال spring.r2dbc.pool (مفهومی)
max-size: 20
initial-size: 5
max-acquire-time: 5s
```

**فرمول اولیه:** `connections ≈ RPS × latency_seconds × safety_factor` برای سرویس‌های blocking؛ برای reactive **تعداد in-flight** را از metric `pending acquire` pool بگیرید.

WebClient: **max connections per route** (Reactor Netty) را با fan-out Gateway هم‌تراز کنید.

---

## ۲۸.۶ اندازه‌گیری — Micrometer

```java
Timer.builder("reactor.pipeline")
    .tag("name", "aggregate")
    .register(registry);

flux.name("orders")
    .tag("stage", "enrich")
    .metrics()
    .tap(Micrometer.metrics(registry));
```

Metricهای کلیدی:

- latency p50/p95/p99 per stage؛
- `reactor.flow.duration` (در صورت tap)؛
- error rate، cancel rate؛
- pool pending/acquire (R2DBC، Netty).

**Golden signals** روی Gateway: traffic، errors، duration، saturation (pool/CPU/event loop delay).

---

## ۲۸.۷ JFR و Profiler

```bash
jcmd <pid> JFR.start name=reactive settings=profile duration=60s filename=reactive.jfr
```

در JDK Mission Control دنبال کنید:

- **Java Monitor Enter** روی elastic (pool exhaustion)؛
- **Socket read** طولانی (downstream slow)؛
- **GC pause** همزمان با spike `onNext`؛
- **Thread park** روی Netty event loop (نباید blocking باشد).

BlockHound + JFR برای اثبات blocking روی wrong thread (فصل ۲۹).

---

## ۲۸.۸ Memory leak از Hot Sink

```java
Sinks.Many<Event> events = Sinks.many().multicast().onBackpressureBuffer();

// خطا: emit بدون هیچ subscriber — buffer پر می‌شود
events.tryEmitNext(event);

// خطا: نگه داشتن static sink + BUFFER بی‌مرز + slow consumer
```

**پیشگیری:**

- `onBackpressureBuffer` با **حد** + overflow policy؛
- `refCount` / dispose وقتی آخرین subscriber رفت؛
- monitor اندازهٔ buffer داخلی (custom metric)؛
- در shutdown `sink.tryEmitComplete()` و cut reference.

Leak کلاسیک: **Hot Flux** subscribe نشده که از Kafka می‌خواند — همیشه subscription lifecycle را به application lifecycle ببندید.

---

## ۲۸.۹ چک‌لیست Performance

- [ ] baseline با Micrometer قبل از tuning
- [ ] prefetch/concurrency document شده در README سرویس
- [ ] هیچ unbounded buffer بدون alert
- [ ] pool size از load test، نه حدس
- [ ] JFR یک بار under peak گرفته شده
- [ ] Sink/ Hot stream lifecycle در shutdown

---

## ۲۸.۱۰ جمع‌بندی

Performance Reactive ترکیب **prefetch**، **bounded buffer**، **concurrency درست** (`flatMap` نه `parallel` برای IO)، **pool** هم‌تراز با in-flight، و **measurement** است. GC از hopهای زیاد می‌آید — زنجیره را کوتاه کنید. Hot Sink بدون bound و lifecycle = leak. Micrometer برای trend؛ JFR برای root cause.

---

[← قبلی](27-reactive-architecture-patterns.md) | [فهرست](00-README.md) | [بعدی →](29-hands-on-labs-and-expert-projects.md)
