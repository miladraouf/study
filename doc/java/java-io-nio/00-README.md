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

# راهنمای جامع `java.io` و `java.nio`؛ از Stream کلاسیک تا NIO.2 و سطح Expert

این مجموعه برای برنامه‌نویس جاوایی است که می‌خواهد **همهٔ قابلیت‌های عملی** پکیج‌های `java.io`، `java.nio`، `java.nio.file`، `java.nio.channels` و `java.nio.charset` را از صفر بفهمد و در پروژهٔ واقعی درست انتخاب کند: چه وقت Stream، چه وقت Channel، چه وقت Buffer، و چه وقت Files/Path کافی است.

> «IO در جاوا» فقط `FileInputStream` نیست. یک لایهٔ API روی File Descriptor (توصیف‌گر فایل) سیستم‌عامل، Encoding (کدگذاری متن)، و مدل‌های Blocking / Non-blocking / Asynchronous است. بدون مدل ذهنی درست، هم leak می‌سازید هم کد کند.

## ۱. موضوع در یک نگاه

در یک جریان معمولی خواندن/نوشتن:

1. برنامهٔ شما یک منبع دارد: فایل، Socket، Pipe، حافظه، یا Console.
2. یا از **Stream** (`InputStream` / `Reader`) استفاده می‌کنید، یا از **Channel + Buffer** (مدل NIO).
3. بایت خام از بایتِ متن فرق دارد؛ بین آن‌ها **Charset** (مثل UTF-8) می‌نشیند.
4. برای کار روزمره با فایل و Directory، API مدرن **NIO.2** (`Path`، `Files`) معمولاً جایگزین `java.io.File` است.
5. برای مقیاس بالا روی شبکه، Selector و Non-blocking Channel وارد می‌شوند؛ برای فایل بزرگ، Memory-Mapped و `transferTo` مهم‌اند.

سه پرسش قبل از هر تصمیم IO:

- **داده بایت است یا کاراکتر؟** اگر متن است، Charset را صریح مشخص کنید.
- **حجم و الگو چیست؟** چند بایت گاه‌به‌گاه، یا گیگابایت، یا هزاران اتصال هم‌زمان؟
- **کدام API؟** Stream کلاسیک، NIO.2 Files، FileChannel، یا Selector/Async؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- سلسله‌مراتب `InputStream` / `OutputStream` و `Reader` / `Writer`؛
- Buffering، Filter Streamها، `DataInput`/`DataOutput`، `PrintWriter`؛
- Serialization با `ObjectInputStream` / `ObjectOutputStream` (مدل ذهنی + دام‌ها)؛
- `RandomAccessFile` و دسترسی موقعیتی؛
- Bufferهای NIO: `ByteBuffer`، viewها، Direct در برابر Heap؛
- Channelها: `FileChannel`، Socket Channel، Pipe، Scatter/Gather؛
- NIO.2: `Path`، `Files`، Attribute، `WatchService`، Atomic Move؛
- Charset، Encoder/Decoder و دام‌های Encoding؛
- Selector و Non-blocking I/O؛
- Asynchronous Channelها (AIO)؛
- Memory-Mapped File، عملکرد، leak و امنیت Path Traversal؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش سینتکس جاوا و OOP از صفر؛
- پیاده‌سازی کامل HTTP Server یا Netty از صفر (فقط مدل ذهنی و مقایسه)؛
- JNI عمیق و FFM فراتر از ارتباط با Direct Buffer؛
- فایل‌سیستم خاص یک OS به‌عنوان موضوع اصلی؛
- Exploitنویسی یا دور زدن کنترل دسترسی.

پیش‌فرض مخاطب: کلاس، Exception، Generic پایه، و آشنایی سطحی با فایل و ترمینال دارید. دانش عمیق شبکه یا OS لازم نیست؛ در فصل‌های پیش‌نیاز ساخته می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: فایل، File Descriptor و مدل بایت از دید OS](01-prerequisites-files-fd-and-bytes.md)
2. [نقشهٔ پکیج‌ها: `java.io` در برابر `java.nio` و زیرپکیج‌ها](02-package-map-io-vs-nio.md)
3. [بایت در برابر کاراکتر و نقش Charset](03-bytes-vs-characters-and-charset.md)
4. [مدل ذهنی: Stream، Channel و Buffer](04-mental-model-stream-channel-buffer.md)
5. [Exception، `try-with-resources` و بستن منابع](05-exceptions-try-with-resources-and-closing.md)

