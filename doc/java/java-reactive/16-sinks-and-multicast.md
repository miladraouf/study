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


# ۱۶. Sink و Multicast

**هدف یادگیری:** API **`Sinks`** در Reactor — `Sinks.Many` و `Sinks.One` — را برای bridge کردن callback/imperative به Reactive به‌کار ببرید؛ تفاوت **unicast**، **multicast** و **replay** را بدانید؛ handlerهای **emit failure** را handle کنید؛ جایگزینی `Processor` قدیمی؛ نکات **thread-safety**؛ و use case اتصال API مبتنی بر callback.

**پیش‌نیاز:** [فصل ۱۵](15-combining-and-splitting-streams.md)؛ [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) — Hot و connect.

**خروجی پایان فصل:** یک Sink multicast با backpressure مناسب می‌سازید؛ emit از thread callback را بدون race انجام می‌دهید؛ و می‌دانید چرا `tryEmitNext` نتیجهٔ `EmitResult` برمی‌گرداند.

---

## ۱۶.۱ چرا Sink؟

کد imperative (listener، JMS callback، GUI event) **push** می‌کند؛ Reactor **Publisher** می‌خواهد. `Sinks` نقطهٔ imperativ → reactive است.

```java
Sinks.Many<String> sink = Sinks.many().multicast().onBackpressureBuffer();

Flux<String> flux = sink.asFlux();

flux.subscribe(s -> System.out.println("A: " + s));
flux.subscribe(s -> System.out.println("B: " + s));

sink.tryEmitNext("hello");
```

---

## ۱۶.۲ `Sinks.One` در برابر `Sinks.Many`

| نوع | emit | typical |
|-----|------|---------|
| `Sinks.One<T>` | یک value یا terminal | تک‌نتیجهٔ async task |
| `Sinks.Many<T>` | sequence | event bus، stream |

```java
Sinks.One<User> result = Sinks.one();
Mono<User> mono = result.asMono();

// later on callback thread:
result.tryEmitValue(user);
// or tryEmitEmpty(), tryEmitError(t)
```

---

## ۱۶.۳ Unicast، Multicast، Replay

```java
// فقط یک subscriber — دومی error
Sinks.many().unicast().onBackpressureBuffer();

// چند subscriber — Hot
Sinks.many().multicast().onBackpressureBuffer();

// subscriber جدید history می‌گیرد
Sinks.many().replay().limit(10);
Sinks.many().replay().all(); // مراقب memory
```

| مدل | subscriber دوم |
|-----|------------------|
| unicast | رد (یا جایگزین با directBestEffort) |
| multicast | فقط از emit بعدی (مگر replay) |
| replay | آخرین n یا همه |

---

## ۱۶.۴ Emit و `EmitResult`

emit **non-blocking** و thread-safe است؛ نتیجه را چک کنید:

```java
EmitResult r = sink.tryEmitNext(event);
if (r.isFailure()) {
    if (r == EmitResult.FAIL_OVERFLOW) {
        metrics.increment("sink.overflow");
    }
    // FAIL_CANCELLED, FAIL_TERMINATED, ...
}
```

| نتیجه | اقدام |
|--------|--------|
| OK | — |
| FAIL_OVERFLOW | backpressure / drop policy |
| FAIL_TERMINATED | Sink complete/error شده |
| FAIL_ZERO_SUBSCRIBER | هنوز کسی subscribe نکرده (بسته به spec) |

برای block تا موفقیت (با احتیاط):

```java
sink.emitNext(value, EmitFailureHandler.busyLooping(Duration.ofSeconds(1)));
```

---

## ۱۶.۵ `tryEmit*` در برابر `emit*`

- **`tryEmit*`** — فوری، `EmitResult`
- **`emit*`** — با `EmitFailureHandler` (retry، busy loop)

در callback سریع، prefer `tryEmit` + metric روی failure.

---

## ۱۶.۶ جایگزین `Processor`

`UnicastProcessor` / `EmitterProcessor` قدیمی → **`Sinks`**:

- قرارداد emit صریح
- overflow strategy یکپارچه
- lifecycle واضح‌تر (`tryEmitComplete` / `tryEmitError`)

Migration: یک Sink + `asFlux()` به‌جای extend Processor.

---

## ۱۶.۷ Thread-safety

- **`tryEmitNext`** از هر Thread قابل فراخوانی است.
- چند thread هم‌زمان emit → ordering **تضمین total نیست** مگر serialize کنید.
- complete/error باید **یک بار** terminal شود.

```java
// serialize اگر ordering مهم است
Sinks.Many<String> sink = Sinks.many().multicast().onBackpressureBuffer();
Object lock = new Object();
void safeEmit(String e) {
    synchronized (lock) {
        sink.tryEmitNext(e);
    }
}
```

---

## ۱۶.۸ Use case: bridge Callback API

```java
public Flux<Message> messages() {
    Sinks.Many<Message> sink = Sinks.many().multicast().onBackpressureBuffer(1024);

    legacyClient.registerListener(msg -> {
        EmitResult r = sink.tryEmitNext(msg);
        if (r.isFailure()) handle(r);
    });

    return sink.asFlux()
        .doOnCancel(() -> legacyClient.unregister())
        .doOnTerminate(() -> legacyClient.unregister());
}
```

- bound buffer برای burst
- `doOnCancel` برای cut resource

---

## ۱۶.۹ `directAllOrNothing` و backpressure

Reactor چند flavor دارد:

```java
Sinks.many().multicast().directAllOrNothing(); // همه subscribers ready یا emit fail
Sinks.many().multicast().onBackpressureBuffer(256);
```

`direct*` سخت‌گیرتر — latency کمتر، reject بیشتر.

---

## ۱۶.۱۰ دام‌ها

| دام | پیامد |
|-----|--------|
| replay().all() روی stream بی‌پایان | OOM |
| emit بدون handler overflow | silent drop یا crash |
| unicast + دو subscriber | خطا |
| فراموش complete در shutdown | subscriber hang |

---

## ۱۶.۱۱ جمع‌بندی

Sink **درگاه imperative** به Flux/Mono است؛ multicast/replay قرارداد Hot را شفاف می‌کند؛ همیشه `EmitResult` و backpressure را در طراحی callback داشته باشید.

---

[← قبلی](15-combining-and-splitting-streams.md) | [فهرست](00-README.md) | [بعدی →](17-testing-with-stepverifier.md)
