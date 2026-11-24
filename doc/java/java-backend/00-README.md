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

# راهنمای جامع بک‌اند جاوا؛ از صفر تا Expert با چرخهٔ حیات

این مجموعه **ستون فقرات** مسیر بک‌اند با جاوا است: برای برنامه‌نویسی که سینتکس را می‌داند و هر روز کد می‌زند، اما بخش‌هایی از پشته برایش Black Box (جعبهٔ سیاه) مانده است. هدف این نیست که فقط «چه APIای صدا بزنید» را بلد شوید؛ هدف این است که برای هر مبحث بدانید **از کجا شکل می‌گیرد، چه مسیری طی می‌شود تا اجرا شود، و کجا تمام می‌شود**.

> بک‌اند جاوا یک فریم‌ورک واحد نیست. یک **پشتهٔ لایه‌لایه** است: OS → JVM → Classpath/Build → HTTP/Servlet → Spring → Service → JDBC/JPA → Transaction → Response. وقتی یکی از این لایه‌ها مبهم بماند، بقیه هم «جادویی» به‌نظر می‌رسند.

## ۱. موضوع در یک نگاه

هر مفهوم در این مجموعه با سه لنز دیده می‌شود:

1. **چیست و کجا می‌نشیند** — جایگاه در پشته.
2. **چرخهٔ حیات (Lifecycle)** — ایجاد → استفاده → پایان (آزادسازی، Commit، Response، GC، …).
3. **مسیر اجرا** — چه چیزی چه چیزی را صدا می‌زند تا نتیجه شکل بگیرد.

جریان ذهنی یک Request (درخواست) معمولی:

```text
Client → TCP/TLS → HTTP → Servlet Container / Filter
  → DispatcherServlet → Controller → Service
  → Transaction / JDBC|JPA → Commit|Rollback
  → Serialization → HTTP Response → بستن منابع
```

سه پرسش قبل از هر تصمیم بک‌اند:

- **این شیء/اتصال/تراکنش کی ساخته می‌شود و کی آزاد می‌شود؟**
- **کدام Thread این کار را انجام می‌دهد و کجا Block می‌شود؟**
- **اگر وسط مسیر Exception بیاید، وضعیت داده و Response چه می‌شود؟**

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی پشتهٔ بک‌اند جاوا از OS تا کد دامنه؛
- شکاف‌های روزمرهٔ زبان که معمولاً جعبهٔ سیاه می‌مانند (Reference، Collection، Generic، Annotation، Reflection)؛
- مسیر کامل یک HTTP Request تا Response در Servlet و Spring MVC؛
- Bootstrap و Bean Lifecycle در Spring Boot (خلاصهٔ چرخه + لینک تخصصی)؛
- مسیر داده: JDBC، Pool، Transaction، Entity Lifecycle در JPA؛
- Thread درخواست، Blocking I/O، تست، امنیت، Observability، و تصمیم‌های معماری در حد مسیر اجرا؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست Production.

عمداً خارج از دامنه (جز خلاصهٔ چرخه + ارجاع):

- بازنویسی کامل مجموعه‌های موجود مثل JVM عمیق، Concurrent، Reactive؛
- جزئیات کامل Spring Boot / JPA / Security (→ مجموعه‌های تخصصی هم‌پوشه)؛
- Frontend و UI Framework؛
- نوشتن JVM یا کامپایلر از صفر؛
- Exploit یا دور زدن امنیت.

پیش‌فرض مخاطب: سینتکس جاوا، کلاس/Interface، یک پروژهٔ Maven/Gradle، و تجربهٔ روزمرهٔ نوشتن سرویس. از «اولین Hello World زبان» شروع نمی‌کنیم؛ از **چرخهٔ حیات چیزهایی که هر روز لمس می‌کنید** شروع می‌کنیم.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (زبان و پشته بدون جعبهٔ سیاه)

