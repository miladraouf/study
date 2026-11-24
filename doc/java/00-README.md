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

# دستهٔ جاوا و زبان

مجموعه‌های مربوط به بک‌اند جاوا (ستون فقرات و تخصصی‌ها)، Runtime، همزمانی، I/O، Exception، Build و پیچیدگی الگوریتمی.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
| [java-backend](java-backend/00-README.md) | ستون فقرات بک‌اند جاوا با چرخهٔ حیات؛ Zero → Expert |
| [spring-boot](spring-boot/00-README.md) | Bootstrap، IoC، MVC و Actuator |
| [java-persistence](java-persistence/00-README.md) | JDBC، Pool، JPA/Hibernate و Transaction |
| [spring-security](spring-security/00-README.md) | Authentication، Authorization و Filter Chain |
| [java-internals](java-internals/00-README.md) | Process، حافظه، GC، JIT و مشاهده‌پذیری JVM |
| [java-threads](java-threads/00-README.md) | Thread API، Executor و Virtual Thread |
| [java-concurrency](java-concurrency/00-README.md) | Race، قفل، JMM و تشخیص Contention |
| [java-reactive](java-reactive/00-README.md) | Reactive Streams، Project Reactor و WebFlux |
| [java-functional](java-functional/00-README.md) | Functional Interface، Lambda و Method Reference |
| [java-io-nio](java-io-nio/00-README.md) | Stream کلاسیک تا NIO.2 |
| [exceptions](exceptions/00-README.md) | مدل Exception و خواندن Stack Trace |
| [build-and-maven](build-and-maven/00-README.md) | javac، Artifact و Maven |
| [big-o-complexity](big-o-complexity/00-README.md) | رشد هزینه و Big O در پیمایش مجموعه‌ها |

## ترتیب پیشنهادی داخل دسته

1. `java-backend` (مسیر یکپارچهٔ چرخهٔ حیات؛ نقطهٔ شروع پیشنهادی بک‌اند)
2. هم‌زمان با فصل‌های مرتبط ستون فقرات: `spring-boot`، `java-persistence`، `spring-security`
3. `java-internals` (مدل ذهنی Runtime) وقتی لایهٔ JVM مبهم شد
4. `exceptions` و `java-functional` (روزمره)
5. `java-threads` → `java-concurrency`
6. `java-reactive` بعد از Thread و آشنایی با I/O ناهم‌زمان
7. `java-io-nio` و `build-and-maven` به‌موازات نیاز پروژه
8. `big-o-complexity` وقتی درگیر هزینهٔ الگوریتم شدید
