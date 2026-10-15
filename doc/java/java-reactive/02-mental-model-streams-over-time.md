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


# ۲. مدل ذهنی: جریان داده در طول زمان

**هدف یادگیری:** به‌جای «مجموعهٔ آماده در حافظه»، داده را **رویدادهای زمانی** ببینید؛ سیگنال‌های `onNext`، `onComplete` و `onError` را بشناسید؛ marble diagram را در ذهن بخوانید؛ و تفاوت `List` / `Stream` JDK با Reactive Stream را روشن کنید.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-blocking-async-and-completablefuture.md) — async و محدودیت CompletableFuture.

**خروجی پایان فصل:** می‌توانید برای یک pipeline ساده timeline متنی (marble) بکشید؛ توضیح دهید subscribe یعنی «اتصال مصرف‌کننده»؛ و بگویید چرا `Stream` JDK برای push/async/chunked demand کافی نیست.

---

## ۲.۱ داده به‌صورت رویداد در زمان

در مدل Reactive، منبع داده **Publisher (ناشر)** ممکن است:

- **هیچ** item ندهد (خالی)؛
- **یک یا چند** item در فواصل زمانی مختلف بدهد؛
- با **`onComplete`** پایان سالم اعلام کند؛
- یا با **`onError`** جریان را با Throwable قطع کند.

هر item یک **رویداد** است؛ زمان بین رویدادها بخشی از معناست (real-time، batch با تأخیر، backpressure).

---

## ۲.۲ Marble diagram (نمودار مرمر) — نسخهٔ متنی

قرارداد رایج (زمان → به چپ در نمودار چاپی؛ اینجا خط زمان را افقی می‌خوانیم):

```
منبع:  ---a---b---c---|
       (a,b,c = onNext؛ | = onComplete)

خطا:   ---x---y---✗
       (✗ = onError)
```

**Subscribe (اشتراک)** یعنی مصرف‌کننده این خط زمانی را «گوش می‌دهد». تا subscribe نشود، بسیاری از Publisherها **lazy** هستند و چیزی emit نمی‌کنند.

---

## ۲.۳ ۰..N item + completion + error

| سیگنال | معنی | تعداد در یک اشتراک |
|--------|------|---------------------|
| `onSubscribe` | ارتباط برقرار شد؛ `Subscription` داده شد | یک بار |
| `onNext` | یک مقدار | ۰ تا N |
| `onError` | شکست | حداکثر یک؛ بعد از آن دیگر event نیست |
| `onComplete` | پایان سالم | حداکثر یک؛ با `onError` جمع نمی‌شود |

> **اشتباه رایج:** فرض کردن «همیشه حداقل یک onNext». جریان خالی (`onComplete` بدون item) معتبر است — مثل `Mono.empty()` یا `Flux.empty()`.

---

## ۲.۴ مقایسه List، Stream JDK و Reactive Stream

| ویژگی | `List<T>` | `Stream<T>` (JDK) | Reactive (`Publisher`) |
|--------|-----------|-------------------|-------------------------|
| زمان | همهٔ داده الان موجود | pull sequential؛ معمولاً یک‌بار | push/pull hybrid با demand |
| async | خیر | محدود (`parallel`) | بله (کتابخانه) |
| چند subscriber | کپی/list مشترک | stream معمولاً یک‌بار مصرف | چند subscriber (بسته به نوع) |
| backpressure | N/A | N/A | در Reactive Streams بله |

```java
List<String> all = List.of("a", "b", "c"); // snapshot

all.stream()
   .map(String::toUpperCase)
   .forEach(System.out::println); // pull: iterator پشت صحنه

// Reactive (Reactor) — تا subscribe اجرا نمی‌شود
// Flux.just("a", "b", "c")
//     .map(String::toUpperCase)
//     .subscribe(System.out::println);
```

`Stream` برای پردازش **مجموعهٔ محلی و finite** عالی است؛ برای **socket، message queue، تغییرات DB** که در زمان می‌رسند، مدل event-stream مناسب‌تر است.

---

## ۲.۵ Subscribe = اتصال مصرف‌کننده

بدون **Subscriber (مشترک)** یا معادل (`subscribe(...)` در Reactor):

- زنجیرهٔ operator ساخته می‌شود اما **اجرا** ممکن است شروع نشود (cold source).
- در یادگیری، subscribe خالی `{}` باعث می‌شود خطا یا نتیجه را نبینید — همیشه حداقل یک `Consumer` برای log/debug بگذارید (فصل ۷).

```java
// شبه‌کد مفهومی Reactive Streams
publisher.subscribe(subscriber);
// → subscriber.onSubscribe(subscription)
// → subscriber ممکن است subscription.request(1) بزند
// → publisher.onNext(...) ...
```

---

## ۲.۶ جمع‌بندی

- Reactive = **قرارداد رفتار در زمان**، نه فقط «non-blocking».
- Marble diagram ابزار ذهنی برای compose کردن operatorهاست.
- فصل بعد **pull** (Iterator) در برابر **push** (Observer) و نقش `request(n)` را دقیق‌تر می‌کند.

---

## ۲.۷ Cold و Hot — پیش‌نمایش

| نوع | رفتار | مثال ذهنی |
|-----|--------|-----------|
| **Cold** | هر subscribe منبع را از نو اجرا می‌کند | HTTP request، query DB |
| **Hot** | emit مستقل از subscribe؛ subscribe دیر = از دست دادن گذشته | کلیک موس، ticker، Kafka live |

در Reactor: `Flux.just` cold است؛ `Flux.share()` یا `publish().refCount()` برای hot sharing (فصل‌های بعد).

---

## ۲.۸ Operator روی timeline

اگر منبع `---1---2---3---|` باشد:

- `map(x -> x * 2)` → `---2---4---6---|`
- `filter(x -> x > 1)` → `---2---3---|` (اگر 1 و 2 و 3 بود)
- خطا در map → `---2---✗` (اگر روی 3 exception)

این همان چیزی است که **StepVerifier** بعداً formal می‌کند.

---

## ۲.۹ Unicast و multicast — اشاره

یک **Subscription** معمولاً یک subscriber را feed می‌کند (unicast). وقتی چند client همان رویداد زنده را می‌خواهند، نیاز به **multicast** و سیاست replay دارید — در Reactor با `publish`, `cache`, `replay` (بعداً). الان کافی است بدانید «یک Flux سرد» به‌ازای هر subscribe جداگانه است مگر operator اشتراک بگذارد.

---

## ۲.۱۰ چک‌لیست

- [ ] چهار نوع signal Reactive Streams را می‌شناسم.
- [ ] جریان خالی (بدون onNext) را normal می‌دانم.
- [ ] تفاوت `List` و event stream را با مثال شبکه بیان می‌کنم.

---

[← قبلی](01-prerequisites-blocking-async-and-completablefuture.md) | [فهرست](00-README.md) | [بعدی →](03-pull-vs-push-iterator-vs-observable.md)