1. [مدل ذهنی بک‌اند جاوا: لایه‌ها از OS تا کد شما](01-mental-model-layers-os-to-code.md)
2. [چرخهٔ حیات یک Request واقعی: از Socket تا Response](02-request-lifecycle-socket-to-response.md)
3. [شکاف‌های سینتکس روزمره: Type، Reference، null و Equality](03-everyday-syntax-gaps-type-reference-null-equality.md)
4. [چرخهٔ حیات Object و حافظه](04-object-lifecycle-and-memory.md)
5. [Collection و Iterator: از ساخت تا GC](05-collections-and-iterators-lifecycle.md)
6. [Generic و Type Erasure در عمل](06-generics-and-type-erasure-in-practice.md)
7. [Annotation و Reflection: از Compile تا Runtime](07-annotations-and-reflection-compile-to-runtime.md)
8. [Exception در مسیر Request](08-exceptions-on-the-request-path.md)
9. [از Source تا Artifact قابل اجرا](09-from-source-to-runnable-artifact.md)

خروجی این سطح: می‌توانید لایه‌های پشته را روی کاغذ بکشید، مسیر یک Request را مرحله‌به‌مرحله بگویید، و برای Reference، Collection، Generic و Annotation چرخهٔ حیات توضیح دهید — نه فقط سینتکس.

### سطح دوم: Daily Use (مسیر روزمرهٔ سرویس)

10. [HTTP و قرارداد Client–Server](10-http-and-client-server-contract.md)
11. [Servlet Container و چرخهٔ Servlet/Filter](11-servlet-container-and-filter-lifecycle.md)
12. [Spring Boot Bootstrap: از main تا Ready](12-spring-boot-bootstrap-main-to-ready.md)
13. [IoC و Bean Lifecycle](13-ioc-and-bean-lifecycle.md)
14. [از DispatcherServlet تا Controller و Service](14-dispatcherservlet-to-controller-service.md)
15. [Validation، Serialization و Response](15-validation-serialization-and-response.md)
16. [پیکربندی خارجی و Profile](16-externalized-config-and-profiles.md)
17. [لاگ، Correlation و Stack Trace در Framework](17-logging-correlation-and-framework-stacktraces.md)

خروجی این سطح: یک درخواست HTTP را از ورود به Container تا خروج JSON ردگیری می‌کنید، می‌گویید Bean کی ساخته می‌شود، و می‌دانید Validation و Serialization کجای مسیر هستند.

### سطح سوم: Intermediate (داده، همزمانی، پایداری)

18. [JDBC خام: Connection، Statement، ResultSet](18-raw-jdbc-connection-statement-resultset.md)
19. [Connection Pool و چرخهٔ امانت اتصال](19-connection-pool-borrow-lifecycle.md)
20. [Transaction: مرز، Propagation، Commit و Rollback](20-transactions-boundary-propagation-commit-rollback.md)
21. [JPA/Hibernate: Entity Lifecycle و Persistence Context](21-jpa-entity-lifecycle-and-persistence-context.md)
22. [Thread درخواست، Blocking I/O و Pool](22-request-thread-blocking-io-and-pools.md)
23. [Caching و Invalidation در مسیر خواندن](23-caching-and-invalidation-on-read-path.md)
24. [Messaging در بک‌اند: Publish و Consume](24-messaging-publish-and-consume.md)
25. [تست: از Unit تا E2E و چرخهٔ Testcontext](25-testing-unit-to-e2e-and-testcontext.md)

خروجی این سطح: مسیر داده را از Pool تا Commit می‌کشید، Entity را در حالت‌های JPA تشخیص می‌دهید، و می‌دانید تست هر لایه چه چیزی را واقعاً اثبات می‌کند.

### سطح چهارم: Advanced و Expert

26. [Spring Security Filter Chain و هویت Request](26-spring-security-filter-chain-and-request-identity.md)
27. [Idempotency، Retry و Outbox در مرز سرویس](27-idempotency-retry-and-outbox.md)
28. [Observability یک Request: Trace، Metric، Log](28-request-observability-trace-metric-log.md)
29. [Capacity و تنگناها روی مسیر بحرانی](29-capacity-and-critical-path-bottlenecks.md)
30. [از Monolith ماژولار تا Microservice](30-modular-monolith-to-microservice.md)
31. [Reactive در برابر Virtual Thread: تصمیم مسیر I/O](31-reactive-vs-virtual-threads-io-decision.md)
32. [آزمایشگاه‌های دست‌به‌کیبورد و پروژه‌های Expert](32-hands-on-labs-and-expert-projects.md)
33. [مرجع فشرده، واژه‌نامه و چک‌لیست Production](33-reference-glossary-and-checklists.md)

