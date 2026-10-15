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

مجموعه‌های مربوط به Runtime جاوا، همزمانی، I/O، Exception، Build و پیچیدگی الگوریتمی.

بازگشت به [فهرست کل](../00-README.md).

| مجموعه | خلاصه |
|--------|--------|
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

1. `java-internals` (مدل ذهنی Runtime)
2. `exceptions` و `java-functional` (روزمره)
3. `java-threads` → `java-concurrency`
4. `java-reactive` بعد از Thread و آشنایی با I/O ناهم‌زمان
5. `java-io-nio` و `build-and-maven` به‌موازات نیاز پروژه
6. `big-o-complexity` وقتی درگیر هزینهٔ الگوریتم شدید
