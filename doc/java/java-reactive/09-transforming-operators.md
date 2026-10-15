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


# ۹. Operatorهای تبدیل و فیلتر

**هدف یادگیری:** Operator (عملگر)های تبدیل مقدار (`map`، `flatMap`، `concatMap`، `switchMap`) و فیلتر/برش (`filter`، `take`، `skip`، `distinct`) را در Project Reactor بشناسید؛ تفاوت «یک به یک» در برابر «یک به چند» و تأثیر هم‌زمانی در `flatMap` را توضیح دهید؛ و از `cast` / `ofType`، `transform` / `as` برای ماژولار کردن Pipeline استفاده کنید.

**پیش‌نیاز:** [فصل ۸](08-creating-publishers.md) — ساخت `Flux` / `Mono`؛ [فصل ۲](02-mental-model-streams-over-time.md) — سیگنال `onNext` / `onComplete` / `onError`.

**خروجی پایان فصل:** برای یک سناریو انتخاب می‌کنید `map` کافی است یا `flatMap`؛ می‌دانید `concatMap` ترتیب را حفظ می‌کند و `switchMap` فقط آخرین inner را نگه می‌دارد؛ و Pipeline فیلتر/برش را بدون از دست دادن قرارداد Reactive می‌نویسید.

---

## ۹.۱ `map` — تبدیل هم‌زمان یک به یک

`map` هر `onNext` ورودی را به **یک** مقدار خروجی تبدیل می‌کند؛ inner Publisher نمی‌سازد.

```java
Flux.just("a", "bb", "ccc")
    .map(String::length)
    .subscribe(System.out::println); // 1, 2, 3
```

| ویژگی | `map` |
|--------|--------|
| نسبت ورود/خروج | ۱ → ۱ |
| Async | خیر (مگر خود تابع blocking باشد — anti-pattern) |
| Backpressure (فشار معکوس) | همان نرخ upstream |

> **دام رایج:** داخل `map` فراخوانی blocking (JDBC، `Thread.sleep`) — Thread تولیدکننده را قفل می‌کند؛ برای I/O از `flatMap` + `subscribeOn` روی Scheduler مناسب است (فصل ۱۴).

---

## ۹.۲ `flatMap`، `concatMap`، `switchMap` — یک به چند

وقتی هر item باید **Publisher جدید** (مثلاً `Mono` از WebClient) تولید کند، از خانوادهٔ `flatMap` استفاده می‌کنید.

```java
Flux.just(1, 2, 3)
    .flatMap(i -> Flux.range(i, 2)) // هر i → چند onNext
    .subscribe(System.out::print);   // ترتیب merge شده نامشخص
```

| Operator | رفتار inner | هم‌زمانی inner | ترتیب خروجی |
|----------|-------------|----------------|-------------|
| **`flatMap`** | همه innerها merge | پیش‌فرض: نامحدود (`256` prefetch) | **حفظ نمی‌شود** |
| **`concatMap`** | یک inner تا complete، بعد بعدی | ۱ (sequential) | **حفظ می‌شود** |
| **`switchMap`** | inner جدید → cancel قبلی | فقط آخرین فعال | فقط آخرین منبع |

```java
// جستجوی تایپ‌اhead: فقط آخرین query مهم است
Flux.just("java", "reactor", "flux")
    .switchMap(q -> searchService.search(q)) // inner قبلی cancel
    .subscribe(System.out::println);
```

### وقتی هم‌زمانی `flatMap` مهم است

- **Throughput بالا:** `flatMap(fn, concurrency)` یا `flatMap(fn, concurrency, prefetch)` — مثلاً ۳۲ درخواست HTTP هم‌زمان.
- **فشار به downstream:** concurrency بالا بدون Backpressure مناسب → صف یا خطای overflow (فصل ۱۳).
- **Side effect:** هر inner ممکن است subscribe جدا داشته باشد؛ لغو upstream باید همه innerها را dispose کند.

