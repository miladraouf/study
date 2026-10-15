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


# ۲۵. داخل Operatorها: Assembly، Subscription و Fusion

**هدف یادگیری:** سه فاز **Assembly** (مونتاژ)، **Subscription** (اشتراک) و **Runtime** (زمان اجرا) را در Project Reactor از هم جدا کنید؛ مفهوم **Operator Fusion** (ادغام اپراتور) برای جریان‌های Scalar و Queue را در سطح بالا بفهمید؛ بدانید چرا بعضی Operatorها fuse می‌شوند و **هزینهٔ Indirection** (غیرمستقیم بودن) در زنجیرهٔ طولانی چیست.

**پیش‌نیاز:** [فصل ۵](05-reactive-streams-specification.md) — `Publisher` / `Subscriber` / `Subscription`؛ [فصل ۹](09-transforming-operators.md) — Operatorهای تبدیل؛ [فصل ۱۳](13-backpressure-strategies.md) — `request(n)` و prefetch؛ [فصل ۲۴](24-virtual-threads-vs-reactive.md) — مرز Blocking و مدل Thread.

**خروجی پایان فصل:** هنگام Debug یا Performance می‌توانید بگویید کدام بخش pipeline در زمان `map().filter()` ساخته شده و کدام بخش فقط هنگام `subscribe` فعال می‌شود؛ fusion را در stack trace و رفتار `request` تشخیص می‌دهید؛ و تصمیم می‌گیرید زنجیره را کوتاه کنید یا prefetch را تنظیم کنید.

---

## ۲۵.۱ سه فاز: Assembly در برابر Subscription در برابر Runtime

Project Reactor (و اکثر پیاده‌سازی‌های Reactive Streams) کار را در سه لایه انجام می‌دهد:

| فاز | زمان | چه اتفاقی می‌افتد | مثال |
|-----|------|-------------------|------|
| **Assembly** | قبل از `subscribe` | ساخت گراف Operatorها (wrapper روی `Publisher`) | `flux.map(f).filter(p)` |
| **Subscription** | لحظهٔ `subscribe` | اتصال downstream به upstream؛ ساخت `Subscription` | `CoreSubscriber` به `Publisher` وصل می‌شود |
| **Runtime** | بعد از `request` | تولید/مصرف رویداد، Backpressure، cancel | `onNext`، `request(n)`، `cancel` |

```java
Flux<Integer> pipeline = Flux.range(1, 1_000_000)
    .map(i -> i * 2)
    .filter(i -> i % 3 == 0);

// هنوز هیچ داده‌ای جریان نیافته — فقط Assembly
pipeline.subscribe(
    i -> { /* Runtime: onNext */ },
    e -> { /* Runtime: onError */ },
    () -> { /* Runtime: onComplete */ }
);
// Subscription در subscribe رخ داده؛ Runtime با request شروع می‌شود
```

**Assembly** ارزان است نسبت به Runtime، اما در مسیرهای داغ (hot path) که pipeline را **هر درخواست** دوباره می‌سازید، GC و allocation گرaph wrapperها جمع می‌شود. الگوی `Flux.defer(() -> buildPipeline())` Assembly را به Subscription موکول می‌کند — درست برای per-request state، گران اگر `buildPipeline()` سنگین باشد.

**Subscription** قرارداد Reactive Streams را materialize می‌کند: downstream یک `Subscriber` است؛ upstream `Publisher`؛ وسط `Subscription` برای `request` / `cancel`. در Reactor، `CoreSubscriber` معمولاً هر دو نقش «مصرف‌کنندهٔ upstream» و «Publisher برای downstream بعدی» را در یک گره پیاده می‌کند (Operator داخلی).

**Runtime** جایی است که Backpressure واقعی است: upstream بدون `request` نباید بی‌نهایت `onNext` بزند (مگر Async بدون spec). cancel باید زنجیره را به سمت منبع propagate کند.

```text
Assembly:     Flux ──► MapSubscriber ──► FilterSubscriber ──► (منتظر subscribe)
Subscription: subscribe() ──► Map ──► Filter ──► actual Subscriber
Runtime:      request(32) ──► onNext ──► map ──► filter ──► onNext ...
```

---

## ۲۵.۲ Operator به‌عنوان Subscriber + Publisher

هر Operator داخلی Reactor تقریباً این شکل را دارد:

