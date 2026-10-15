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


# ۴. چرا Reactive و چه زمانی نه

**هدف یادگیری:** اصول **Reactive Manifesto** را نه به‌صورت شعار بلکه در عمل (responsive، resilient، elastic، message-driven) بفهمید؛ سناریوهای مناسب و نامناسب را تشخیص دهید؛ و هزینهٔ پیچیدگی (debug، stack trace، آموزش تیم) را در تصمیم بگنجانید.

**پیش‌نیاز:** [فصل ۳](03-pull-vs-push-iterator-vs-observable.md) — pull/push و backpressure.

**خروجی پایان فصل:** می‌توانید برای یک پروژهٔ واقعی لیست کوتاه «برای / против Reactive» بنویسید و از «Reactive برای همه‌چیز» اجتناب کنید.

---

## ۴.۱ Reactive Manifesto — چهار کلمه در عمل

| اصل | معنی عملی در Java/Spring |
|-----|---------------------------|
| **Responsive (پاسخ‌گو)** | زیر بار، latency قابل پیش‌بینی؛ non-blocking I/O |
| **Resilient (تاب‌آور)** | خطا به‌صورت signal (`onError`)، timeout، retry، circuit breaker |
| **Elastic (کشسان)** | scale با منابع؛ Thread کمتر برای concurrency I/O بالا |
| **Message-driven (پیام‌محور)** | ارتباط async با backpressure؛ مرزهای loose بین سرویس‌ها |

Manifesto **معماری و طراحی** را هدف می‌گیرد؛ «استفاده از Flux» به‌تنهایی elastic نمی‌سازد اگر DB و cache blocking باشند.

---

## ۴.۲ جاهایی که Reactive خوب می‌نشیند

- **Concurrency I/O بالا:** gateway، BFF، proxy به چند سرویس downstream.
- **Streaming:** SSE، WebSocket، feed زنده، replication log.
- **Fan-out / fan-in:** یک رویداد → چند sink با نرخ متفاوت (با backpressure).
- **Pipeline async:** زنجیرهٔ سرویس‌ها بدون block کردن Thread روی هر hop.

```text
Client ──► WebFlux ──► Service A (Mono)
              ├──────► Service B (Flux chunks)
              └──────► Kafka (Reactive producer)
```

---

## ۴.۳ جاهایی که معمولاً ارزش ندارد

| سناریو | چرا |
|--------|-----|
| CRUD ساده داخلی | Spring MVC + JPA کافی؛ سربار یادگیری |
| CPU-heavy batch | Parallel stream / batch job؛ Reactive Thread را معجزه نمی‌کند |
| تیم بدون تجربه async | incident و debug سخت‌تر |
| تراکنش ACID کلاسیک یک request | مدل mental blocking ساده‌تر |

> **اشتباه رایج:** تبدیل کل monolith به WebFlux بدون blocking call audit — یک `block()` در مسیر hot همهٔ مزیت را از بین می‌برد.

---

## ۴.۴ هزینهٔ پیچیدگی

- **Stack trace** کوتاه‌تر ولی **مسیر async** سخت‌تر (reactor-tools، checkpoint).
- **Testing:** `StepVerifier`، virtual time؛ mock timing.
- **Observability:** trace باید context را در thread hop حمل کند.
- **Interoperability:** bridge به blocking library (`subscribeOn`، bounded elastic).

پیچیدگی **معامله** است: فقط وقتی بپردازید که bottleneck یا requirement واقعاً I/O/stream است.

---

## ۴.۵ چک‌لیست تصمیم سریع

1. آیا بیش از صدها اتصال هم‌زمان I/O دارید؟
2. آیا داده **در زمان** می‌رسد نه یک JSON واحد؟
3. آیا downstream نرخ مصرف متفاوت دارد (نیاز به backpressure)؟
4. آیا تیم می‌تواند ۲–۴ هفته روی Reactor/WebFlux invest کند؟

اگر بیشتر «خیر» است → MVC/blocking + CF شاید کافی باشد.

---

## ۴.۶ جمع‌بندی

Reactive برای **رفتار سیستم تحت بار و در زمان** است؛ نه badge فنی. فصل بعد قرارداد **Reactive Streams** و نقش‌های Publisher/Subscriber/Subscription را formal می‌کند.

---

## ۴.۷ الگوی Strangler برای مهاجرت

به‌جای big-bang:

1. مسیرهای read-heavy و I/O-chained را به WebFlux ببرید.
2. blocking domain را پشت **`Schedulers.boundedElastic()`** یا microservice جدا نگه دارید.
3. observability (trace id در Reactor context) را از روز اول یکسان کنید.

---

## ۴.۸ مقایسهٔ کوتاه MVC و WebFlux

| | Spring MVC | Spring WebFlux |
|---|------------|----------------|
| مدل Thread | معمولاً یک Thread/request | event loop + small pool |
| Servlet API | بله | ServerHttp reactive |
| مناسب | CRUD، JPA blocking | gateway، streaming |
| پیچیدگی | پایین‌تر | بالاتر |

---

## ۴.۹ سناریوی نمونه: Gateway

Gateway به ۴ microservice JSON می‌زند و aggregate می‌کند. با MVC ممکن است ۴ block پشت سر هم روی Thread باشد؛ با WebClient + `Mono.zip` انتظار I/O overlap می‌شود — **اگر** همهٔ callها واقعاً async باشند.

---

## ۴.۱۰ KPI برای موفقیت reactive

قبل از مهاجرت معیار بگیرید: throughput، p95/p99 latency، CPU، تعداد Thread فعال، error rate تحت soak test. اگر فقط «حس مدرن بودن» دارید و KPI بهبود نمی‌یابد، شاید bottleneck جای دیگر است (DB index، N+1 query، cache).

---

## ۴.۱۱ چک‌لیست

- [ ] چهار اصل Manifesto را با مثال Java می‌گویم.
- [ ] حداقل دو دلیل «نه reactive» برای پروژهٔ فرضی دارم.
- [ ] هزینهٔ debug/async را در تصمیم می‌گنجانم.

---

[← قبلی](03-pull-vs-push-iterator-vs-observable.md) | [فهرست](00-README.md) | [بعدی →](05-reactive-streams-specification.md)
