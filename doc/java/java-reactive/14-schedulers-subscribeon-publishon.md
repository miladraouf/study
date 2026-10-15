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


# ۱۴. Scheduler: `subscribeOn` و `publishOn`

**هدف یادگیری:** Scheduler (زمان‌بند)های Reactor — `immediate`، `single`، `parallel`، `boundedElastic` — را بشناسید؛ تفاوت **`subscribeOn`** (کجا subscribe/upstream اجرا شود) و **`publishOn`** (کجا downstream اجرا شود) را با placement درست به‌کار ببرید؛ blocking را فقط روی `boundedElastic` wrap کنید؛ و مدل ذهنی «سیگنال روی کدام Thread» را برای debug داشته باشید.

**پیش‌نیاز:** [فصل ۱۳](13-backpressure-strategies.md)؛ [فصل ۱۲](12-everyday-pitfalls.md) — block روی Event Loop.

**خروجی پایان فصل:** برای pipeline blocking + CPU یک ترتیب `subscribeOn` / `publishOn` می‌چینید؛ می‌دانید چرا `parallel` برای `Thread.sleep` ممنوع است.

---

## ۱۴.۱ Scheduler چیست؟

Thread pool یا executor که Reactor برای **اجرای callback** (`onNext`، subscribe) استفاده می‌کند. پیش‌فرض: همان Thread که `subscribe` صدا زده شده (اغلب Netty Event Loop در WebFlux).

---

## ۱۴.۲ انواع رایج

| Scheduler | Thread | کاربرد |
|-----------|--------|--------|
| `immediate()` | همان caller | default؛ بدون hop |
| `single()` | یک thread مشترک | serialize کار سبک global |
| `parallel()` | N = cores | CPU-bound pure |
| `boundedElastic()` | pool با صف؛ thread cache | **blocking I/O**، JDBC، file |
| `fromExecutor` | سفارشی | ادغام با pool موجود |

```java
Schedulers.boundedElastic(); // max threads cap + queue — برای block کوتاه
```

> **هرگز** `parallel()` یا Netty loop را با blocking اشغال نکنید (فصل ۱۲).

---

## ۱۴.۳ `subscribeOn` — منبع از کجا subscribe شود

اولین `subscribeOn` (نزدیک به source) تعیین می‌کند **subscription و تولید upstream** روی کدام Scheduler باشد.

```java
Mono.fromCallable(() -> jdbcQuery())
    .subscribeOn(Schedulers.boundedElastic())
    .subscribe();
// subscribe() و query روی boundedElastic
```

چند `subscribeOn` → **اولین** (نزدیک source) غالب است برای کل upstream subscribe path.

---

## ۱۴.۴ `publishOn` — مصرف downstream روی Thread دیگر

```java
Flux.range(1, 100)
    .publishOn(Schedulers.parallel())
    .map(this::heavyCpu)
    .subscribe();
```

`publishOn` بعد از خودش operatorها را روی Scheduler جدید **schedule** می‌کند؛ upstream ممکن است هنوز روی thread قبلی signal بدهد تا handoff.

---

## ۱۴.۵ ترتیب ترکیبی رایج

```java
return Flux.fromIterable(ids)
    .subscribeOn(Schedulers.boundedElastic())   // read/list blocking
    .publishOn(Schedulers.parallel())           // map CPU
    .map(this::transform)
    .publishOn(Schedulers.boundedElastic())     // write blocking
    .flatMap(this::saveAsync);
```

مدل: **I/O block → elastic → CPU parallel → elastic**.

---

## ۱۴.۶ مدل ذهنی سیگنال

```text
[Source] --subscribeOn(elastic)--> onNext --publishOn(parallel)--> map --> subscriber
```

- **subscribeOn:** جهت «بالا» — کجا `request` و run source
- **publishOn:** جهت «پایین» — کجا `onNext` handler subscriber

برای debug:

```java
.doOnNext(x -> log.info("on {}", Thread.currentThread().getName()))
```

---

## ۱۴.۷ `boundedElastic` برای wrapper blocking

```java
public Mono<User> findUserBlocking(String id) {
    return Mono.fromCallable(() -> legacyDao.find(id))
        .subscribeOn(Schedulers.boundedElastic());
}
```

- call **کوتاه**؛ pool بزرگ بی‌نهایت نسازید.
- برای ترافیک بالا R2DBC / reactive client (فصل ۲۱).

---

## ۱۴.۸ `parallel()` فقط CPU

```java
.parallel()
.runOn(Schedulers.parallel())
.sequential()
```

برای محاسبه روی collection بزرگ؛ نه برای HTTP blocking.

---

## ۱۴.۹ دام‌های placement

| دام | توضیح |
|-----|--------|
| `subscribeOn` بعد از `map` سنگین | map هنوز روی thread اول |
| `publishOn` زیاد پشت سر هم | context switch بیهوده |
| `subscribeOn(parallel)` برای JDBC | pool event-loop-like نیست ولی block parallel را می‌کند |
| فراموش `subscribeOn` روی `fromCallable` blocking | block روی Netty |

---

## ۱۴.۱۰ Shutdown

```java
Hooks.onShutdownScheduler(); // در برنامهٔ طولانی
Schedulers.shutdownGracefully();
```

Thread leak در تست integration اگر pool بسته نشود.

---

## ۱۴.۱۱ جمع‌بندی

Scheduler **جابجایی Thread** است نه «magic async»؛ `subscribeOn` منبع را جابجا می‌کند، `publishOn` consumer را؛ blocking فقط `boundedElastic` (یا stack جدا).

---

[← قبلی](13-backpressure-strategies.md) | [فهرست](00-README.md) | [بعدی →](15-combining-and-splitting-streams.md)
