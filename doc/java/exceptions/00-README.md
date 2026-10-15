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

# راهنمای مسلط شدن به Exception؛ از مبانی تا شکار Root Cause در لاگ

این مجموعه برای برنامه‌نویسی است که Exception (استثنا) را «می‌شناسد»، اما وقتی ترمینال پر از Stack Trace (ردیابی پشته) می‌شود، نمی‌داند از کجا شروع کند، کدام خط مهم است، و چطور Root Cause (علت ریشه‌ای) را از نویز Framework جدا کند.

> هدف عملی: بعد از این مسیر، یک بلوک لاگ صدخطی را در کمتر از یک دقیقه اسکن کنید و بگویید «کدام Exception»، «کجا پرتاب شده»، «علت واقعی چیست»، و «اولین فایلی که باید باز کنم کدام است».

## ۱. موضوع در یک نگاه

هر Exception سه لایهٔ اطلاعات دارد:

1. **نوع و پیام** — چه چیزی شکست خورده (مثلاً `NullPointerException` یا `DataIntegrityViolationException`).
2. **Stack Trace** — مسیر فراخوانی متدها تا لحظهٔ پرتاب؛ از بالا (نقطهٔ پرتاب) به پایین (نزدیک ورود به برنامه).
3. **زنجیرهٔ Cause** — Exceptionهای تودرتو با `Caused by:` که اغلب علت واقعی در **آخرین** Cause است.

سه پرسش قبل از هر Debug (اشکال‌زدایی):

- **این خطا جدید است یا تکرار یک خطای قدیمی؟** (Flood / Retry)
- **کدام فریم متعلق به کد من است؟** (نه Tomcat، نه Spring، نه Hibernate)
- **پیام بیرونی مهم است یا Cause درونی؟** (Wrapping)

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- سلسله‌مراتب `Throwable` / `Exception` / `Error` و Checked در برابر Unchecked؛
- `try` / `catch` / `finally` / `try-with-resources` و الگوهای پرتاب مجدد؛
- خواندن خط‌به‌خط Stack Trace، `Caused by`، `Suppressed`، و `... N more`؛
- روش سیستماتیک شکار مشکل در لاگ شلوغ ترمینال یا فایل Log؛
- جدا کردن فریم‌های Application از Library / Framework / Container؛
- کاتالوگ Exceptionهای رایج JDK و معنی عملی آن‌ها؛
- Logging صحیح Exception، Correlation Id، و جلوگیری از Flood؛
- نویز Stack Trace در Spring، Servlet، JDBC/Hibernate (در حد خواندن لاگ، نه آموزش کامل Framework)؛
- Exception در Thread، Async و `CompletableFuture`؛
- طراحی استراتژی Exception در لایهٔ Application؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست روزمره.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- جزئیات داخلی Frame در JVM و JIT (→ مجموعهٔ [java-internals](../java-internals/00-README.md)، فصل ۸)؛
- طراحی کامل Error Handling در Microservice از صفر (→ microservices در صورت نیاز)؛
- امنیت Exploit از طریق Exception Message؛
- سینتکس پایهٔ جاوا برای کسی که هرگز کلاس ندیده.

پیش‌فرض مخاطب: جاوا روزمره، IDE، و حداقل یک بار دیدن Stack Trace در ترمینال. مثال‌ها جاوا‌محورند؛ مهارت خواندن Trace به زبان‌های مشابه هم منتقل می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی Exception: چرا وجود دارد و چه زمانی پرتاب می‌شود](01-exception-mental-model.md)
2. [سلسله‌مراتب Throwable: Checked، Unchecked و Error](02-throwable-hierarchy-checked-unchecked-error.md)
3. [ابزار زبان: throw، throws، try/catch/finally و try-with-resources](03-language-tools-try-catch-finally-twr.md)
4. [اولین تماس عملی: چاپ، لاگ و تفاوت printStackTrace با Logger](04-first-contact-printing-and-logging.md)

خروجی این سطح: می‌توانید بگویید Exception چیست، چه تفاوتی با Error دارد، و یک `catch` درست بنویسید بدون بلعیدن خطا.

