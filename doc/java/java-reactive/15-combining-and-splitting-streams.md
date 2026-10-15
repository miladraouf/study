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


# ۱۵. ترکیب و شکستن جریان‌ها

**هدف یادگیری:** Operatorهای ترکیب — `zip`، `zipWith`، `merge`، `mergeSequential`، `concat`، `combineLatest`، `withLatestFrom` — و `flatMapMany` را برای `Mono` → `Flux` به‌کار ببرید؛ مبانی `window`، `buffer` و `groupBy` را بدانید؛ و بفهمید **ترتیب** در کدام ترکیب حفظ می‌شود.

**پیش‌نیاز:** [فصل ۱۴](14-schedulers-subscribeon-publishon.md)؛ [فصل ۹](09-transforming-operators.md) — `flatMap` / `concatMap`.

**خروجی پایان فصل:** برای دو stream مستقل روش merge در برابر zip را انتخاب می‌کنید؛ جریان را window/buffer/groupBy برای batch یا partition می‌شکنید.

---

## ۱۵.۱ `concat` — پشت سر هم، ترتیب ثابت

```java
Flux<String> ab = Flux.concat(
    Flux.just("a", "b"),
    Flux.just("c")
);
// a, b, c — اولی complete بعد دومی
```

معادل `concatMap(x -> x)` روی `Flux<Flux<T>>`. **ترتیب کامل** بین منابع.

---

## ۱۵.۲ `merge` — interleave هم‌زمان

```java
Flux.merge(
    Flux.interval(Duration.ofMillis(100)).map(i -> "A" + i).take(3),
    Flux.interval(Duration.ofMillis(150)).map(i -> "B" + i).take(3)
).subscribe(System.out::println);
```

| | `concat` | `merge` |
|---|----------|---------|
| هم‌زمانی | خیر (sequential) | بله |
| ترتیب بین source | حفظ | **interleave** |

---

## ۱۵.۳ `mergeSequential` — merge با ترتیب منطقی

innerها مثل merge subscribe می‌شوند ولی **خروجی** به ترتیب index source merge می‌شود — وسط بین throughput و ordering.

---

## ۱۵.۴ `zip` / `zipWith` — جفت از هر stream

```java
Flux<String> names = Flux.just("Ali", "Sara");
Flux<Integer> ages = Flux.just(30, 25);

Flux<String> paired = Flux.zip(names, ages, (n, a) -> n + ":" + a);
// Ali:30, Sara:25
```

وقتی یکی کوتاه‌تر تمام شود، zip **complete** — بقیهٔ stream بلند truncate.

```java
monoZip = Mono.zip(userMono, configMono, UserView::new);
```

---

## ۱۵.۵ `combineLatest` — آخرین از هر طرف

هر time یکی emit کند، **آخرین** value از همهٔ sourceها combine می‌شود.

```java
Flux.combineLatest(
    priceFlux,
    taxRateFlux,
    (p, r) -> p * (1 + r)
);
```

مناسب: UI derived state؛ نامناسب: audit دقیق هر tick اگر combineLatest جفت‌های میانی skip کند.

---

## ۱۵.۶ `withLatestFrom` — main + snapshot auxiliary

```java
clickFlux.withLatestFrom(positionFlux, (click, pos) -> click + "@" + pos);
```

فقط وقتی **main** (click) emit کند، آخرین `position` ضمیمه می‌شود — برعکس combineLatest که هر طرف trigger است.

---

## ۱۵.۷ `flatMapMany` — `Mono` به `Flux`

```java
Mono<UserId> idMono = Mono.just(new UserId("1"));

Flux<Order> orders = idMono.flatMapMany(id -> orderRepository.findByUser(id));
```

`flatMap` → `Mono<Order>` اولین؛ `flatMapMany` → کل `Flux<Order>`.

---

## ۱۵.۸ `buffer` — دسته‌ای کردن

```java
Flux.range(1, 10)
    .buffer(3)
    .subscribe(list -> System.out.println(list));
// [1,2,3], [4,5,6], ...
```

| overload | معنی |
|----------|------|
| `buffer(maxSize)` | n item |
| `buffer(Duration)` | پنجرهٔ زمانی |
| `buffer(boundaryFlux)` | هر signal مرز batch |

> حافظه: هر buffer یک `List` — maxSize و duration را bound کنید.

---

## ۱۵.۹ `window` — sub-stream

```java
Flux.range(1, 9)
    .window(3)
    .flatMap(win -> win.collectList())
    .subscribe(System.out::println);
```

هر window یک `Flux` جدا — برای پردازش chunk با complete جدا.

---

## ۱۵.۱۰ `groupBy` — partition keyed

```java
Flux<Transaction> tx = ...;

tx.groupBy(Transaction::getAccountId)
  .flatMap(group -> group.reduce(BigDecimal.ZERO, Transaction::amount))
  .subscribe();
```

هر key یک **Hot** nested flux — `groupBy` inner را cache می‌کند؛ key cardinality بالا → memory.

---

## ۱۵.۱۱ جدول انتخاب ترتیب

| نیاز | Operator |
|------|----------|
| A تمام سپس B | `concat` |
| سریع‌ترین interleave | `merge` |
| interleave ولی ordered per source | `mergeSequential` |
| tuple هر index | `zip` |
| derived از latest | `combineLatest` / `withLatestFrom` |

---

## ۱۵.۱۲ دام‌ها

- `zip` با rate نامتعادل → starvation یک طرف
- `merge` روی ordered log → reorder bug
- `groupBy` با million key → OOM
- `buffer` unbounded time بدون flush → latency

---

## ۱۵.۱۳ جمع‌بندی

ترکیب streamها قرارداد **زمان و ترتیب** جدید می‌سازد؛ قبل از merge از SLA ترتیب بپرسید؛ split (`window`/`groupBy`) برای scale-out منطقی است ولی state دارد.

---

[← قبلی](14-schedulers-subscribeon-publishon.md) | [فهرست](00-README.md) | [بعدی →](16-sinks-and-multicast.md)