خروجی این سطح: می‌توانید بگویید داده کجا «بایت» است و کجا «متن»، تفاوت Stream با Channel را روی کاغذ بکشید، و منبع را بدون leak ببندید.

### سطح دوم: Daily Use (روزمره)

6. [سلسله‌مراتب `InputStream` و `OutputStream`](06-inputstream-outputstream-hierarchy.md)
7. [سلسله‌مراتب `Reader` و `Writer`](07-reader-writer-hierarchy.md)
8. [API کلاسیک `File` و محدودیت‌هایش](08-classic-file-api-and-limits.md)
9. [Buffering، Filter Stream و چاپ متنی](09-buffering-filters-and-printing.md)
10. [NIO.2 روزمره: `Path` و `Files`](10-nio2-path-and-files-everyday.md)

خروجی این سطح: فایل متنی و باینری را با API درست می‌خوانید/می‌نویسید، Buffer می‌گذارید، و برای کار جدید از `Path`/`Files` استفاده می‌کنید.

### سطح سوم: Intermediate (میانی)

11. [`DataInput` / `DataOutput` و فرمت باینری](11-datainput-dataoutput-and-binary.md)
12. [Serialization با Object Stream](12-object-serialization.md)
13. [`RandomAccessFile` و دسترسی موقعیتی](13-random-access-file.md)
14. [`ByteBuffer` و Bufferهای typed](14-bytebuffer-and-typed-buffers.md)
15. [`FileChannel`، انتقال صفرکپی و Scatter/Gather](15-filechannel-transfer-scatter-gather.md)
16. [Charset Encoder/Decoder و `CharBuffer`](16-charset-encoder-decoder-charbuffer.md)

خروجی این سطح: پروتکل باینری ساده می‌نویسید، Buffer را flip/clear درست مدیریت می‌کنید، و بین Serialization و فرمت صریح انتخاب آگاهانه می‌کنید.

### سطح چهارم: Advanced و Expert

17. [Memory-Mapped File و `MappedByteBuffer`](17-memory-mapped-files.md)
18. [Non-blocking I/O، SelectableChannel و Selector](18-nonblocking-selector.md)
19. [Asynchronous Channelها (AIO)](19-asynchronous-channels.md)
20. [`WatchService`، Attribute و عملیات اتمیک فایل‌سیستم](20-watchservice-attributes-atomic-ops.md)
21. [امنیت Path، فایل موقت، و ضد leak](21-security-temp-files-and-leak-prevention.md)
22. [جزئیات داخلی و Performance: Direct Buffer، Page Cache](22-internals-and-performance.md)
23. [آزمایشگاه عملی و پروژه‌های Expert](23-hands-on-labs-and-expert-projects.md)
24. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](24-reference-glossary-and-checklists.md)

خروجی این سطح: برای سرویس پرترافیک یا فایل خیلی بزرگ API درست را انتخاب می‌کنید، Selector/AIO را در جای خودش به کار می‌برید، و مشکل کندی یا leak را به لایهٔ درست نسبت می‌دهید.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر فقط مدل ذهنی می‌خواهید: فصل‌های ۱ تا ۵.
2. اگر هر روز فایل می‌خوانید/می‌نویسید: ۶ تا ۱۰ را تمرین کنید.
3. اگر فرمت باینری، Channel یا Encoding دقیق لازم دارید: ۱۱ تا ۱۶.
4. اگر سرور، فایل عظیم، یا Observability عملکرد می‌خواهید: ۱۷ تا ۲۳.
5. فصل ۲۴ را کنار دست بگذارید؛ واژه‌نامه و چک‌لیست برای مرور سریع است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. محیط پیشنهادی برای تمرین

- JDK 17 یا ۲۱ LTS (Temurin / Oracle / Corretto)
- یک IDE یا ترمینال + ویرایشگر
- فضای دیسک کافی برای فایل‌های آزمایشی چند مگابایتی
- اختیاری: ابزار `lsof` / Resource Monitor برای دیدن Handleهای باز

نسخهٔ JDK را با `java -version` ثبت کنید؛ رفتار برخی APIهای NIO.2 و جزئیات AIO بین پلتفرم‌ها فرق جزئی دارد.
