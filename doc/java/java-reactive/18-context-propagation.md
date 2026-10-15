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


# ۱۸. Context propagation (انتشار Context)

**هدف یادگیری:** تفاوت `Context` (زمینه) Reactor با `ThreadLocal` را بدانید؛ با `contextWrite` و `contextView` دادهٔ ضمنی (correlation id، tenant، locale) را در Pipeline حمل کنید؛ `deferContextual` را برای خواندن Context هنگام subscribe به‌کار ببرید؛ و دام از دست رفتن Context در `flatMap` و پل MDC (Mapped Diagnostic Context) را بشناسید.

**پیش‌نیاز:** [فصل ۱۷](17-testing-with-stepverifier.md) — تست Publisher؛ [فصل ۱۴](14-schedulers-and-threading.md) — Thread و Scheduler (در صورت وجود در مسیر).

**خروجی پایان فصل:** یک `traceId` را از لبهٔ درخواست WebFlux تا repository بدون پارامتر اضافی در هر متد، فقط با Context و hookهای logging منتقل می‌کنید (در سطح مفهومی).

---

## ۱۸.۱ چرا `ThreadLocal` در Reactive کافی نیست؟

در مدل blocking (مسدودکننده)، یک request معمولاً یک Thread ثابت دارد؛ `ThreadLocal` برای user، MDC و security کار می‌کند.

در Reactive:

- یک `Mono` ممکن است روی Threadهای مختلف `onNext` بدهد (Netty event loop، `boundedElastic`، …).
- Operatorهای async (مثل `publishOn`، `flatMap` روی inner) Thread را عوض می‌کنند.

`Context` یک **immutable (تغییرناپذیر) map شبیه key-value** است که به **Subscription** می‌چسبد و با downstream propagate می‌شود؛ وابسته به Thread نیست.

---

## ۱۸.۲ `contextWrite` — نوشتن از downstream به upstream

قرارداد Reactor: Context از **subscribe** side نوشته می‌شود و به سمت source جریان می‌یابد.

```java
Mono<String> pipeline = Mono.deferContextual(ctx ->
        Mono.just("user-" + ctx.getOrDefault("userId", "anon")))
    .contextWrite(Context.of("userId", "42"));

pipeline.subscribe(System.out::println); // user-42
```

| مفهوم | توضیح |
|--------|--------|
| `Context.of(k, v)` | ساخت نمونه |
| `contextWrite(Function<Context, Context>)` | merge با Context فعلی |
| Immutability | هر `put` Context جدید می‌سازد |

> **ترتیب:** آخرین `contextWrite` نزدیک‌تر به `subscribe` در زنجیرهٔ merge نقش دارد؛ چند `contextWrite` را از بیرون به داخل بخوانید.

---

## ۱۸.۳ `contextView` و `deferContextual`

`contextView()` داخل Operator به `ContextView` read-only دسترسی می‌دهد:

```java
Flux.just(1, 2)
    .flatMap(i -> Mono.deferContextual(ctx ->
        callRemote(i, ctx.get("traceId"))))
    .contextWrite(Context.of("traceId", "abc-123"))
    .subscribe();
```

`deferContextual` تا لحظهٔ subscribe ارزیابی نمی‌شود؛ بنابراین Context نهایی subscriber را می‌بیند (برخلاف capture زودهنگام در closure).

---

## ۱۸.۴ انتشار در Operatorها

- **`map` / `filter`:** همان Context downstream را می‌بینند.
- **`publishOn` / `subscribeOn`:** Context با signalها منتقل می‌شود (Reactor 3.4+ بهبود یافته).
- **`flatMap`:** inner Publisher **Context والد را inherit (به‌ارث می‌برد)** مگر `contextWrite` جدا روی inner بزنید.

```java
Mono.just("outer")
    .flatMap(s -> Mono.deferContextual(ctx ->
        Mono.just(s + "-" + ctx.get("layer"))))
    .contextWrite(ctx -> ctx.put("layer", "service"))
    .subscribe(System.out::println); // outer-service
```

---

## ۱۸.۵ دام: از دست رفتن Context در `flatMap`

| سناریو | علت | راه‌حل |
|--------|-----|--------|
| کد blocking با `ThreadLocal` داخل `flatMap` | Thread عوض شده | Context + Reactor hook یا `ContextPropagatingExecutor` |
| subscribe دستی inner بدون Reactor | Context attach نمی‌شود | از Operator Reactor استفاده کنید |
| `Schedulers.boundedElastic()` + MDC | MDC روی Thread جدید خالی است | `ContextRegistry` / Micrometer Context Propagation |

```java
// ضدالگو: ThreadLocal در map روی event loop
.flatMap(id -> Mono.fromCallable(() -> {
    String tid = MDC.get("traceId"); // ممکن است null باشد
    return repo.find(id);
}))
```

ترجیح: `contextWrite` با کلید `traceId` و در logging از `ContextView` یا bridge رسمی.

---

## ۱۸.۶ پل MDC — سطح بالا

SLF4J `MDC` Thread-local است. الگوی رایج در Spring Boot 3 / Micrometer:

1. در WebFilter (فیلتر وب) `traceId` را در Reactor `Context` بگذارید.
2. با `io.micrometer:context-propagation` یا `reactor-core` hooks، هنگام تغییر Thread MDC را sync (همگام) کنید.
3. در logback از `%X{traceId}` استفاده کنید.

```java
return chain.filter(exchange)
    .contextWrite(ctx -> ctx.put("traceId", traceId));
```

جزئیات پیکربندی وابسته به نسخهٔ Spring و Micrometer است؛ اصل ثابت: **منبع حقیقت Context است، نه ThreadLocal خام**.

---

## ۱۸.۷ `Context` در Spring WebFlux

`ServerWebExchange` attributes جدا از Reactor Context است. برای observability (مشاهده‌پذیری) معمولاً:

- Filter → `contextWrite` روی `Mono` chain اصلی.
- `@Controller` methods که `Mono` برمی‌گردانند همان Context را حمل می‌کنند.

```java
@GetMapping("/{id}")
public Mono<User> get(@PathVariable String id) {
    return userService.find(id); // Context از filter می‌آید
}
```

---

## ۱۸.۸ تست Context

```java
StepVerifier.create(
        Mono.deferContextual(ctx -> Mono.just(ctx.get("k")))
            .contextWrite(Context.of("k", "v")))
    .expectNext("v")
    .expectComplete()
    .verify();
```

---

## ۱۸.۹ جمع‌بندی

| `ThreadLocal` | Reactor `Context` |
|---------------|-------------------|
| وابسته به Thread | وابسته به Subscription |
| mutable در عمل | immutable |
| blocking MVC | Reactive Pipeline |

Context جایگزین همهٔ پارامترها نیست؛ برای نگرانی‌های cross-cutting (مقطعی سراسری) مثل trace، tenant و security مناسب است.

---

[← قبلی](17-testing-with-stepverifier.md) | [فهرست](00-README.md) | [بعدی →](19-spring-webflux-nonblocking-request.md)
