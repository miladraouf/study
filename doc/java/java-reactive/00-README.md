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

# راهنمای جامع Reactive Programming در جاوا؛ از صفر تا Expert

این مجموعه برای برنامه‌نویس جاوایی است که `CompletableFuture` یا Thread Pool را می‌شناسد، اما می‌خواهد دقیق بداند Reactive Programming (برنامه‌نویسی واکنشی) چیست، Publisher / Subscriber چه قراردادی دارند، Project Reactor چطور کار می‌کند، Backpressure (فشار معکوس) از کجا می‌آید، و کی باید Reactive بنویسید و کی Virtual Thread یا Blocking کافی است.

> Reactive یعنی داده را به‌صورت **جریان رویداد در طول زمان** مدل کنید، مصرف‌کننده بتواند سرعت را کنترل کند، و شکست/لغو بخشی از قرارداد باشد — نه «چند Thread بیشتر».

## ۱. موضوع در یک نگاه

چهار لایه که باید همیشه جدا بمانند:

1. **قرارداد** — Reactive Streams: `Publisher`، `Subscriber`، `Subscription`، `request(n)`.
2. **کتابخانه** — معمولاً Project Reactor (`Mono` / `Flux`) یا RxJava / Mutiny.
3. **زمان‌بندی** — `Scheduler`، `subscribeOn`، `publishOn`؛ نه «هر جا Thread بساز».
4. **ادغام سیستم** — WebFlux، WebClient، R2DBC، Messaging؛ مرز با Blocking و Virtual Thread.

جریان ذهنی روزمره:

```text
جریان داده را Publisher کنید (نه لیست از قبل آماده)
  → با Operator ترکیب و تبدیل کنید
  → Backpressure و Error را صریح طراحی کنید
  → روی Scheduler درست Subscribe کنید
  → تست با StepVerifier؛ در Production با Checkpoint و Metrics
```

سه پرسش قبل از هر تصمیم Reactive:

- **آیا جریان نامتناهی یا فشار بالا دارید؟** (وگرنه Blocking/Virtual Thread ساده‌تر است.)
- **مصرف‌کننده کندتر از تولیدکننده است؟** (بدون Backpressure سیستم می‌ترکد یا Memory را می‌خورد.)
- **زنجیره کجا Blocking می‌شود؟** (`block()`، JDBC کلاسیک، `Thread.sleep` روی Event Loop.)

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- تفاوت Sync / Async / Parallel / Reactive؛
- مدل Push در برابر Pull و الگوی Observer؛
- Reactive Manifesto در حد تصمیم‌گیری عملی؛
- مشخصات Reactive Streams و `java.util.concurrent.Flow`؛
- نقشهٔ اکوسیستم: Reactor، RxJava، Mutiny؛
- Project Reactor از صفر: `Mono`، `Flux`، ساخت Publisher، Operatorهای روزمره؛
- Cold در برابر Hot، Subscription، Cancellation؛
- Error Handling، Retry، Timeout؛
- Backpressure و استراتژی‌های رایج؛
- Schedulerها و Thread Affinity؛
- ترکیب جریان‌ها، Sink، Multicast؛
- تست با `StepVerifier` و Context؛
- Spring WebFlux، WebClient، مقدمهٔ R2DBC و Messaging؛
- Resilience، Observability، Debugging؛
- تصمیم Virtual Thread در برابر Reactive؛
- جزئیات داخلی Operator، Custom Operator، معماری و Performance؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- سینتکس پایهٔ جاوا برای کسی که Lambda و Generic ندیده (→ [java-functional](../java-functional/00-README.md))؛
- آموزش کامل Thread و JMM به‌عنوان موضوع اصلی (→ [java-threads](../java-threads/00-README.md) و [java-concurrency](../java-concurrency/00-README.md))؛
- جزئیات کامل Spring Security / OAuth؛
- نوشتن Netty از صفر؛
- Exploit یا دور زدن امنیت.

پیش‌فرض مخاطب: کلاس، Interface، Lambda، `CompletableFuture` پایه، و آشنایی با HTTP و Maven/Gradle. Reactive از صفر آموزش داده می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: Blocking، Async و پل `CompletableFuture`](01-prerequisites-blocking-async-and-completablefuture.md)
2. [مدل ذهنی: جریان رویداد در طول زمان](02-mental-model-streams-over-time.md)
3. [Pull در برابر Push و Iterator در برابر Observable](03-pull-vs-push-iterator-vs-observable.md)
4. [چرا Reactive و کی نباید](04-why-reactive-and-when-not-to.md)
5. [مشخصات Reactive Streams](05-reactive-streams-specification.md)
6. [اکوسیستم: Reactor، RxJava، Mutiny و Flow](06-ecosystem-reactor-rxjava-mutiny-flow.md)

خروجی این سطح: می‌توانید بگویید Reactive با Async معمولی چه فرقی دارد، چهار اینترفیس Reactive Streams را شرح دهید، و برای یک سناریو بگویید Reactive لازم است یا نه.

