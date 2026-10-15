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


# ۳۰. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** واژه‌های Reactive را از **A تا Z** یکجا مرور کنید؛ قبل از انتخاب Reactive، در **code review** و هنگام **حادثهٔ production** چک‌لیست داشته باشید؛ **Operator Cheat Sheet** سریع؛ لینک به فصل‌های کلیدی.

**پیش‌نیاز:** مرور مجموعه یا استفاده به‌عنوان مرجع موازی.

**خروجی پایان فصل:** می‌توانید در جلسهٔ طراحی یا incident در کمتر از ۵ دقیقه به اصطلاح درست و فصل مرتبط ارجاع دهید.

---

## ۳۰.۱ واژه‌نامه (A–Z)

| اصطلاح | توضیح کوتاه فارسی |
|--------|-------------------|
| **Assembly** (مونتاژ) | ساخت گراف Operator قبل از `subscribe` — [فصل ۲۵](25-operator-internals-and-fusion.md) |
| **Backpressure** (فشار معکوس) | کنترل سرعت تولید توسط مصرف‌کننده با `request(n)` — [فصل ۱۳](13-backpressure-strategies.md) |
| **BlockHound** | ابزار تشخیص Blocking روی Thread غیرمجاز — [فصل ۲۹](29-hands-on-labs-and-expert-projects.md) |
| **boundedElastic** | Scheduler برای IO Blocking با pool محدود — [فصل ۱۴](14-schedulers-subscribeon-publishon.md) |
| **Cold** (سرد) | Publisher جدا برای هر subscriber — [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) |
| **CompletableFuture** | پل async JDK؛ `Mono.fromFuture` — [فصل ۲۶](26-custom-operators-and-adapters.md) |
| **ConcatMap** | `flatMap` با ترتیب sequential inner — [فصل ۱۵](15-combining-and-splitting-streams.md) |
| **ConnectableFlux** | Hot با کنترل `connect` — [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) |
| **Context** (زمینه) | دادهٔ cross-cutting در Reactor — [فصل ۱۸](18-context-propagation.md) |
| **CoreSubscriber** | Subscriber داخلی Reactor با Context/fusion — [فصل ۲۶](26-custom-operators-and-adapters.md) |
| **CQRS** | جداسازی Command/Query — [فصل ۲۷](27-reactive-architecture-patterns.md) |
| **Disposable** | handle برای cancel/dispose — [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) |
| **Event Loop** | Thread Netty non-blocking — [فصل ۱۹](19-spring-webflux-nonblocking-request.md) |
| **FlatMap** | map + merge inner Publisher — [فصل ۱۵](15-combining-and-splitting-streams.md) |
| **Flux** | ۰..N عنصر — [فصل ۷](07-reactor-setup-mono-and-flux.md) |
| **Fusion** (ادغام اپراتور) | بهینه‌سازی hop بین Operator — [فصل ۲۵](25-operator-internals-and-fusion.md) |
| **Gateway** (درگاه API) | تجمیع downstream — [فصل ۲۷](27-reactive-architecture-patterns.md) |
| **Hexagonal** (شش‌ضلعی) | Port/Adapter — [فصل ۲۷](27-reactive-architecture-patterns.md) |
| **Hot** (داغ) | timeline مشترک — [فصل ۱۰](10-subscription-cold-hot-and-cancellation.md) |
| **Hooks** | global hook Reactor (debug) — [فصل ۲۳](23-observability-and-debugging.md) |
| **JFR** | Java Flight Recorder برای profiling — [فصل ۲۸](28-performance-and-resource-tuning.md) |
| **Lift** | ساخت Operator سفارشی — [فصل ۲۶](26-custom-operators-and-adapters.md) |
| **Micrometer** | metric برای Spring/Reactor — [فصل ۲۳](23-observability-and-debugging.md) |
| **Mono** | ۰..۱ عنصر — [فصل ۷](07-reactor-setup-mono-and-flux.md) |
| **OverflowStrategy** | رفتار وقتی Sink پر است — [فصل ۱۶](16-sinks-and-multicast.md) |
| **Parallel** | پردازش موازی rails — [فصل ۲۸](28-performance-and-resource-tuning.md) |
| **Prefetch** (پیش‌واکشی) | پر کردن صف قبل از demand — [فصل ۲۵](25-operator-internals-and-fusion.md) |
| **Publisher** | منبع Reactive Streams — [فصل ۵](05-reactive-streams-specification.md) |
| **publishOn** | تغییر Thread مصرف downstream — [فصل ۱۴](14-schedulers-subscribeon-publishon.md) |
| **R2DBC** | دسترسی DB reactive — [فصل ۲۱](21-reactive-data-r2dbc-and-messaging.md) |
| **Retry** | تکرار پس از خطا — [فصل ۱۱](11-error-handling-and-retries.md) |
| **Runtime** | فاز اجرای signal پس از subscribe — [فصل ۲۵](25-operator-internals-and-fusion.md) |
| **Saga** (ساگا) | تراکنش توزیع‌شده با compensate — [فصل ۲۷](27-reactive-architecture-patterns.md) |
| **Scheduler** | اجرا روی Thread pool — [فصل ۱۴](14-schedulers-subscribeon-publishon.md) |
| **Sink** | ورودی push به Flux — [فصل ۱۶](16-sinks-and-multicast.md) |
| **SSE** | Server-Sent Events — [فصل ۱۹](19-spring-webflux-nonblocking-request.md) |
| **StepVerifier** | تست reactive — [فصل ۱۷](17-testing-with-stepverifier.md) |
| **subscribeOn** | محل subscribe upstream — [فصل ۱۴](14-schedulers-subscribeon-publishon.md) |
| **Subscription** | قرارداد request/cancel — [فصل ۵](05-reactive-streams-specification.md) |
| **Virtual Thread** | Thread سبک JDK 21+ — [فصل ۲۴](24-virtual-threads-vs-reactive.md) |
| **WebClient** | HTTP client reactive — [فصل ۲۰](20-webclient-outbound-http.md) |
| **WebFlux** | Web stack reactive Spring — [فصل ۱۹](19-spring-webflux-nonblocking-request.md) |
| **Zip** | ترکیب هم‌زمان چند Publisher — [فصل ۱۵](15-combining-and-splitting-streams.md) |

