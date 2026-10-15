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


# ۸. ساخت Publisherها در Reactor

**هدف یادگیری:** factoryهای رایج **`just`**, **`empty`**, **`error`**, **`fromIterable`**, **`fromArray`**, **`range`**, **`defer`**, **`fromCallable`/`fromSupplier`** را بشناسید؛ تفاوت **`create`**، **`generate`** و **`push`** را بدانید؛ بدانید **`defer`** چرا per-subscribe مهم است؛ و دام‌های **`create`** (backpressure، cancel) را اجتناب کنید.

**پیش‌نیاز:** [فصل ۷](07-reactor-setup-mono-and-flux.md) — Mono/Flux و subscribe.

**خروجی پایان فصل:** برای سناریوهای دادهٔ ثابت، lazy و stateful مناسب‌ترین factory را انتخاب کنید.

---

## ۸.۱ جدول انتخاب سریع

| نیاز | API پیشنهادی |
|------|----------------|
| مقادیر ثابت | `just`, `fromArray`, `fromIterable` |
| بازهٔ عددی | `range` |
| بدون مقدار | `empty` |
| شکست فوری | `error` |
| اجرا هنگام subscribe | `defer`, `fromCallable` |
| state machine / demand-aware | `generate` |
| buffer/event loop (محدود) | `push` |
| bridge legacy callback | `create` (با احتیاط) |

---

## ۸.۲ just، empty، error

```java
Flux.just("a", "b");
Mono.empty();
Mono.error(new IllegalStateException("boom"));
```

`just` null قبول نمی‌کند — `NullPointerException` در ساخت.

---

## ۸.۳ fromIterable، fromArray، range

```java
Flux.fromIterable(List.of(1, 2, 3));
Flux.fromArray(new String[]{"x", "y"});
Flux.range(1, 10); // start, count — 1..10
```

برای مجموعهٔ finite در حافظه مناسب؛ backpressure از طرف Reactor مدیریت می‌شود.

---

## ۸.۴ defer و callable — lazy per subscribe

```java
AtomicInteger counter = new AtomicInteger();
Flux<Integer> sharedBad = Flux.just(counter.incrementAndGet()); // یک بار evaluate

Flux<Integer> perSub = Flux.defer(() ->
    Flux.just(counter.incrementAndGet())); // هر subscribe +1

perSub.subscribe(System.out::println); // 1
perSub.subscribe(System.out::println); // 2
```

**`Mono.fromCallable` / `Mono.fromSupplier`:** یک مقدار async/blocking را **موقع subscribe** تولید می‌کند — پایهٔ wrap کردن blocking repo (بعداً با scheduler).

```java
Mono.fromCallable(() -> repo.findById(id));
```

---

## ۸.۵ generate — state + demand

برای تولید sequential با **`SynchronousSink`** و رعایت `request`:

```java
Flux.generate(
    () -> 0,
    (state, sink) -> {
        if (state > 3) {
            sink.complete();
            return state;
        }
        sink.next(state);
        return state + 1;
    }
).subscribe(System.out::println);
```

**ترجیح** نسبت به `create` وقتی الگوی stateful و backpressure-friendly می‌خواهید.

---

## ۸.۶ push — multi-threaded emit محدود

برای queue یک‌مصرفه از یک producer thread (مثلاً listener) — **overflow** policy مهم است. برای مبتدی کمتر از `generate`/`Flux.create` با `onBackpressureBuffer` استفاده شود.

---

## ۸.۷ create — قدرتمند و خطرناک

```java
Flux.create(sink -> {
    sink.onRequest(n -> {
        for (long i = 0; i < n; i++) {
            if (sink.isCancelled()) return;
            sink.next("item-" + i);
        }
    });
}, FluxSink.OverflowStrategy.BUFFER);
```

**دام‌ها:**

- emit بدون توجه به `request` → نقض backpressure.
- نگه داشتن reference به `sink` بعد از cancel → leak.
- BUFFER بی‌حد → OOM تحت بار.

> **اشتباه رایج:** `Flux.create` برای هر چیز — اول `fromCallable` / `generate` / operator موجود را بررسی کنید.

---

## ۸.۸ create در برابر generate در برابر push

| API | backpressure | use case |
|-----|--------------|----------|
| `generate` | built-in sync | counter، parser token |
| `push` | با strategy | single producer thread |
| `create` | manual `onRequest` | API callback قدیمی |

---

## ۸.۹ مثال ترکیبی

```java
Mono.defer(() -> Mono.fromCallable(() -> loadConfig()))
    .flatMapMany(cfg -> Flux.fromIterable(cfg.getEndpoints()))
    .filter(ep -> ep.isEnabled())
    .subscribe(
        ep -> log.info("endpoint {}", ep.getUrl()),
        Throwable::printStackTrace
    );
```

---

## ۸.۱۰ جمع‌بندی

ساخت صحیح source پایهٔ operatorهای بعدی است. فصل بعد **Transforming operators** (`map`, `flatMap`, …) روی همین Publisherها کار می‌کند.

---

[← قبلی](07-reactor-setup-mono-and-flux.md) | [فهرست](00-README.md) | [بعدی →](09-transforming-operators.md)