### سطح دوم: Daily Use (ابزار روزمره)

7. [شروع با Project Reactor: `Mono` و `Flux`](07-reactor-setup-mono-and-flux.md)
8. [ساخت Publisherها](08-creating-publishers.md)
9. [Operatorهای تبدیل و فیلتر](09-transforming-operators.md)
10. [Subscription، Cold/Hot و Cancellation](10-subscription-cold-hot-and-cancellation.md)
11. [Error Handling و Retry](11-error-handling-and-retries.md)
12. [دام‌های روزمره Reactive](12-everyday-pitfalls.md)

خروجی این سطح: یک Pipeline با `Flux`/`Mono` می‌نویسید، Subscribe درست می‌کنید، خطا را بازیابی می‌کنید، و `block()` بی‌جا را تشخیص می‌دهید.

### سطح سوم: Intermediate (میانی)

13. [Backpressure و استراتژی‌ها](13-backpressure-strategies.md)
14. [Scheduler: `subscribeOn` و `publishOn`](14-schedulers-subscribeon-publishon.md)
15. [ترکیب و شکستن جریان‌ها](15-combining-and-splitting-streams.md)
16. [Sink و Multicast](16-sinks-and-multicast.md)
17. [تست با StepVerifier](17-testing-with-stepverifier.md)
18. [Context و انتشار Context](18-context-propagation.md)

خروجی این سطح: Backpressure را انتخاب می‌کنید، کار را روی Scheduler درست می‌گذارید، جریان‌ها را ترکیب می‌کنید، و Pipeline را با `StepVerifier` تست می‌کنید.

### سطح چهارم: Advanced و Expert

19. [Spring WebFlux و مدل درخواست غیرمسدود](19-spring-webflux-nonblocking-request.md)
20. [WebClient و HTTP خروجی Reactive](20-webclient-outbound-http.md)
21. [داده و پیام Reactive: R2DBC و Messaging](21-reactive-data-r2dbc-and-messaging.md)
22. [Resilience: Timeout، Retry و Circuit Breaker](22-resilience-timeout-retry-circuit-breaker.md)
23. [Observability و Debugging](23-observability-and-debugging.md)
24. [تصمیم: Virtual Thread در برابر Reactive](24-virtual-threads-vs-reactive.md)
25. [داخل Operatorها: Fusion و اجرای Pipeline](25-operator-internals-and-fusion.md)
26. [Custom Operator و Adapter](26-custom-operators-and-adapters.md)
27. [الگوهای معماری Reactive](27-reactive-architecture-patterns.md)
28. [Performance و تنظیم منابع](28-performance-and-resource-tuning.md)
29. [آزمایشگاه عملی و پروژه‌های Expert](29-hands-on-labs-and-expert-projects.md)
30. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](30-reference-glossary-and-checklists.md)

خروجی این سطح: یک API WebFlux طراحی می‌کنید، مرز Blocking را مدیریت می‌کنید، بین Virtual Thread و Reactive با دلیل انتخاب می‌کنید، Pipeline را پروفایل و سخت می‌کنید، و یک سرویس Reactive را end-to-end می‌سازید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر Reactive را فقط به‌عنوان «Async مدرن» شنیده‌اید: از فصل ۱ تا ۶ شروع کنید.
2. اگر همین الان با Reactor کد می‌نویسید: ۷ تا ۱۲، بعد ۱۳ و ۱۴.
3. اگر سرویس Spring دارید: ۱۹ تا ۲۳ و ۲۴.
4. اگر معماری یا Performance می‌کنید: ۲۵ تا ۲۸.
5. فصل ۳۰ را کنار دست بگذارید؛ واژه‌نامه و چک‌لیست برای مرور و حادثه است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا بروید |
|--------|-----------|
| Lambda و Functional Interface | [java-functional](../java-functional/00-README.md) |
| Thread، Executor، Virtual Thread | [java-threads](../java-threads/00-README.md) |
| Race، قفل، JMM | [java-concurrency](../java-concurrency/00-README.md) |
| Exception در Async | [exceptions](../exceptions/00-README.md) |
| I/O و NIO | [java-io-nio](../java-io-nio/00-README.md) |
| Message Broker و Event-Driven | [message-brokers](../../network/message-brokers/00-README.md) |
| ظرفیت و Thread Pool Sizing | [backend-capacity](../../architecture/backend-capacity/00-README.md) |

## ۶. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱+ (HotSpot؛ Temurin / Corretto)
- Maven یا Gradle با وابستگی‌های:
  - `io.projectreactor:reactor-core`
  - `io.projectreactor:reactor-test` (برای تست)
  - اختیاری: `spring-boot-starter-webflux`، `r2dbc`
- IDE با پشتیبانی Debug روی Operatorها
- اختیاری: BlockHound برای شکار Blocking روی Threadهای غیرمسدود

نسخه را با `java -version` و نسخهٔ Reactor در `pom.xml` / `build.gradle` ثبت کنید.