### سطح دوم: Daily Use (خواندن Trace و شکار در ترمینال) — هستهٔ مجموعه

5. [آناتومی Stack Trace: از بالا به پایین چه می‌خوانیم](05-stack-trace-anatomy-top-to-bottom.md)
6. [زنجیرهٔ Cause، Suppressed و «... N more»](06-caused-by-suppressed-and-more-lines.md)
7. [روش شکار در لاگ شلوغ: ترتیب اسکن ترمینال](07-hunting-in-noisy-terminal-logs.md)
8. [فیلتر ذهنی: کد من در برابر Framework و Library](08-filtering-your-code-vs-framework-frames.md)
9. [کاتالوگ Exceptionهای رایج JDK و معنی عملی](09-common-jdk-exceptions-catalog.md)

خروجی این سطح: یک بلوک لاگ واقعی را اسکن می‌کنید، Root Cause را پیدا می‌کنید، و می‌دانید کدام فایل/خط را اول باز کنید.

### سطح سوم: Intermediate (میانی)

10. [Wrapping، Rethrow و حفظ Cause](10-wrapping-rethrow-and-preserving-cause.md)
11. [نویز Framework: Spring، Servlet، JDBC و Hibernate در Trace](11-framework-noise-spring-servlet-jdbc-hibernate.md)
12. [Logging حرفه‌ای Exception: سطح، MDC و Correlation](12-professional-exception-logging-mdc-correlation.md)
13. [Flood، Retry و چند Exception پشت‌سرهم](13-flood-retry-and-cascading-exceptions.md)

خروجی این سطح: می‌توانید Exception را درست Wrap کنید، Trace فریم‌ورک را «نویز» تشخیص دهید، و لاگ تکراری را از علت واحد جدا کنید.

### سطح چهارم: Advanced و Expert

14. [طراحی استراتژی Exception در لایه‌های Application](14-exception-strategy-across-application-layers.md)
15. [Exception در Thread، Async و CompletableFuture](15-exceptions-in-threads-async-completablefuture.md)
16. [هزینهٔ Exception، fillInStackTrace و دام‌های Performance](16-exception-cost-fillinstacktrace-performance.md)
17. [آزمایشگاه عملی، واژه‌نامه و چک‌لیست‌های روزمره](17-labs-glossary-and-checklists.md)

خروجی این سطح: استراتژی لایه به لایه طراحی می‌کنید، خطای Async را گم نمی‌کنید، و می‌دانید کجا Exception ابزار کنترل‌جریان نیست.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر فقط می‌خواهید «لاگ ترمینال را بخوانید»: فصل‌های ۵ تا ۸ را در اولویت بگذارید؛ بعد ۹ و ۱۳.
2. اگر مبانی ضعیف است: از ۱ تا ۴ شروع کنید، سپس ۵ تا ۸.
3. اگر در پروژهٔ Spring/JDBC کار می‌کنید: بعد از ۸، فصل ۱۱ را جدی بگیرید.
4. اگر مسئول کیفیت لاگ Production هستید: ۱۲، ۱۳، ۱۴.
5. فصل ۱۷ را کنار دست بگذارید؛ چک‌لیست شکار برای لحظهٔ حادثه است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا بروید |
|--------|-----------|
| Frame، Stack JVM، جزئیات Runtime | [java-internals — فصل ۸](../java-internals/08-stack-traces-exceptions-and-frames.md) |
| Thread Dump و Deadlock | [java-internals — فصل ۱۰](../java-internals/10-threads-from-jvm-view-states-dumps-deadlocks.md) |
| لاگ و Observability در سطح پلتفرم | در صورت نیاز مجموعه‌های ops / microservices |

## ۶. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱
- یک پروژهٔ کوچک کنسولی یا Spring Boot ساده
- ترمینال (PowerShell / bash) برای دیدن خروجی خام
- اختیاری: IDE Debugger فقط برای تأیید حدس بعد از خواندن Trace — نه جایگزین خواندن لاگ
