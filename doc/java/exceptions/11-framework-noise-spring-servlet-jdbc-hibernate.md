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

**هدف یادگیری:** در اپلیکیشن واقعی، به‌ویژه اسپرینگ، بخش‌های تکراری Trace را بشناسید و مستقیم به لایهٔ مفید بروید.

**پیش‌نیاز:** [فصل ۸](08-filtering-your-code-vs-framework-frames.md)

**خروجی پایان فصل:** Trace ثبت سفارش را به ورود وب، کد شما، ORM و JDBC، و درایور تقسیم می‌کنید.

---

## ۱۱.۱ طول Trace اسپرینگ مسیر عبور است نه تعداد اشکال

هر درخواست از لایه‌های زیادی رد می‌شود. اتصال‌دهنده، سرولت، فیلتر، `DispatcherServlet`، رهگیر، کنترلر، سرویس، مخزن، ORM، JDBC، درایور. تقریباً همه در پشته می‌آیند و بیشترشان برای علت اشکال بی‌ربط‌اند. ظرف تامکت یا جتی نویز مسیر است. بعد سرولت و فیلتر، بعد دیسپچر، بعد وفق‌دهنده و پراکسی AOP، بعد کنترلر شما که ورود اپلیکیشن است، بعد سرویس شما که منطق است، بعد اسپرینگ دیتا و مخزن، بعد هایبرنت یا JPA، بعد JDBC، و آخر درایور و `SQLException` که اغلب علت ریشه است. سفارش مشتری ۴۲ این راه را می‌رود حتی وقتی فقط قید کد سفارش شکسته.

اگر در `at` این نام‌ها را دیدید لایه را این‌طور بخوانید. `StandardWrapperValve` و `ApplicationFilterChain` ظرف و فیلترند. `DispatcherServlet` و `RequestMappingHandlerAdapter` اسپرینگ MVCاند. `TransactionInterceptor` و پراکسی CGLIB یعنی AOP و تراکنش. پکیج شما با `controller` یا `service` اپلیکیشن است. `SessionImpl` و `Loader` و هایبرنت ORMاند. `HikariProxyConnection` و `ClientPreparedStatement` استخر و درایورند. نوع بیرونی اسپرینگ را هم ترجمه کنید نه علت. `NestedServletException` خطای پردازش درخواست است و Cause را بخوانید. `HttpMessageNotReadableException` یعنی JSON یا بدنه نامعتبر. `MethodArgumentNotValidException` اعتبارسنجی فیلدهاست. `NoHandlerFoundException` یعنی مسیر نگاشت نیست. `DataAccessException` و زیرکلاس‌هایش خطای دسترسی داده‌اند و Cause یعنی JDBC یا SQL. `TransactionSystemException` یعنی commit یا rollback و Cause مهم است. `BeanCreationException` مال شروع است و Cause زنجیرهٔ ساخت Bean. در اسپرینگ تقریباً همیشه Cause را جدی‌تر از نام بیرونی بگیرید.

## ۱۱.۲ پیام طلایی اغلب آخرین SQL است نه فریم Flush

اغلب آخرین Cause شبیه این است. `SQLIntegrityConstraintViolationException: Duplicate entry 'X' for key 'uk_...'`. یا `org.hibernate.exception.SQLGrammarException` و زیرش `SQLSyntaxErrorException: Unknown column '...'`. اول پیام SQL را بخوانید. بعد فریم مخزن یا موجودیت خودتان را پیدا کنید. SQL لاگ‌شده را اگر فعال است با شما مقایسه کنید. فریم Session و Flush را به‌عنوان مقصر منطقی باز نکنید. ستون ناشناس یعنی نگاشت یا مهاجرت، نه این‌که هایبرنت «خراب» است.

یک خطا در اسپرینگ ممکن است چند بار لاگ شود. `@ControllerAdvice` لاگ می‌کند. چارچوب هم در صفحهٔ خطا لاگ می‌کند. کلاینت قطع می‌کند و `ClientAbortException` جدا می‌آید. همان الگوریتم فصل ۷ است. یک شناسهٔ همبستگی، یک علت ریشه، بقیه ثانویه. اگر مشتری اتصال را بعد از خطای قید ببندد، Broken pipe پیامد است نه اشکال دوم.

در این خلاصه ریشه و فایل اول این است. بیرون `DataIntegrityViolationException`. بعد `ConstraintViolationException`. آخر `SQLIntegrityConstraintViolationException: Duplicate entry 'AB-1' for key 'uk_code'` از MySQL، بعد `OrderRepository.save` و `OrderService.create` خط ۴۴. تکراری روی `uk_code` با مقدار `AB-1`. منطق یکتایی در `OrderService.create` یا ورودی صداکننده است. خط صفر مخزن اگر متد تولیدشدهٔ اسپرینگ دیتا باشد عجیب نیست. حقیقت در پیام SQL است و تصمیم در سرویس.

## ۱۱.۳ جمع‌بندی

چارچوب Trace را باد می‌کند و شما فیلتر می‌کنید. برای داده آخرین Cause از جنس SQL است. برای وب کنترلر و سرویس خودتان است. برای شروع Cause داخل `BeanCreationException` است.

فصل بعد همین یک‌بار لاگ کردن در مرز را با شناسهٔ همبستگی کامل می‌کند تا سه لایه یک حادثه را سه حادثه نشان ندهند.

---

**قبلی:** [۱۰. Wrapping](10-wrapping-rethrow-and-preserving-cause.md) · **بعدی:** [۱۲. Logging حرفه‌ای](12-professional-exception-logging-mdc-correlation.md)
