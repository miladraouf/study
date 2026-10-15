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

# ۱۱. نویز Framework: Spring، Servlet، JDBC و Hibernate در Trace

**هدف یادگیری:** در اپلیکیشن‌های واقعی (به‌ویژه Spring)، بخش‌های تکراری Trace را بشناسید و مستقیم به لایهٔ مفید بروید.

**پیش‌نیاز:** [فصل ۸](08-filtering-your-code-vs-framework-frames.md)

**خروجی پایان فصل:** یک Trace اسپرینگی را به بخش‌های «ورود وب»، «کد شما»، «ORM/JDBC»، «درایور» تقسیم می‌کنید.

---

## ۱. چرا Trace اسپرینگی طولانی است؟

هر Request از لایههای زیادی رد می‌شود: Connector → Servlet → Filter → DispatcherServlet → Interceptor → Controller → Service → Repository → ORM → JDBC → Driver.

تقریباً همهٔ این‌ها در Stack می‌آیند؛ بیشترشان برای علت Bug بی‌ربط‌اند.

## ۲. نقشهٔ لایه‌های رایج در لاگ

```text
Container (Tomcat/Jetty)     ← نویز مسیر
  Servlet / Filter
    DispatcherServlet
      HandlerAdapter / AOP Proxy
        @Controller شما          ← ورود Application
          @Service شما           ★ منطق
            Spring Data / Repo
              Hibernate / JPA
                JDBC
                  Driver / SQLException  ← اغلب Root Cause
```

## ۳. نشانه‌های هر لایه در نام کلاس

| اگر در `at` دیدید | لایه |
|-------------------|------|
| `StandardWrapperValve`، `ApplicationFilterChain` | Container / Filter |
| `DispatcherServlet`، `RequestMappingHandlerAdapter` | Spring MVC |
| `TransactionInterceptor`، `Cglib` Proxy | AOP / Transaction |
| پکیج شما `..controller..` / `..service..` | Application |
| `SessionImpl`، `Loader`، Hibernate | ORM |
| `HikariProxyConnection`، `ClientPreparedStatement` | Pool / Driver |

## ۴. الگوهای Exception بیرونی اسپرینگ

| نوع بیرونی | معمولاً یعنی |
|------------|---------------|
| `NestedServletException` | خطای پردازش Request؛ Cause را بخوان |
| `HttpMessageNotReadableException` | JSON/Body نامعتبر |
| `MethodArgumentNotValidException` | Validation فیلدها |
| `NoHandlerFoundException` | مسیر Mapping نیست |
| `DataAccessException` و زیرکلاس‌ها | خطاهای دسترسی داده؛ Cause = JDBC/SQL |
| `TransactionSystemException` | Commit/Rollback؛ Cause مهم است |
| `BeanCreationException` | Startup؛ Cause زنجیرهٔ ساخت Bean |

قانون: در Spring تقریباً همیشه **Cause** را جدی‌تر از نام بیرونی بگیرید.

## ۵. Hibernate / JDBC — کجا پیام طلایی است؟

اغلب آخرین Cause شبیه این است:

```text
Caused by: java.sql.SQLIntegrityConstraintViolationException: Duplicate entry 'X' for key 'uk_...'
```

یا:

```text
Caused by: org.hibernate.exception.SQLGrammarException
Caused by: java.sql.SQLSyntaxErrorException: Unknown column '...'
```

قدم‌ها:

1. پیام SQL را بخوانید.
2. فریم Repo / Entity شما را پیدا کنید.
3. SQL لاگ‌شده (اگر فعال است) را با Schema مقایسه کنید.
4. Session/Flush فریم‌ورک را به‌عنوان «مقصر منطقی» باز نکنید.

## ۶. چندبار لاگ شدن یک خطا در Spring

ممکن است ببینید:

1. `@ControllerAdvice` لاگ می‌کند؛
2. Framework هم در Error Page لاگ می‌کند؛
3. Client قطع می‌کند و `ClientAbortException` جدا می‌آید.

همان الگوریتم فصل ۷: یک Correlation Id، یک Root Cause، بقیه را ثانویه بدانید.

## ۷. تمرین سریع

در این خلاصه، Root و فایل اول را بگویید:

```text
org.springframework.dao.DataIntegrityViolationException: ...
Caused by: org.hibernate.exception.ConstraintViolationException: ...
Caused by: java.sql.SQLIntegrityConstraintViolationException: Duplicate entry 'AB-1' for key 'uk_code'
	at com.mysql...
	at com.acme.order.OrderRepository.save(OrderRepository.java:0)
	at com.acme.order.OrderService.create(OrderService.java:44)
```

پاسخ: Duplicate روی `uk_code` مقدار `AB-1`؛ منطق یکتایی در `OrderService.create` یا ورودی Caller.

## ۸. جمع‌بندی

Framework Trace را باد می‌کند؛ شما فیلتر می‌کنید. برای داده: آخرین SQL Cause. برای وب: Controller/Service خودتان. برای Startup: Cause داخل `BeanCreationException`.

---

**قبلی:** [۱۰. Wrapping](10-wrapping-rethrow-and-preserving-cause.md) · **بعدی:** [۱۲. Logging حرفه‌ای](12-professional-exception-logging-mdc-correlation.md)
