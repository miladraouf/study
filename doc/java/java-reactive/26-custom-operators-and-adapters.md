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


# ۲۶. Custom Operator و Adapter

**هدف یادگیری:** بدانید **کی** Operator سفارشی بنویسید و **کی** با `map` / `flatMap` / `transform` ترکیب کنید؛ `CoreSubscriber` را در حد لازم برای `lift` بشناسید؛ APIهای **callback** و **push** را با `create` / `Sinks` وصل کنید؛ `Future` / `CompletableFuture` را bridge کنید؛ و API **Blocking** را فقط روی `Schedulers.boundedElastic()` با قرارداد cancel ایمن بپیچید.

**پیش‌نیاز:** [فصل ۲۵](25-operator-internals-and-fusion.md) — Assembly / Subscription / Runtime؛ [فصل ۸](08-creating-publishers.md) — `Flux.create`، `Mono.fromCallable`؛ [فصل ۱۶](16-sinks-and-multicast.md) — Sink؛ [فصل ۱۴](14-schedulers-subscribeon-publishon.md) — Schedulerها.

**خروجی پایان فصل:** برای یک نیاز مشخص تصمیم می‌گیرید compose کافی است یا `lift`؛ Adapter callback بدون leak Subscription می‌نویسید؛ `CompletableFuture` را بدون `block()` در pipeline ادغام می‌کنید؛ و Blocking legacy را روی elastic با timeout و cancel wrap می‌کنید.

---

## ۲۶.۱ چه وقت سفارشی بنویسیم، چه وقت compose کنیم؟

| سناریو | پیشنهاد |
|--------|---------|
| تبدیل sync روی هر عنصر | `map` / `handle` |
| ترکیب چند Mono/Flux | `flatMap`، `zip`، `merge` |
| batch یا window | `buffer`، `window`، `groupBy` |
| state machine روی جریان | `handle`، `transform`، `scan` |
| ادغام با API غیر-Reactive | `create`، Sink، یا Adapter |
| بهینه‌سازی fusion / یک hop | Custom `lift` (کم‌تکرار) |

**قاعدهٔ عملی:** اگر با ۲–۳ Operator استاندارد readable می‌ماند، **compose** کنید. Custom Operator وقتی ارزش دارد که:

- قرارداد Reactive Streams را دقیق باید کنترل کنید (`request`، fusion، cancel)؛
- یا همان منطق در ۱۰ مسیر تکرار شده و `transform` یکپارچه می‌خواهید.

---

## ۲۶.۲ `transform` و `transformDeferred`

```java
public final class TracingOps {
    public static <T> Function<Flux<T>, Flux<T>> trace(String name) {
        return flux -> flux
            .doOnSubscribe(s -> log.info("sub {}", name))
            .doOnNext(v -> log.trace("{}: {}", name, v))
            .doOnCancel(() -> log.info("cancel {}", name));
    }
}

Flux<String> pipeline = source
    .transform(TracingOps.trace("ingress"))
    .map(String::trim);
```

`transformDeferred` وقتی لازم است که **هر subscribe** نمونهٔ جدید Operator بسازد (state per subscription).

---

## ۲۶.۳ `lift` — Operator به‌صورت `Function<Subscriber, Subscriber>`

`lift` (یا `liftSync` / `liftFlux` در APIهای جدیدتر) گرهٔ سفارشی بین upstream و downstream قرار می‌دهد. در عمق، `CoreSubscriber` پیاده می‌کنید که به upstream subscribe می‌کند و signalها را به downstream forward می‌کند.

```java
Flux<Integer> doubled = Flux.just(1, 2, 3)
    .liftSync((flux, subscriber) -> new CoreSubscriber<Integer>() {
        CoreSubscriber<? super Integer> actual;

        @Override
        public Context currentContext() {
            return actual.currentContext();
        }

        @Override
        public void onSubscribe(Subscription s) {
            actual.onSubscribe(s);
        }

        @Override
        public void onNext(Integer i) {
            actual.onNext(i * 2);
        }

        @Override
        public void onError(Throwable t) {
            actual.onError(t);
        }

        @Override
        public void onComplete() {
            actual.onComplete();
        }

        @Override
        public void subscribe(CoreSubscriber<? super Integer> sub) {
            this.actual = sub;
            flux.subscribe(this);
        }
    });
```

> برای production، از `AbstractPipeline` / `BaseSubscriber` (در صورت وجود در نسخهٔ Reactor) یا compose استفاده کنید مگر واقعاً به کنترل `request` نیاز دارید.

**`CoreSubscriber`** نسبت به `Subscriber` ساده:

- `currentContext()` برای Context propagation؛
- hookهای داخلی Reactor برای tracking و fusion.

هنگام custom lift:

- **`request` را forward کنید** — downstream چقدر خواست، upstream همان را بگیرید (یا منطق backpressure خود را شفاف document کنید)؛
- **`cancel` را propagate کنید** — resource و callback legacy را آزاد کنید؛
- **`onNext` null ممنوع** — مطابق spec.

---

## ۲۶.۴ Adapter برای APIهای callback و push

### `Flux.create` / `Mono.create`

برای SDK که listener دارد:

```java
Flux<Event> events = Flux.create(sink -> {
    EventListener listener = e -> sink.next(e);
    client.addListener(listener);
    sink.onDispose(() -> client.removeListener(listener));
    sink.onCancel(() -> client.removeListener(listener));
}, FluxSink.OverflowStrategy.BUFFER);
```

| OverflowStrategy | رفتار |
|------------------|--------|
| `ERROR` | بدون backpressure از SDK — fail سریع |
| `BUFFER` | صف نامحدود — خطر OOM |
| `DROP` / `LATEST` | برای telemetry قابل قبول |

ترجیحاً **Backpressure-aware** طراحی کنید: فقط وقتی `sink.requestedFromDownstream() > 0` از SDK بخوانید.

### `Sinks` برای push از چند Thread

```java
Sinks.Many<String> sink = Sinks.many().multicast().onBackpressureBuffer();

sink.tryEmitNext("hello");
Flux<String> flux = sink.asFlux();
```

برای Hot stream از فصل ۱۶ استفاده کنید؛ `tryEmit*` نتیجه را چک کنید (`EmitResult.FAIL_OVERFLOW`).

---

## ۲۶.۵ Bridge از `Future` و `CompletableFuture`

### تبدیل به `Mono`

```java
Mono<User> user = Mono.fromFuture(userRepository.findByIdAsync(id));

Mono<String> legacy = Mono.fromFuture(() ->
    CompletableFuture.supplyAsync(() -> blockingLookup(id))
);
```

**هرگز** داخل `fromFuture` کار Blocking سنگین روی Event Loop نگذارید — `supplyAsync` بدون Executor ممکن است از `ForkJoinPool` استفاده کند؛ برای Blocking صریح `boundedElastic` (بخش بعد) بهتر است.

### `Mono` به `CompletableFuture`

```java
CompletableFuture<User> cf = userMono.toFuture();
// یا با timeout
CompletableFuture<User> cf2 = userMono
    .timeout(Duration.ofSeconds(2))
    .toFuture();
```

در مرز Blocking (مثلاً controller servlet)، `toFuture().get()` هنوز Thread را block می‌کند — در WebFlux از reactive return type استفاده کنید.

### ترکیب چند Future

```java
Mono<Tuple2<A, B>> both = Mono.zip(
    Mono.fromFuture(futureA),
    Mono.fromFuture(futureB)
);
```

---

## ۲۶.۶ Wrap کردن API Blocking روی `boundedElastic`

```java
Mono<Report> report = Mono.fromCallable(() -> jdbcReportDao.load(id))
    .subscribeOn(Schedulers.boundedElastic())
    .timeout(Duration.ofSeconds(10));
```

| قانون | دلیل |
|-------|------|
| فقط `boundedElastic` (یا pool اختصاصی) | Event loop Netty block نشود |
| `timeout` / `cancel` | Thread pool و connection leak نشود |
| `fromCallable` نه `just(call())` | `call()` قبل از subscribe اجرا نشود |
| اندازهٔ pool elastic را monitor کنید | queue بی‌پایان = latency انفجاری |

```java
Mono<Result> withCancel = Mono.create(sink -> {
    Future<Result> f = executor.submit(() -> slowApi());
    sink.onCancel(() -> f.cancel(true));
    try {
        sink.success(f.get(5, TimeUnit.SECONDS));
    } catch (Exception e) {
        sink.error(e);
    }
}).subscribeOn(Schedulers.boundedElastic());
```

BlockHound (فصل ۲۹) باید روی Threadهای Netty هیچ `jdbc`/`sleep` نشان ندهد.

---

## ۲۶.۷ Adapter بین کتابخانه‌ها (RxJava ↔ Reactor)

```java
Publisher<String> bridge = RxJava2Adapter.flowableToFlux(rxFlowable);
```

هر Adapter معمولاً **fusion را قطع** می‌کند و latency کمی اضافه می‌کند — در مرز ماژول قابل قبول است، نه داخل inner loop هر رویداد.

---

## ۲۶.۸ اشتباهات رایج Custom Operator

- فراموش کردن `onSubscribe` قبل از هر signal دیگر.
- `request(Long.MAX_VALUE)` بی‌قید در wrapper — OOM downstream.
- نگه داشتن reference به `Sink` بعد از complete — leak حافظه.
- double subscribe روی Hot source بدون `refCount` / multicast.
- side effect در Assembly (`map(x -> db.insert(x))` بدون defer).

---

## ۲۶.۹ چک‌لیست قبل از merge

- [ ] تست `StepVerifier` با cancel وسط sequence
- [ ] `Context` در lift forward شده؟
- [ ] Blocking فقط روی elastic با timeout
- [ ] Overflow strategy برای push SDK document شده
- [ ] code review: آیا `handle` کافی نبود؟

---

## ۲۶.۱۰ جمع‌بندی

بیشتر نیازها با **compose** برطرف می‌شود؛ **lift** و **CoreSubscriber** برای کنترل دقیق Subscription و fusion است. **create** / **Sink** پل callback به Reactive Streams است؛ **fromFuture** / **toFuture** مرز async JDK. Blocking legacy فقط با **boundedElastic**، cancel و observability — نه روی Event Loop.

---

[← قبلی](25-operator-internals-and-fusion.md) | [فهرست](00-README.md) | [بعدی →](27-reactive-architecture-patterns.md)