خروجی این سطح: هویت Request را در Security Chain ردگیری می‌کنید، مرز سرویس را برای Retry/Outbox طراحی می‌کنید، یک Request را با Trace دنبال می‌کنید، و بین Blocking، Virtual Thread و Reactive با دلیل انتخاب می‌کنید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر حس می‌کنید «همه‌چیز کار می‌کند ولی نمی‌دانم چرا»: از فصل ۱ و ۲ شروع کنید.
2. اگر Spring می‌نویسید ولی Bootstrap و Bean مبهم است: ۱۰ تا ۱۷، و همزمان [spring-boot](../spring-boot/00-README.md).
3. اگر `@Transactional` و JPA جعبهٔ سیاه‌اند: ۱۸ تا ۲۱ و [java-persistence](../java-persistence/00-README.md).
4. اگر امنیت و عملیات Production مهم است: ۲۶ تا ۳۱ و [spring-security](../spring-security/00-README.md).
5. فصل ۳۳ را کنار دست بگذارید؛ برای مرور و حادثه است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است. موضوعات سنگین در ستون فقرات **خلاصهٔ چرخه** می‌گیرند و جزئیات در مجموعهٔ تخصصی است.

## ۵. ارتباط با مجموعه‌های دیگر

### تخصصی‌های این مسیر (هم‌پوشه)

| موضوع | مجموعه |
|--------|--------|
| Spring Boot، IoC، MVC، Actuator | [spring-boot](../spring-boot/00-README.md) |
| JDBC، Pool، JPA، Transaction | [java-persistence](../java-persistence/00-README.md) |
| Authentication، Authorization، JWT | [spring-security](../spring-security/00-README.md) |

### عمق موجود در مخزن

| موضوع | کجا بروید |
|--------|-----------|
| JVM، حافظه، GC، JIT | [java-internals](../java-internals/00-README.md) |
| Thread، Executor، Virtual Thread | [java-threads](../java-threads/00-README.md) |
| Race، قفل، JMM | [java-concurrency](../java-concurrency/00-README.md) |
| Lambda و Functional Interface | [java-functional](../java-functional/00-README.md) |
| Exception و Stack Trace | [exceptions](../exceptions/00-README.md) |
| I/O و NIO | [java-io-nio](../java-io-nio/00-README.md) |
| Compile، Build، Maven | [build-and-maven](../build-and-maven/00-README.md) |
| Reactive و WebFlux | [java-reactive](../java-reactive/00-README.md) |
| HTTP و پروتکل‌ها | [communication-protocols](../../network/communication-protocols/00-README.md) |
| Message Broker | [message-brokers](../../network/message-brokers/00-README.md) |
| Microservices | [microservices](../../architecture/microservices/00-README.md) |
| Capacity Planning | [backend-capacity](../../architecture/backend-capacity/00-README.md) |
| Docker و Image | [docker](../../devops/docker/00-README.md) |
| Config در Kubernetes | [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) |

## ۶. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱+ (HotSpot؛ Temurin / Corretto)
- Maven یا Gradle
- یک پروژهٔ Spring Boot با `spring-boot-starter-web` و `spring-boot-starter-data-jpa`
- دیتابیس محلی (PostgreSQL یا H2 برای شروع)
- IDE با Debugger و توانایی Breakpoint روی Filter/Interceptor
- اختیاری: Docker برای DB و Broker

نسخهٔ JDK و Spring Boot را در ابتدای تمرین یادداشت کنید؛ رفتار جزئی بین نسخه‌ها فرق می‌کند، مدل ذهنی چرخهٔ حیات ثابت می‌ماند.
