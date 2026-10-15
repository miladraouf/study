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


# ۱۰. Subscription، Cold/Hot و Cancellation

**هدف یادگیری:** تفاوت Publisher **Cold** (سرد) و **Hot** (داغ) را در timeline و منابع بفهمید؛ `ConnectableFlux` با `publish`، `refCount` و `autoConnect` را برای اشتراک‌گذاری upstream به‌کار ببرید؛ و با `Disposable`، `dispose` / `cancel` بدانید چه بر سر upstream و inner sequenceها می‌آید.

**پیش‌نیاز:** [فصل ۹](09-transforming-operators.md) — Operatorها؛ [فصل ۵](05-reactive-streams-specification.md) — `Subscription` و `request(n)`.

**خروجی پایان فصل:** برای یک منبع داده تشخیص می‌دهید Cold است یا Hot؛ Connectable را درست connect می‌کنید؛ و هنگام cancel انتظار dispose شدن side effect و توقف تولید را دارید.

---

## ۱۰.۱ Cold — یک sequence تازه به ازای هر Subscriber

**Cold Publisher** برای هر `subscribe` منبع را **از نو** اجرا می‌کند؛ timeline مشترک ندارید.

```java
Flux<Integer> cold = Flux.defer(() -> {
    System.out.println("source started");
    return Flux.range(1, 3);
});

cold.subscribe(i -> System.out.println("A: " + i));
cold.subscribe(i -> System.out.println("B: " + i));
// "source started" دو بار — هر subscriber جدا
```

| Cold | Hot |
|------|-----|
| `Flux.just`، `fromIterable`، `defer`، بیشتر `Mono` | socket زنده، کلیک UI، ticker |
| هر subscriber کل داده را (دوباره) می‌گیرد | subscriber دیررس فقط **از این به بعد** |
| side effect ممکن است تکرار شود | یک timeline مشترک |

> **مدل ذهنی:** Cold مثل **پخش فیلم روی demand**؛ Hot مثل **پخش زندهٔ رادیو**.

---

## ۱۰.۲ Hot — timeline مشترک

```java
Flux<Long> hot = Flux.interval(Duration.ofMillis(100)).take(5);
// subscriber اول: 0,1,2,3,4
// subscriber دوم (نیمهٔ راه): شاید فقط 3,4
```

بدون connect/multicast، interval از لحظهٔ subscribe شروع می‌شود — برای «broadcast واقعی» باید upstream را **یک بار** subscribe و به چند downstream پخش کنید.

---

## ۱۰.۳ `ConnectableFlux`: `publish`، `refCount`، `autoConnect`

```java
ConnectableFlux<Long> connectable =
    Flux.interval(Duration.ofSeconds(1))
        .publish();

connectable.subscribe(i -> System.out.println("sub1: " + i));
connectable.subscribe(i -> System.out.println("sub2: " + i));

Disposable connection = connectable.connect(); // یک upstream برای همه
// ...
connection.dispose(); // قطع مشترک
```

| API | رفتار |
|-----|--------|
| `publish()` | تا `connect()` هیچ upstream اجرا نمی‌شود |
| `refCount(n)` | بعد از n subscriber، connect؛ آخرین dispose → disconnect |
| `autoConnect(n)` | مثل refCount ولی reconnect خودکار سخت‌تر |

```java
Flux<Long> shared = Flux.interval(Duration.ofSeconds(1))
    .publish()
    .refCount(2); // وقتی دو subscriber باشد connect
```

> **دام:** `refCount(1)` + subscriber موقت → connect/disconnect پشت‌سرهم و فشار به منبع؛ برای ticker پایدار `autoConnect(1)` یا Sink (فصل ۱۶).

---

## ۱۰.۴ `Disposable` و `cancel`

```java
Disposable d = Flux.interval(Duration.ofMillis(50))
    .subscribe(
        System.out::println,
        err -> {},
        () -> System.out.println("complete")
    );

d.dispose(); // درخواست cancel
```

- **`Disposable.dispose()`** معادل unsubscribe در Reactor.
- **`Subscription.cancel()`** در سطح Reactive Streams (Reactor داخل dispose صدا می‌زند).

برای `Mono` / `Flux` زنجیره‌ای، dispose روی **آخرین** subscribe handle معمولاً کل زنجیره را به upstream propagate می‌کند.

---

## ۱۰.۵ وقتی cancel می‌زنید upstream چه می‌شود؟

1. **سیگنال:** downstream دیگر `request` نمی‌زند؛ upstream باید تولید را متوقف کند.
2. **Operatorهای async:** `flatMap` innerها را cancel می‌کند؛ `concatMap` inner فعلی را قطع می‌کند.
3. **منبع Cold:** thread یا HTTP connection آزاد می‌شود اگر Operator درست پیاده شده باشد.
4. **Hot connectable:** تا وقتی connection زنده است upstream ممکن است ادامه دهد — dispose connection لازم است.

```java
Flux<String> work = webClient.get()
    .uri("/stream")
    .retrieve()
    .bodyToFlux(String.class);

Disposable sub = work.subscribe();
sub.dispose(); // باید connection بسته شود — در غیر این صورت leak
```

> **اشتباه رایج:** subscribe بدون نگه‌داشتن `Disposable` در job طولانی — cancel imposible (فصل ۱۲).

---

## ۱۰.۶ `using` و پاک‌سازی منبع

```java
Flux.using(
    () -> openResource(),
    res -> Flux.fromIterable(read(res)),
    res -> res.close()
).subscribe(...);
```

با cancel یا complete، `close` فراخوانی می‌شود — الگوی مناسب Cold با resource.

---

## ۱۰.۷ Cold به Hot تبدیل کنید؟

| نیاز | راه |
|------|-----|
| چند consumer، یک بار خواندن DB | `cache()` / `share()` / `publish().refCount()` |
| replay برای تازه‌واردها | `replay(n)` یا `cache(Duration)` |
| bridge از callback | `Sinks` (فصل ۱۶) |

`share()` = `publish().refCount()` — Hot سبک بدون replay.

---

## ۱۰.۸ چک‌لیست Subscription

- [ ] آیا هر subscriber باید **همه** داده را ببیند؟ → Cold یا replay
- [ ] آیا side effect (insert، charge) **یک بار** باید باشد؟ → Hot + یک subscriber یا idempotent
- [ ] `Disposable` را در shutdown سرویس dispose می‌کنید؟
- [ ] Connectable بدون `connect` / `refCount` گیر نکرده؟

---

## ۱۰.۹ جمع‌بندی

Subscription قرارداد **زنده بودن** pipeline است؛ Cold/Hot تعیین می‌کند timeline و هزینهٔ duplicate work چیست؛ Cancellation بخشی از طراحی است نه «اختیاری».

---

[← قبلی](09-transforming-operators.md) | [فهرست](00-README.md) | [بعدی →](11-error-handling-and-retries.md)
