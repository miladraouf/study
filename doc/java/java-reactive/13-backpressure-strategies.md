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


# ۱۳. Backpressure و استراتژی‌ها

**هدف یادگیری:** Backpressure (فشار معکوس) را به‌عنوان **تعادل تولید و مصرف** بفهمید؛ Operatorهای `onBackpressureBuffer`، `Drop`، `Latest`، `Error` و `OverflowStrategy` را انتخاب کنید؛ صف bounded در برابر unbounded؛ نقش **prefetch** در `flatMap`؛ و ارتباط با `request(n)` در Reactive Streams.

**پیش‌نیاز:** [فصل ۵](05-reactive-streams-specification.md) — `Subscription.request`؛ [فصل ۱۲](12-everyday-pitfalls.md) — overflow و memory.

**خروجی پایان فصل:** برای producer سریع و consumer کند استرategی مشخص می‌کنید؛ می‌دانید drop یعنی از دست دادن داده و buffer یعنی تأخیر و RAM.

---

## ۱۳.۱ Backpressure چیست؟

در Reactive Streams، Subscriber با **`request(n)`** می‌گوید حداکثر چند item آماده است. اگر Publisher سریع‌تر push کند، باید:

- تولید را **کند** کند (cooperative)، یا
- **استراتژی overflow** اعمال کند.

```text
Producer ===onNext===>> Consumer
         <<request(n)==
```

بدون Backpressure (Unbounded buffer): latency پنهان می‌شود تا heap پر شود.

---

## ۱۳.۲ کجا در Reactor اعمال می‌شود؟

- منبع **async push** (مثلاً `create`، بعضی hot sourceها)
- بعد از Operatorهایی که demand را reshape می‌کنند (`publishOn`، `flatMap`)
- `Sinks` با emit بدون subscriber (فصل ۱۶)

Many Cold sourceها (مثل `fromIterable`) pull-based هستند و طبیعتاً با demand هم‌قدم‌اند.

---

## ۱۳.۳ `onBackpressureBuffer`

```java
fastFlux
    .onBackpressureBuffer(1000)
    .subscribe(slowConsumer);
```

| حالت | رفتار |
|------|--------|
| buffer پر + default | `IllegalStateException` (overflow error) |
| با `BufferOverflowStrategy` | drop oldest / latest / error |

```java
.onBackpressureBuffer(
    256,
    dropped -> log.warn("dropped {}", dropped),
    BufferOverflowStrategy.DROP_LATEST
)
```

**Bounded queue:** اندازه ثابت → RAM قابل پیش‌بینی؛ **Unbounded** (بدون limit) فقط وقتی مصرف حتماً می‌رسد.

---

## ۱۳.۴ `onBackpressureDrop`

```java
sensorTicks
    .onBackpressureDrop(d -> metrics.increment("dropped"))
    .subscribe(processLatestOnly);
```

itemهایی که **قبل از request** آمده‌اند دور ریخته می‌شوند — برای metric که فقط «نمونه» می‌خواهد.

> **دام:** drop روی audit log مالی — داده از دست می‌رود.

---

## ۱۳.۵ `onBackpressureLatest`

فقط **آخرین** item منتظر request نگه داشته می‌شود؛ میانی‌ها merge به latest.

مناسب: UI position، آخرین quote بازار.

---

## ۱۳.۶ `onBackpressureError`

```java
.strictFlux.onBackpressureError();
```

هر push اضافه → فوری `onError` — fail-fast برای قرارداد «هیچ item نباید گم شود».

---

## ۱۳.۷ `OverflowStrategy` در `Sinks`

هنگام emit به Sink:

```java
Sinks.Many<Event> sink = Sinks.many().multicast().onBackpressureBuffer(Queue<Event> queue, ...);
// یا FAIL، DROP_OLDEST، ...
```

| Strategy | معنی |
|----------|------|
| FAIL | emit ناموفق → handler |
| DROP_OLDEST | جای تازه با حذف قدیمی |
| BUFFER (bounded) | صف محدود |

---

## ۱۳.۸ Prefetch و `request(n)`

Reactor داخلاً **prefetch** (اغلب ۳۲) برای Operatorهای async استفاده می‌کند:

```java
.flatMap(mapper, concurrency, prefetch)
```

| پارامتر | اثر |
|---------|-----|
| `concurrency` | چند inner هم‌زمان |
| `prefetch` | چند item upstream از قبل request |

prefetch بالا + consumer کند → buffer داخلی بزرگ‌تر (latency بیشتر، throughput بهتر).

---

## ۱۳.۹ `limitRate` و `request` دستی

```java
flux.limitRate(100) // cap prefetch downstream
```

برای debug یا کاهش memory وقتی consumer واقعاً کند است.

---

## ۱۳.۱۰ انتخاب استراتژی

| سناریو | پیشنهاد |
|--------|---------|
| همه events باید برسند | buffer bounded + backpressure upstream؛ یا کند کردن producer |
| فقط آخرین مقدار مهم | `latest` یا `drop` |
| قرارداد strict | `error` |
| analytics با sampling | `drop` + metric |

---

## ۱۳.۱۱ ارتباط با `flatMap`

```java
source.flatMap(id -> heavy(id), 8, 32)
```

۸ inner هم‌زمان؛ هر inner تا ۳۲ prefetch — اگر `heavy` کند باشد، ۸×buffer فشار می‌آورد. concurrency را با SLA و RAM tune کنید.

---

## ۱۳.۱۲ جمع‌بندی

Backpressure «اختیاری performance» نیست؛ بخش **قرارداد** است. Buffer تأخیر می‌خرد؛ Drop/Latest داده می‌فروشد؛ Error شفاف fail می‌کند — انتخاب باید **دامنهٔ کسب‌وکار** باشد نه default.

---

[← قبلی](12-everyday-pitfalls.md) | [فهرست](00-README.md) | [بعدی →](14-schedulers-subscribeon-publishon.md)
