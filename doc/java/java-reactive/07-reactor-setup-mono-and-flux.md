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


# ۷. راه‌اندازی Reactor: Mono و Flux

**هدف یادگیری:** وابستگی **reactor-core** را با Maven/Gradle اضافه کنید؛ تفاوت **`Mono`** (۰..۱) و **`Flux`** (۰..N) را بشناسید؛ اولین pipeline با `map` / `filter` / `subscribe` بسازید؛ از **`log()`** برای debug استفاده کنید؛ و در یادگیری subscribe خالی نگذارید — **Consumer** صریح نشان دهید.

**پیش‌نیاز:** [فصل ۶](06-ecosystem-reactor-rxjava-mutiny-flow.md).

**خروجی پایان فصل:** یک برنامهٔ کوچک console که Flux را map/filter و با `subscribe` مصرف می‌کند و signalها را log می‌گیرد.

---

## ۷.۱ وابستگی‌ها

**Maven:**

```xml
<dependency>
  <groupId>io.projectreactor</groupId>
  <artifactId>reactor-core</artifactId>
  <version>3.6.10</version>
</dependency>
```

**Gradle (Kotlin DSL):**

```kotlin
implementation("io.projectreactor:reactor-core:3.6.10")
```

برای تست بعداً `reactor-test` (StepVerifier) اضافه می‌شود — در این فصل اختیاری.

---

## ۷.۲ Mono در برابر Flux

| نوع | تعداد عنصر | مثال کاربرد |
|-----|------------|-------------|
| `Mono<T>` | ۰ یا ۱ | یک رکورد DB، پاسخ HTTP |
| `Flux<T>` | ۰ تا N | لیست stream شده، رویداد Kafka |

```java
Mono<String> one = Mono.just("hello");
Mono<Void> emptyComplete = Mono.empty();

Flux<Integer> many = Flux.just(1, 2, 3);
Flux<Integer> zero = Flux.empty();
```

---

## ۷.۳ اولین pipeline

```java
import reactor.core.publisher.Flux;

public class FirstPipeline {
    public static void main(String[] args) {
        Flux.range(1, 5)
            .filter(n -> n % 2 == 0)
            .map(n -> n * 10)
            .log("demo")
            .subscribe(
                value -> System.out.println("onNext: " + value),
                err -> System.err.println("onError: " + err),
                () -> System.out.println("onComplete")
            );
    }
}
```

- **`filter` / `map`:** lazy تا subscribe.
- **`log()`:** signalهای Reactor را با نام مشخص چاپ می‌کند — برای یادگیری عالی است.

---

## ۷.۴ subscribe — هرگز در یادگیری خالی نگذارید

```java
// بد — خطا یا خروجی را نمی‌بینید
Flux.just(1).map(x -> x / 0).subscribe();

// خوب — Consumer خطا
Flux.just(1)
    .map(x -> x / 0)
    .subscribe(
        v -> {},
        e -> e.printStackTrace()
    );
```

overloadهای `subscribe` شامل `Consumer<? super T>`, `Consumer<? super Throwable>`, `Runnable onComplete` هستند.

---

## ۷.۵ Mono pipeline کوتاه

```java
Mono.just("user-42")
    .map(id -> "User:" + id)
    .flatMap(label -> Mono.fromCallable(() -> fetchFromDb(label))) // async بعداً
    .defaultIfEmpty("anonymous")
    .subscribe(System.out::println);
```

`flatMap` وقتی مرحلهٔ بعد `Mono`/`Flux` برمی‌گرداند (فصل‌های بعد عمیق‌تر).

---

## ۷.۶ مدل ذهنی cold

`Flux.just(1,2,3)` تا **subscribe** شود emit نمی‌کند. هر `subscribe` برای cold source معمولاً **اجرا از نو** است.

---

## ۷.۷ اشتباهات رایج

| اشتباه | پیامد |
|--------|--------|
| فراموش کردن subscribe | «کد کار نمی‌کند» |
| `block()` در reactive stack production بدون دلیل | از دست دادن non-blocking |
| map side-effect سنگین بدون scheduler | block روی event thread |

---

## ۷.۸ جمع‌بندی

Mono/Flux vocabulary اصلی دوره است. فصل بعد **ساخت Publisher** — `just`, `defer`, `generate` و دام‌های `create`.

---

## ۷.۹ چند overload دیگر subscribe

```java
Flux.just(1, 2).subscribe(); // فقط trigger — برای prod توصیه نمی‌شود
Flux.just(1).subscribe(v -> {}, e -> {}, () -> {}); // کامل
Flux.just(1).subscribe(new BaseSubscriber<Integer>() {
    @Override protected void hookOnSubscribe(Subscription s) { s.request(Long.MAX_VALUE); }
    @Override protected void hookOnNext(Integer value) { System.out.println(value); }
});
```

`BaseSubscriber` برای subclass با hookهای کنترل‌شده مفید است (فصل‌های پیشرفته).

---

## ۷.۱۰ چک‌لیست

- [ ] وابستگی reactor-core را اضافه کردم.
- [ ] تفاوت Mono و Flux را با مثال گفتم.
- [ ] pipeline با map/filter/log/subscribe اجرا شد.
- [ ] subscribe با handler خطا دارم.

---

[← قبلی](06-ecosystem-reactor-rxjava-mutiny-flow.md) | [فهرست](00-README.md) | [بعدی →](08-creating-publishers.md)