---

## ۳۰.۲ چک‌لیست: قبل از انتخاب Reactive

- [ ] بار کاری **جریانی** یا **تعداد همزمانی بالا** با منابع محدود دارید؟ ([فصل ۴](04-why-reactive-and-when-not-to.md))
- [ ] مصرف‌کننده می‌تواند **کندتر** از تولید باشد؟ (Backpressure لازم)
- [ ] مسیر IO **non-blocking** end-to-end ممکن است؟ (R2DBC، WebClient، driver reactive)
- [ ] تیم آمادهٔ **debug** async، تست StepVerifier، و observability است؟
- [ ] CRUD ساده با JDBC — آیا **Virtual Thread** کافی است؟ ([فصل ۲۴](24-virtual-threads-vs-reactive.md))
- [ ] SLO latency و complexity reactive را توجیه می‌کند؟

---

## ۳۰.۳ چک‌لیست: Code Review (Reactive)

- [ ] هیچ `block()` / `blockOptional()` روی Event Loop یا در مسیر hot
- [ ] Blocking فقط `subscribeOn(boundedElastic)` + timeout
- [ ] `flatMap` concurrency مشخص؛ نه `Integer.MAX_VALUE` بدون دلیل
- [ ] buffer unbounded بدون overflow policy و alert ممنوع
- [ ] Error path: `onErrorResume` / DLQ؛ swallow خام نیست
- [ ] Cancel: resource (listener، subscription) در `onDispose` آزاد
- [ ] Hot Sink با lifecycle و bound
- [ ] تست StepVerifier برای logic اصلی؛ integration برای WebFlux
- [ ] Context/traceId در WebClient filter
- [ ] Idempotency برای retry روی side effect

