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

# راهنمای جامع Spring Boot؛ از Bootstrap تا سطح Expert

این مجموعه عمق تخصصی **Spring Boot** و لایهٔ Web/MVC آن است. ستون فقرات مسیر بک‌اند در [java-backend](../java-backend/00-README.md) چرخهٔ حیات را خلاصه می‌کند؛ اینجا همان چرخه را تا جزئیات IoC (وارونگی کنترل)، Auto-Configuration (پیکربندی خودکار)، DispatcherServlet و Actuator باز می‌کنیم.

> Spring Boot «جادو» نیست. یک Opinionated Setup (راه‌اندازی با پیش‌فرض‌های قوی) روی Spring Framework است: Classpath را می‌بیند، Auto-Configuration را شرطی فعال می‌کند، Embedded Server (سرور توکار) را بالا می‌آورد، و ApplicationContext (بافت برنامه) را تا حالت Ready می‌رساند.

## ۱. موضوع در یک نگاه

جریان Bootstrap معمولی:

```text
main() → SpringApplication.run
  → Environment و PropertySourceها
  → ایجاد ApplicationContext
  → بارگذاری BeanDefinitionها و Auto-Configuration
  → ساخت و تزریق Beanها (Lifecycle Callbacks)
  → شروع Embedded Web Server
  → ApplicationReadyEvent
```

سه پرسش قبل از هر تصمیم Spring Boot:

- **این رفتار از کد من است، از Auto-Configuration، یا از Starter؟**
- **این Bean چه Scopeای دارد و کی Destroy می‌شود؟**
- **Request الان در کدام لایه است: Filter، Interceptor، Controller Advice، یا Controller؟**

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- تفاوت Spring Framework و Spring Boot؛
- Starter، BOM و وابستگی‌ها؛
- Bootstrap، Environment، Profile و Externalized Configuration؛
- IoC، DI، Bean Lifecycle، Scope، Conditional؛
- Spring MVC: DispatcherServlet، HandlerMapping، Argument Resolver، Return Value Handler؛
- Validation، Exception Handling، Content Negotiation؛
- Actuator، Testing Sliceها، و ساخت Custom Starter در حد عملی؛
- آزمایشگاه، واژه‌نامه و چک‌لیست.

عمداً خارج (ارجاع):

- JDBC/JPA عمیق → [java-persistence](../java-persistence/00-README.md)؛
- Security Filter Chain → [spring-security](../spring-security/00-README.md)؛
- WebFlux/Reactive → [java-reactive](../java-reactive/00-README.md)؛
- JVM و Thread عمیق → [java-internals](../java-internals/00-README.md) و [java-threads](../java-threads/00-README.md).

پیش‌فرض مخاطب: جاوا روزمره + حداقل یک بار اجرای پروژهٔ Spring Boot. از صفرِ زبان شروع نمی‌کنیم.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations

1. [Spring در برابر Spring Boot و مدل ذهنی پشته](01-spring-vs-spring-boot-mental-model.md)
2. [Starter، BOM و آنچه Classpath واقعاً فعال می‌کند](02-starters-bom-and-classpath-activation.md)
3. [از `SpringApplication.run` تا ApplicationContext](03-springapplication-run-to-applicationcontext.md)
4. [Environment، PropertySource و ترتیب اولویت](04-environment-propertysource-and-precedence.md)
5. [Profile و جداسازی محیط‌ها](05-profiles-and-environment-separation.md)

خروجی این سطح: می‌گویید Boot چه چیزی را خودکار می‌کند، Property از کجا می‌آید، و Context کی Ready می‌شود.

### سطح دوم: Daily Use

6. [ساختار پروژه و Conventionهای روزمره](06-project-structure-and-everyday-conventions.md)
7. [تزریق وابستگی: Constructor، Setter و Field](07-dependency-injection-styles.md)
8. [Bean Lifecycle: Construct تا Destroy](08-bean-lifecycle-construct-to-destroy.md)
9. [کنترلرهای REST: Mapping و Binding](09-rest-controllers-mapping-and-binding.md)
10. [Validation و `@ControllerAdvice`](10-validation-and-controlleradvice.md)
11. [لاگ و Actuator پایه برای روزمره](11-logging-and-actuator-basics.md)

خروجی این سطح: یک API REST استاندارد با Validation و Advice می‌نویسید و می‌دانید Bean کی ساخته/خراب می‌شود.

### سطح سوم: Intermediate

12. [DispatcherServlet و زنجیرهٔ Handler](12-dispatcherservlet-and-handler-chain.md)
13. [Filter، Interceptor و ترتیب اجرا](13-filters-interceptors-and-order.md)
14. [Content Negotiation و MessageConverter](14-content-negotiation-and-messageconverters.md)
15. [Scopeها: Singleton، Request، Session و Proxy](15-scopes-singleton-request-session-proxy.md)
16. [`@Conditional` و مکانیزم Auto-Configuration](16-conditional-and-autoconfiguration-mechanism.md)
17. [تست: `@SpringBootTest`، MockMvc و Sliceها](17-testing-springboottest-mockmvc-slices.md)

خروجی این سطح: مسیر Request را داخل MVC می‌کشید، Conditional را می‌خوانید، و تست لایه را درست انتخاب می‌کنید.

### سطح چهارم: Advanced و Expert

18. [Embedded Server: Tomcat و چرخهٔ Connector](18-embedded-server-tomcat-connector-lifecycle.md)
19. [AOP در Spring: Proxy و Advice](19-spring-aop-proxy-and-advice.md)
20. [ساخت Starter و Auto-Configuration سفارشی](20-custom-starter-and-autoconfiguration.md)
21. [Observability: Micrometer و Endpointهای عملیاتی](21-observability-micrometer-and-ops-endpoints.md)
22. [دام‌های Production و عیب‌یابی Bootstrap](22-production-pitfalls-and-bootstrap-diagnostics.md)
23. [آزمایشگاه عملی و پروژه‌های Expert](23-hands-on-labs-and-expert-projects.md)
24. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](24-reference-glossary-and-checklists.md)

خروجی این سطح: Bootstrap را عیب‌یابی می‌کنید، Starter سفارشی می‌سازید، و رفتار Proxy/AOP را در Production توضیح می‌دهید.

## ۴. نحوهٔ استفاده

1. اگر فقط «پروژه Boot می‌سازم» بلد هستید: ۱ تا ۵.
2. اگر هر روز Controller می‌نویسید: ۶ تا ۱۱، بعد ۱۲ و ۱۳.
3. برای Production و سفارشی‌سازی: ۱۸ تا ۲۲.
4. همراهی با ستون فقرات: فصل‌های ۱۲–۱۷ در [java-backend](../java-backend/00-README.md).

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا |
|--------|-----|
| ستون فقرات بک‌اند | [java-backend](../java-backend/00-README.md) |
| داده و Transaction | [java-persistence](../java-persistence/00-README.md) |
| امنیت | [spring-security](../spring-security/00-README.md) |
| Config در کانتینر | [app-to-image-and-k8s-config](../../devops/app-to-image-and-k8s-config/00-README.md) |
| Build و Packaging | [build-and-maven](../build-and-maven/00-README.md) |

## ۶. محیط پیشنهادی

- JDK 17 یا ۲۱+
- Spring Boot 3.x
- Maven یا Gradle
- IDE با پشتیبانی Spring (Navigation به Auto-Configuration کمک می‌کند)