```java
ids.flatMap(id -> repository.findById(id), 16)
   .subscribe(dto -> ...);
```

> **قاعدهٔ انگشت:** ترتیب پاسخ مهم است → `concatMap`؛ فقط آخرین نتیجه → `switchMap`؛ حداکثر موازی‌سازی با قبول shuffle → `flatMap`.

---

## ۹.۳ فیلتر و برش: `filter`، `take`، `skip`، `distinct`

```java
Flux.range(1, 10)
    .filter(n -> n % 2 == 0)
    .take(2)
    .subscribe(System.out::println); // 2, 4
```

| Operator | نقش |
|----------|-----|
| `filter(Predicate)` | رد itemهای ناخواسته |
| `take(n)` / `take(Duration)` | حداکثر n item یا مدت |
| `skip(n)` / `skip(Duration)` | رد اولیه |
| `distinct()` / `distinct(keyFn)` | حذف تکرار (حافظهٔ key) |

`takeUntil` / `takeWhile` برای قطع بر اساس شرط؛ `skipUntil` برای شروع بعد از رویداد.

> **دام:** `distinct()` روی جریان نامتناهی بدون bound → رشد حافظه؛ برای پنجرهٔ زمانی `window` + distinct محلی (فصل ۱۵).

---

## ۹.۴ `cast` و `ofType`

وقتی `Flux<?>` یا سلسله‌مراتب نوع دارید:

```java
Flux<?> mixed = Flux.just(1, "two", 3.0);

mixed.ofType(Integer.class)  // فقط Integer؛ بقیه drop
     .subscribe(System.out::println);

mixed.cast(Number.class)     // ClassCastException روی mismatch
     .subscribe(...);
```

| | `ofType` | `cast` |
|---|----------|--------|
| item نامناسب | نادیده | `onError` |
| کاربرد | فیلتر نوع امن | وقتی نوع تضمین شده |

---

## ۹.۵ `transform` و `as` — استخراج Pipeline

```java
Function<Flux<String>, Flux<String>> trimAndUpper =
    f -> f.map(String::trim).map(String::toUpperCase);

Flux.just("  a ", " b")
    .transform(trimAndUpper)
    .subscribe(System.out::println);
```

- **`transform`:** برای `Flux` → `Flux` (یا `Mono` → `Mono` با overload).
- **`as`:** تبدیل به نوع دیگر (مثلاً `toIterable()`، adapterهای سفارشی).

این الگو Operatorهای تکراری را در یک تابع واحد جمع می‌کند بدون nested subscribe.

---

## ۹.۶ `flatMap` در `Mono`

```java
Mono<UserId> userId = Mono.just(new UserId("u1"));

Mono<User> user = userId.flatMap(id -> userRepository.findById(id));
// اگر findById Mono برگرداند، flatMap یک سطح flatten می‌کند
```

`map` اینجا `Mono<Mono<User>>` می‌ساخت؛ `flatMap` → `Mono<User>`.

---

## ۹.۷ Marble ذهنی (خلاصه)

```text
map:     1--2--3  →  10-20-30
flatMap: 1--2     →  1a-1b-2a-2b  (ترتیب interleave)
concatMap: 1--2   →  1a-1b----2a-2b
switchMap: 1--2--3 سریع → فقط inner مربوط به 3 کامل می‌شود
```

---

## ۹.۸ جمع‌بندی و دام‌ها

| دام | اصلاح |
|-----|--------|
| `flatMap` بی‌حد روی هزار id | `concurrency` + timeout |
| `switchMap` برای پرداخت/تراکنش | ممکن است inner cancel شود — idempotent طراحی کنید |
| `distinct` روی stream بی‌پایان | bound یا TTL |
| blocking در `map` | `publishOn` + boundedElastic (فصل ۱۴) |

---

[← قبلی](08-creating-publishers.md) | [فهرست](00-README.md) | [بعدی →](10-subscription-cold-hot-and-cancellation.md)