---

## ۳۰.۴ چک‌لیست: حادثه Production (Incident)

1. **Symptom:** latency ↑، CPU ↑، OOM، pool exhausted، cancel storm.
2. **Metric:** error rate، pool pending، reactor cancel، heap، event loop delay ([فصل ۲۳](23-observability-and-debugging.md)).
3. **Thread:** BlockHound sample یا thread dump — blocking روی netty؟
4. **Memory:** heap dump — Sink buffer، `onBackpressureBuffer`، cache بی‌مرز؟
5. **Downstream:** timeout/circuit open؟ cascade retry؟
6. **Mitigation:** shed load، کاهش concurrency، افزایش موقت pool (با cap)، disable non-critical consumer.
7. **Post:** ADR tuning prefetch/pool؛ تست load؛ item در checklist review.

---

## ۳۰.۵ Operator Cheat Sheet

| نیاز | Operator / الگو | فصل |
|------|-----------------|-----|
| تبدیل sync | `map`, `filter` | ۹ |
| async یک به یک | `flatMap` (concurrency=1) ≈ concat | ۱۵ |
| async موازی | `flatMap(fn, concurrency)` | ۱۵ |
| ترتیب حفظ | `concatMap` | ۱۵ |
| ترکیب independent | `Mono.zip` | ۱۵ |
| merge رویداد | `merge`, `mergeWith` | ۱۵ |
| محدودیت نرخ | `limitRate`, `take` | ۱۳ |
| side effect | `doOnNext`, `tap` | ۹، ۲۳ |
| خطا | `onErrorResume`, `retryWhen` | ۱۱ |
| زمان | `timeout`, `delayElements` | ۱۱، ۲۲ |
| Thread | `publishOn`, `subscribeOn` | ۱۴ |
| Hot share | `share`, `cache`, `refCount` | ۱۰، ۱۶ |
| push خارجی | `Sinks`, `create` | ۱۶، ۲۶ |
| batch | `buffer`, `window` | ۱۵ |
| state | `scan`, `handle` | ۹ |

---

## ۳۰.۶ لینک‌های سریع به فصل‌های کلیدی

| موضوع | فصل |
|--------|-----|
| Reactive Streams spec | [۰۵](05-reactive-streams-specification.md) |
| Mono / Flux | [۰۷](07-reactor-setup-mono-and-flux.md) |
| Backpressure | [۱۳](13-backpressure-strategies.md) |
| Scheduler | [۱۴](14-schedulers-subscribeon-publishon.md) |
| تست | [۱۷](17-testing-with-stepverifier.md) |
| WebFlux / WebClient | [۱۹](19-spring-webflux-nonblocking-request.md)، [۲۰](20-webclient-outbound-http.md) |
| Resilience | [۲۲](22-resilience-timeout-retry-circuit-breaker.md) |
| Virtual Thread vs Reactive | [۲۴](24-virtual-threads-vs-reactive.md) |
| Fusion / Performance | [۲۵](25-operator-internals-and-fusion.md)، [۲۸](28-performance-and-resource-tuning.md) |
| معماری | [۲۷](27-reactive-architecture-patterns.md) |
| Labs | [۲۹](29-hands-on-labs-and-expert-projects.md) |

---

## ۳۰.۷ جمع‌بندی

این فصل پایان مسیر **Zero → Expert** در این مجموعه است؛ برای یادگیری عمیق به فصل‌های جدول بالا برگردید. واژه‌نامه و چک‌لیست را در repo نگه دارید و پس از هر incident به‌روز کنید.

---

[← قبلی](29-hands-on-labs-and-expert-projects.md) | [فهرست](00-README.md)