1. **Upstream** را subscribe می‌کند (نقش `Subscriber`).
2. به **downstream** خودش `Publisher` است (یا در assembly، wrapper برمی‌گرداند).

این **Indirection** یعنی هر `onNext` ممکن است چند بار از متدهای virtual عبور کند — JIT معمولاً inline می‌کند، اما در زنجیرهٔ ۲۰ Operator یا وقتی fusion ممکن نیست، هزینهٔ call و allocation (مثلاً wrapper برای هر رویداد) محسوس می‌شود.

برای Debug، `Hooks.onOperatorDebug()` یا checkpoint (فصل ۲۳) stack assembly را به Runtime وصل می‌کند — بدون آن خطا در «میانهٔ زنجیره» گاهی فقط `Exceptions.bubble` نشان می‌دهد.

---

## ۲۵.۳ Fusion — ایدهٔ کلی

**Operator Fusion** یعنی چند Operator پشت سر هم طوری به هم وصل شوند که به‌جای «هر Operator یک لایهٔ جدا با onNext جدا»، **یک حلقهٔ مصرف/تولید مشترک** یا **صف مشترک** داشته باشند. هدف: کم کردن hop بین Operatorها و هم‌راستا کردن `request` با prefetch داخلی.

Reactor دو سبک رایج fusion را (در سطح مفهومی) تشخیص می‌دهد:

| نوع | شرح کوتاه | مثال رفتاری |
|-----|------------|-------------|
| **Scalar fusion** | منبع یا مرحلهٔ اول **تعداد محدود** عنصر دارد (مثلاً `Mono`، `just`) | map/filter روی `Mono` گاهی بدون صف میانی اجرا می‌شود |
| **Queue fusion** | upstream **صف** (Queue) را مستقیم به downstream می‌دهد؛ consumer از صف poll می‌کند | `flatMap` با prefetch، بعضی ترکیب‌های `publishOn` |

Fusion **خودکار** است؛ API عمومی معمولاً `fuse()` را صدا نمی‌زنید. اگر Operator «non-fusable» باشد (مثلاً async boundary، `publishOn`، بعضی side-effectها)، زنجیره در همان نقطه **قطع** می‌شود و fusion بعد از آن جداگانه ارزیابی می‌شود.

---

## ۲۵.۴ QueueSubscription در سطح بالا

در پیاده‌سازی داخلی Reactor، اینترفیس‌هایی شبیه **`QueueSubscription`** (نام داخلی؛ جزئیات نسخه ممکن است عوض شود) نقش «هم Subscription، هم صف fused» را دارند:

- downstream به‌جای فقط `request(n)` روی Subscription ساده، گاهی **مستقیم از صف upstream poll** می‌کند؛
- `request` ممکن است prefetch را به صف upstream پر کند، نه لزوماً یک `onNext` به ازای هر عنصر از منبع خام.

برای شما به‌عنوان کاربر API مهم است:

- **prefetch** (پیش‌واکشی) روی Operatorهایی مثل `flatMap`، `concatMap`، `publishOn` اندازهٔ صف و رفتار fusion را تحت تأثیر قرار می‌دهد؛
- وقتی fusion فعال است، stack trace خطا ممکن است **کوتاه‌تر** یا **غیرشهودی‌تر** باشد — checkpoint کمک می‌کند.

```java
Flux.range(1, 10)
    .publishOn(Schedulers.parallel(), 32)  // prefetch = 32؛ مرز fusion
    .map(i -> i + 1)
    .subscribe(System.out::println);
```

`publishOn` معمولاً **مرز fusion** است چون Thread و صف جدا می‌سازد.

---

## ۲۵.۵ چرا بعضی Operatorها fuse می‌شوند و بعضی نه؟

**تمایل به fusion** وقتی بیشتر است که:

- Operatorها **sync** و روی همان Thread زنجیره‌اند (`map`، `filter`، `handle` ساده)؛
- upstream **Bounded Queue** یا scalar است؛
- هیچ **async barrier** (`subscribeOn` / `publishOn`، `interval`، `delayElements`) بینشان نیست.

**مانع fusion** معمولاً:

- تغییر Thread (`publishOn`، `subscribeOn`)؛
- Operatorهایی با state async یا timer؛
- `flatMap` با concurrency بالا و inner Publisherهای ناهمگون (fusion محدودتر)؛
- `using` / منابع خارجی که lifecycle جدا می‌خواهند.

