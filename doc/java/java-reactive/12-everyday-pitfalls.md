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


# ۱۲. دام‌های روزمرهٔ Reactive

**هدف یادگیری:** اشتباهات رایجی را که Pipeline را «بی‌اثر»، blocking یا leaky می‌کنند بشناسید؛ `block()` / `blockFirst` روی Event Loop؛ فراموشی `subscribe`؛ nested subscribe؛ JDBC داخل `map`؛ نبود `subscribeOn`؛ leak حافظه در Hot؛ و state mutable مشترک در Operatorها.

**پیش‌نیاز:** [فصل ۱۱](11-error-handling-and-retries.md)؛ [فصل ۷](07-reactor-setup-mono-and-flux.md) — `Mono` / `Flux`.

**خروجی پایان فصل:** قبل از merge می‌توانید کد را با چک‌لیست پایین فصل مرور کنید و smellهای بالا را برطرف کنید.

---

## ۱۲.۱ `block()` و `blockFirst` روی Event Loop

Netty (WebFlux) روی تعداد محدودی Event Loop Thread کار می‌کند. **`block()` Thread را freeze می‌کند** → throughput صفر، timeout زنجیره‌ای.

```java
// BAD — داخل @RestController یا handler WebFlux
@GetMapping("/bad")
public Mono<User> bad() {
    return userService.find(id).map(u -> {
        Details d = otherService.blockingCall(); // block داخل map
        return merge(u, d);
    });
}
```

| محل | `block()` |
|-----|-----------|
| `main`، تست واحد، job batch | گاهی قابل قبول |
| WebFlux request thread | **ممنوع** |
| `parallel()` Scheduler | **ممنوع** |

**جایگزین:** کل زنجیره Reactive؛ یا `subscribeOn(Schedulers.boundedElastic())` فقط برای wrapper blocking **قبل از** برگشت `Mono` به framework.

---

## ۱۲.۲ ساخت Pipeline بدون `subscribe`

Reactor **lazy** است؛ تا subscribe نشود هیچ اتفاقی نمی‌افتد.

```java
Flux.range(1, 3).map(i -> i * 2); // هیچ خروجی — فراموش شده subscribe
```

در Spring WebFlux، برگرداندن `Mono` / `Flux` از controller معمولاً subscribe را framework انجام می‌دهد؛ در `main` یا `@PostConstruct` باید خودتان subscribe کنید.

> **دام:** `subscribe()` بدون error handler — exception unhandled در `onError`.

---

## ۱۲.۳ Nested Subscribe — anti-pattern

```java
// BAD
public Mono<Order> process(Order o) {
    return Mono.just(o).map(order -> {
        payment.charge(order).subscribe(); // fire-and-forget
        return order;
    });
}
```

مشکلات: ترتیب نامشخص، خطای payment گم می‌شود، cancel upstream payment را قطع نمی‌کند.

**درست:** flatten با `flatMap`:

```java
return Mono.just(o)
    .flatMap(order -> payment.charge(order).thenReturn(order));
```

---

## ۱۲.۴ Blocking JDBC داخل `map`

```java
// BAD
ids.flatMap(id -> Mono.just(jdbcTemplate.queryForObject(...)))
```

`Mono.just` کار blocking را **فوری** روی همان Thread upstream انجام می‌دهد.

**بهتر:**

```java
ids.flatMap(id ->
    Mono.fromCallable(() -> jdbcTemplate.queryForObject(...))
        .subscribeOn(Schedulers.boundedElastic())
);
```

راه بلندمدت: R2DBC یا Virtual Thread + blocking stack جدا (فصل ۲۴).

---

## ۱۲.۵ فراموشی `subscribeOn` / `publishOn`

| نیاز | Operator |
|------|----------|
| منبع blocking از کجا subscribe شود | `subscribeOn` (معمولاً یک بار بالای chain) |
| downstream روی Thread دیگر consume شود | `publishOn` |

```java
Flux.fromIterable(bigList) // blocking iteration
    .subscribeOn(Schedulers.boundedElastic())
    .publishOn(Schedulers.parallel())
    .map(this::cpuWork)
```

بدون `subscribeOn`، iteration روی Thread فراخوان‌کننده (شاید Netty) اجرا می‌شود.

---

## ۱۲.۶ Hot و leak حافظه

- `Flux.interval` + `publish` بدون dispose → thread و queue زنده می‌ماند.
- `cache()` / `replay()` روی جریان بی‌پایان → heap رشد.
- `Sinks` با emit بی‌پایان بدون subscriber (backpressure error یا buffer unbounded).

**اصل:** `Disposable` را در shutdown dispose کنید؛ برای cache، `Duration` یا `take` بگذارید.

---

## ۱۲.۷ State mutable مشترک در Operator

```java
List<String> acc = new ArrayList<>(); // shared
flux.map(x -> { acc.add(x); return x; }) // race اگر parallel
```

Reactor serial است مگر `publishOn(parallel)` یا `flatMap` concurrent — آن وقت **mutable shared** unsafe است.

**جایگزین:** `collectList()`، `reduce`، `groupBy`، یا state در Operator رسمی.

---

## ۱۲.۸ سایر smellهای سریع

| smell | خطر |
|-------|-----|
| `block()` برای «ساده کردن» demo در prod | deadlock Event Loop |
| `toFuture().get()` در handler | همان block |
| `subscribeOn` پشت سر هم زیاد | thread hop بی‌فایده |
| `flatMap` بدون concurrency روی ۱۰k item | OOM / timeout |
| ignore `Context` برای tracing | trace شکسته |

---

## ۱۲.۹ چک‌لیست قبل از PR

- [ ] هیچ `block()` / `blockOptional()` / `toFuture().get()` در مسیر WebFlux request نیست
- [ ] هر Pipeline side effect دار **subscribe** یا return به framework دارد
- [ ] هیچ `subscribe` تودرتو داخل `map` / `doOnNext` نیست — فقط `flatMap`
- [ ] JDBC / file / sleep فقط با `boundedElastic` (یا جایگزین non-blocking)
- [ ] `subscribeOn` برای منبع blocking تنظیم شده
- [ ] interval / connectable / cache با dispose یا bound
- [ ] بدون mutable static/list مشترک در operator concurrent
- [ ] error handler روی subscribe یا `onErrorResume` در chain
- [ ] تست با `StepVerifier` (فصل ۱۷) برای happy و error path

---

## ۱۲.۱۰ جمع‌بندی

Reactive «Declarative» بودن را با **قرارداد اجرا** قاطی نکنید؛ بیشتر باگ‌ها از blocking در جای wrong thread و subscribe اشتباه است نه از syntax Operator.

---

[← قبلی](11-error-handling-and-retries.md) | [فهرست](00-README.md) | [بعدی →](13-backpressure-strategies.md)
