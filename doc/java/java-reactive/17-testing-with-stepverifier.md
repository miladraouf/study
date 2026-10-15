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


# ۱۷. تست با StepVerifier

**هدف یادگیری:** وابستگی `reactor-test` را اضافه کنید؛ با `StepVerifier` رفتار `Mono` / `Flux` را به‌صورت declarative (اعلامی) assert (تأیید) کنید؛ برای Operatorهای وابسته به زمان از `withVirtualTime` استفاده کنید؛ و سناریوهای cancel، خطا و backpressure (فشار معکوس) را پوشش دهید.

**پیش‌نیاز:** [فصل ۱۶](16-sinks-and-multicast.md) — Sinks و multicast؛ آشنایی با `subscribe` و سیگنال‌های Reactive.

**خروجی پایان فصل:** برای سرویس Reactive واحد تست می‌نویسید که بدون `Thread.sleep` واقعی، ترتیب `onNext` / `onComplete` / `onError` و زمان‌بندی را قابل تکرار verify (بررسی) می‌کند.

---

## ۱۷.۱ وابستگی `reactor-test`

`StepVerifier` در artifact جدا از `reactor-core` است؛ فقط در scope تست قرار دهید.

```xml
<dependency>
  <groupId>io.projectreactor</groupId>
  <artifactId>reactor-test</artifactId>
  <scope>test</scope>
</dependency>
```

Gradle:

```kotlin
testImplementation("io.projectreactor:reactor-test")
```

> **نکته:** نسخهٔ `reactor-test` را با `reactor-core` هم‌تراز نگه دارید تا API یکسان بماند.

---

## ۱۷.۲ الگوی پایه: `create`، `expectNext`، `verify`

`StepVerifier.create(publisher)` یک Consumer (مصرف‌کننده) تست می‌سازد که انتظارات را به ترتیب اعمال می‌کند؛ در پایان `verify()` (یا `verify(Duration)`) subscribe را انجام می‌دهد و timeout (مهلت) را enforce (اجرا) می‌کند.

```java
@Test
void monoCompletesWithValue() {
    Mono<String> mono = Mono.just("ok");

    StepVerifier.create(mono)
        .expectNext("ok")
        .expectComplete()
        .verify();
}
```

برای `Flux`:

```java
StepVerifier.create(Flux.just(1, 2, 3))
    .expectNext(1, 2, 3)
    .expectComplete()
    .verify();
```

| متد | کاربرد |
|-----|--------|
| `expectNext(T...)` | مقادیر متوالی `onNext` |
| `expectNextCount(n)` | فقط تعداد |
| `expectComplete()` | پایان موفق |
| `expectError()` / `expectError(Class)` | خطا |
| `thenCancel()` | لغو subscription بعد از مرحلهٔ قبل |

---

## ۱۷.۳ خطا و نوع exception

```java
Mono<Integer> failing = Mono.error(new IllegalStateException("bad"));

StepVerifier.create(failing)
    .expectErrorMatches(e -> e instanceof IllegalStateException
        && e.getMessage().contains("bad"))
    .verify();
```

برای پیام دقیق:

```java
.expectErrorSatisfies(e -> assertThat(e).isInstanceOf(IllegalArgumentException.class))
```

---

## ۱۷.۴ `assertNext` و assert سفارشی

وقتی equality ساده کافی نیست:

```java
StepVerifier.create(userService.findById(1L))
    .assertNext(user -> {
        assertThat(user.getId()).isEqualTo(1L);
        assertThat(user.getEmail()).contains("@");
    })
    .expectComplete()
    .verify();
```

`consumeNextWith(Consumer)` در نسخه‌های جدیدتر معادل رایج است؛ هر دو یک Consumer روی یک `onNext` اجرا می‌کنند.

---

## ۱۷.۵ `thenCancel` — تست لغو و backpressure

```java
StepVerifier.create(Flux.interval(Duration.ofMillis(10)))
    .expectNext(0L)
    .thenCancel()
    .verify();
```

پس از `thenCancel`، upstream نباید `onComplete` بفرستد مگر قرارداد Operator خلاف آن باشد؛ برای Hot source (منبع داغ) مطمئن شوید dispose واقعاً propagate (منتشر) می‌شود.

---

## ۱۷.۶ `withVirtualTime` — زمان مجازی

Operatorهایی مثل `delayElements`، `interval`، `timeout` در تست واقعی کند می‌شوند. `StepVerifier.withVirtualTime(() -> publisher)` Scheduler (زمان‌بند) را با `VirtualTimeScheduler` جایگزین می‌کند.

```java
@Test
void delayElementsUsesVirtualTime() {
    Flux<String> delayed = Flux.just("a", "b")
        .delayElements(Duration.ofDays(1));

    StepVerifier.withVirtualTime(() -> delayed)
        .expectSubscription()
        .expectNoEvent(Duration.ofDays(1))
        .expectNext("a")
        .thenAwait(Duration.ofDays(1))
        .expectNext("b")
        .expectComplete()
        .verify();
}
```

| متد | معنی |
|-----|------|
| `thenAwait(duration)` | جلو بردن ساعت مجازی |
| `expectNoEvent(duration)` | در بازه هیچ سیگنالی نباشد |

> **دام:** فراموش کردن `withVirtualTime` روی `interval` → تست flaky (ناپایدار) با timeout واقعی.

---

## ۱۷.۷ `StepVerifierOptions` و initial request

برای شبیه‌سازی درخواست اولیهٔ backpressure:

```java
StepVerifier.create(flux, StepVerifierOptions.create()
        .initialRequest(0))  // فقط subscribe، بدون demand
    .expectSubscription()
    .expectNoEvent(Duration.ofSeconds(1))
    .thenRequest(2)
    .expectNext(1, 2)
    .thenCancel()
    .verify();
```

`checkUnderflow()` در سناریوهای پیشرفته overflow/underflow را detect (کشف) می‌کند.

---

## ۱۷.۸ تست Operatorهای زمان‌دار

```java
Mono<String> slow = Mono.just("x")
    .delayElement(Duration.ofSeconds(5))
    .timeout(Duration.ofSeconds(2));

StepVerifier.withVirtualTime(() -> slow)
    .expectSubscription()
    .thenAwait(Duration.ofSeconds(5))
    .expectError(TimeoutException.class)
    .verify();
```

برای `cache`، `replay`، `sample` نیز همان الگو: زمان مجازی + `thenAwait` دقیق.

---

## ۱۷.۹ تست سرویس با `StepVerifier` در مقابل Mock

| رویکرد | مناسب وقتی |
|--------|------------|
| `StepVerifier` روی Publisher برگشتی | قرارداد stream (ترتیب، خطا، cancel) |
| `@Mock` + `when(...).thenReturn(Mono.just(...))` | isolation (جداسازی) لایهٔ همکار |
| `@SpringBootTest` + `WebTestClient` | integration (یکپارچه) WebFlux (فصل ۱۹) |

ترکیب رایج: mock repository → سرویس واقعی → `StepVerifier.create(service.load())`.

---

## ۱۷.۱۰ جمع‌بندی

- همیشه `verify()` یا `verify(Duration)` را صدا بزنید؛ بدون آن assertion اجرا نمی‌شود.
- زمان‌دار → `withVirtualTime`؛ blocking واقعی در unit test Reactive anti-pattern است.
- `thenCancel` برای memory leak و dispose chain ضروری است.

---

[← قبلی](16-sinks-and-multicast.md) | [فهرست](00-README.md) | [بعدی →](18-context-propagation.md)