| Operator / الگو | اثر روی fusion (تقریبی) |
|-----------------|-------------------------|
| `map` / `filter` / `distinct` sync | اغلب fuse-friendly |
| `publishOn` / `subscribeOn` | مرز؛ بعد از آن fusion جدید |
| `flatMap` | prefetch + inner؛ fusion جزئی |
| `cache` / `share` | Hot؛ مسیر جدا برای subscriberها |
| `onBackpressureBuffer` | صف صریح؛ رفتار request متفاوت |

---

## ۲۵.۶ هزینهٔ Indirection و چه وقت زنجیره را کوتاه کنید

**Indirection** در Reactive یعنی:

- هر Operator یک لایهٔ subscribe/request/onNext؛
- allocation برای `Context`، signal wrapper، یا صف؛
- در `flatMap`، هر inner stream یک Subscription جدا.

راه‌های عملی کاهش هزینه (بدون micro-optimize بی‌جا):

1. **ترکیب منطق** در یک `handle` یا `transformDeferred` به‌جای ده `map` پشت سر هم (خوانایی vs performance را trade-off کنید).
2. **کاهش `flatMap` concurrency** اگر IO محدود است؛ `concatMap` وقتی ترتیب مهم است.
3. **prefetch** را با اندازهٔ واقعی batch و latency تنظیم کنید (فصل ۲۸).
4. از **repeated assembly** در loop پرهیز کنید؛ pipeline را یک بار بسازید یا cache کنید.
5. برای مسیر بسیار ساده، گاهی **Virtual Thread + Blocking IO** (فصل ۲۴) از ۱۵ Operator sync ارزان‌تر است.

```java
// Assembly در هر درخواست — فقط اگر state per-request لازم است
Mono<User> loadUser(String id) {
    return Mono.defer(() ->
        userClient.getById(id)
            .map(this::enrich)
            .filter(User::isActive)
    );
}
```

---

## ۲۵.۷ Assembly خطاها vs Runtime خطاها

| نوع خطا | زمان | مثال |
|---------|------|------|
| Assembly | قبل از subscribe | `null` در `just`، پارامتر نامعتبر |
| Subscription | داخل `subscribe` | `Exceptions.duplicateOnSubscribeException` |
| Runtime | روی signal | exception در `map`، cancel race |

`Mono`/`Flux` معمولاً خطای Assembly را **lazy** تا subscribe نگه می‌دارند (`Flux.error` در subscribe). این با «fail-fast» APIهای Blocking فرق دارد — در تست حتماً `StepVerifier` یا subscribe واقعی داشته باشید.

---

## ۲۵.۸ رابطه با Reactive Streams و `Flow`

`java.util.concurrent.Flow` همان چهار اینترفیس است؛ Reactor `CorePublisher` / `CoreSubscriber` را با fusion و tracking اضافه کرده. اگر Adapter به کتابخانهٔ third-party بنویسید (فصل ۲۶)، ممکن است fusion **از بین برود** — Adapter مرز non-fusable است مگر کتابخانهٔ مقابل هم fusion-aware باشد.

---

## ۲۵.۹ چک‌لیست Expert

- [ ] می‌دانم `map` قبل از `subscribe` فقط گرaph را می‌سازد.
- [ ] بعد از `publishOn` انتظار مرز fusion و صف دارم.
- [ ] prefetch `flatMap` را با concurrency و حافظه هم‌تراز کرده‌ام.
- [ ] stack trace کوتاه را با checkpoint/context تکمیل می‌کنم.
- [ ] قبل از بهینه‌سازی، با JFR/Micrometer (فصل ۲۸) اندازه گرفته‌ام.

---

## ۲۵.۱۰ جمع‌بندی

Pipeline Reactive سه زمان دارد: **Assembly** (ساخت)، **Subscription** (قرارداد)، **Runtime** (داده). Fusion سعی می‌کند hopهای بین Operatorهای sync را حذف کند؛ `QueueSubscription` (ایدهٔ داخلی) Backpressure را با صف یکپارچه می‌کند. مرزهای async و Adapter fusion را می‌شکنند — Indirection هزینهٔ واقعی است و با طراحی زنجیره و prefetch مدیریت می‌شود.

---

[← قبلی](24-virtual-threads-vs-reactive.md) | [فهرست](00-README.md) | [بعدی →](26-custom-operators-and-adapters.md)
