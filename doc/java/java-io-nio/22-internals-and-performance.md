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

# ۲۲. جزئیات داخلی و Performance: Direct Buffer، Page Cache

**هدف یادگیری:** تفاوت Heap `ByteBuffer` با `DirectByteBuffer` را از دید JVM و OS بفهمید؛ نقش Page Cache را در سرعت فایل بدانید؛ و بین Stream، NIO و mmap با جدول تصمیم انتخاب کنید.

**پیش‌نیاز:** [فصل ۱۴ — ByteBuffer](14-bytebuffer-and-typed-buffers.md)، [فصل ۱۵ — FileChannel](15-filechannel-transfer-scatter-gather.md)، [فصل ۱۷ — mmap](17-memory-mapped-files.md)، و عادت بستن منبع در [فصل ۲۱](21-security-temp-files-and-leak-prevention.md).

**خروجی پایان فصل:** می‌توانید بگویید چرا Channel اغلب Direct می‌خواهد؛ اندازهٔ Buffer را آزمایشی انتخاب کنید؛ و برای یک سناریوی مشخص Stream / NIO / mmap را توجیه کنید.

**قبلی:** [فصل ۲۱](21-security-temp-files-and-leak-prevention.md) | **بعدی:** [فصل ۲۳ — آزمایشگاه و پروژه‌ها](23-hands-on-labs-and-expert-projects.md)

---

## ۲۲.۱ Heap ByteBuffer در برابر DirectByteBuffer

```java
ByteBuffer heap = ByteBuffer.allocate(8192);        // روی Heap جاوا
ByteBuffer direct = ByteBuffer.allocateDirect(8192); // خارج از Heap مدیریت‌شده
```

| ویژگی | Heap Buffer | Direct Buffer |
|--------|-------------|---------------|
| محل تقریبی | آرایهٔ `byte[]` روی Heap | حافظهٔ Native هم‌تراز |
| تخصیص | ارزان‌تر و سریع‌تر معمولاً | گران‌تر |
| GC | تحت فشار Heap و کپی/جابجایی | خود بایت‌ها روی Heap نیستند؛ شیء Wrapper هست |
| مناسب JNI / Channel | گاهی نیاز به کپی میانی | مسیر طبیعی برای بسیاری از I/Oهای Native |
| سقف | محدودیت Heap | عملاً `-XX:MaxDirectMemorySize` و حافظهٔ فرایند |

برای خواندن کوچک گاه‌به‌گاه، Heap کافی و ساده‌تر است. برای حلقهٔ داغ شبکه/فایل با Channel، Direct اغلب کپی کمتری به فضای Native می‌دهد.

---

## ۲۲.۲ چرا Direct برای Channel و JNI؟

مسیر سادهٔ ذهنی:

1. OS و بسیاری از syscallها با آدرس حافظهٔ Native کار می‌کنند.
2. اگر داده روی Heap باشد و ممکن است توسط GC جابه‌جا شود، JVM مجبور است قفل موقت یا **کپی به بافر میانی Native** انجام دهد.
3. Direct Buffer از قبل در حافظهٔ ثابت‌تر (از دید آن مسیر) است → مناسب انتقال تکراری.

`FileChannel.write(heapBuffer)` کار می‌کند؛ فقط ممکن است زیر پوست کپی پنهان داشته باشید. برای Benchmark جدی، نوع Buffer را ثابت نگه دارید.

شبکه‌های با Throughput بالا (و کتابخانه‌هایی مثل Netty) روی Direct و Pool کردن Buffer سرمایه‌گذاری می‌کنند تا تخصیص مکرر نکنند.

---

## ۲۲.۳ پاک‌سازی: Cleaner، PhantomReference و مسیر مدرن

از نظر تاریخی، آزادسازی حافظهٔ Direct به مکانیزم‌هایی شبیه **PhantomReference** و **Cleaner** گره خورده بود: وقتی Wrapper جاوا دیگر Reachable نبود، Cleaner حافظهٔ Native را برمی‌گرداند.

پیامدها:

- اگر Reference جاوا را در Cache نگه دارید، حافظهٔ Native هم می‌ماند → شبیه leak.
- فشار GC روی Heap ممکن است دیر Cleaner را اجرا کند در حالی که Native پر شده → `OutOfMemoryError: Direct buffer memory`.
- تخصیص Direct بزرگ پشت‌سرهم بدون بازاستفاده هزینه دارد.

یادداشت مدرن (سطح Expert، وابسته به نسخهٔ JDK):

- APIهای جدیدتر مدیریت حافظهٔ خارج Heap (مثل مسیر Foreign Memory / Arena در نسخه‌های جدیدتر) Lifetime صریح‌تری می‌دهند.
- در کد کلاسیک NIO، همچنان: Bufferهای بزرگ را Pool کنید یا زود رها کنید؛ متریک Direct را جدا از Heap پایش کنید.
- `sun.misc.Unsafe` برای free دستی در کد Application جدید توصیه نمی‌شود.

قاعدهٔ عملی: Direct را برای مسیر داغ کوتاه‌عمر یا Poolشده استفاده کنید؛ برای بافر ۸ کیلوبایتی گاه‌به‌گاه، پیچیدگی‌اش را نخرید.

---

## ۲۲.۴ تعامل با OS Page Cache

وقتی فایل می‌خوانید، سیستم‌عامل معمولاً صفحات را در **Page Cache** (کش صفحه) نگه می‌دارد. خواندن دوم همان فایل از RAM سیستم می‌آید نه لزوماً از دیسک فیزیکی.

نتیجه برای اندازه‌گیری:

- اولین اجرا «سرد» (Cold) است؛ بعدی‌ها «گرم» (Warm).
- مقایسهٔ APIها بدون کنترل گرم/سرد گمراه‌کننده است.
- `transferTo` / zero-copy در مسیر شبکه از همین لایه‌ها و قابلیت OS بهره می‌برد (جزئیات فصل ۱۵).
- mmap فایل را در فضای آدرس نگاشت می‌کند ولی باز هم اغلب از همان Page Cache تغذیه می‌شود.

برای سرویس واقعی: RAM آزاد OS برای Cache فایل‌های داغ حیاتی است؛ فقط بزرگ کردن Buffer جاوا جای Cache سیستم را نمی‌گیرد.

---

## ۲۲.۵ اندازهٔ Buffering

Heuristicهای رایج (شروع کار، نه قانون فیزیک):

| سناریو | شروع پیشنهادی |
|--------|----------------|
| فایل متنی روزمره | ۸–۳۲ KiB (`BufferedInputStream` / `Files` با Buffer پیش‌فرض) |
| کپی باینری محلی | ۶۴–۲۵۶ KiB یا `Files.copy` / `transferTo` |
| Socket پیام کوچک | ۱–۸ KiB؛ یا اندازهٔ نزدیک به پیام |
| Direct در حلقهٔ سرور | Pool با اندازه‌های ثابت (مثلاً ۴KiB / ۱۶KiB) |

خیلی بزرگ: هدر حافظه، TLB، و گاهی کندتر. خیلی کوچک: syscall و فراخوانی بیشتر. **اندازه‌گیری** بر حدس ارجح است.

```java
int[] sizes = {4 * 1024, 16 * 1024, 64 * 1024, 256 * 1024};
for (int size : sizes) {
    long t0 = System.nanoTime();
    copyWithBuffer(src, dst, size);
    long ms = (System.nanoTime() - t0) / 1_000_000L;
    System.out.println(size + " -> " + ms + " ms");
}
```

`System.nanoTime` برای فاصلهٔ نسبی خوب است؛ برای بنچمارک جدی از JMH استفاده کنید و Warmup جدا بگیرید.

---

## ۲۲.۶ جدول تصمیم: Stream در برابر NIO در برابر mmap

| نیاز | انتخاب اول | چرا |
|------|------------|-----|
| خواندن/نوشتن متن ساده | `Files` + Reader/Writer با Charset | خوانا، کم‌خطا |
| کپی فایل | `Files.copy` یا `FileChannel.transferTo` | کوتاه، بهینهٔ کافی |
| پروتکل باینری موقعیتی | `FileChannel` + `ByteBuffer` یا `DataInput` | کنترل Offset |
| فایل عظیم با دسترسی تصادفی زیاد | `MappedByteBuffer` (mmap) | اگر اندازه و Lifetime مناسب است |
| هزاران Socket | Selector / Framework | نه یک Thread per connection |
| عملیات فایل ناهم‌زمان زیاد | AIO File Channel | فصل ۱۹ |
| پیام خیلی کوچک گاه‌به‌گاه | Stream Blocking ساده | پیچیدگی NIO نمی‌ارزد |

mmap دام‌ها: محدودیت اندازهٔ نگاشت، رفتار `MappedByteBuffer` و آزادسازی، و پیچیدگی روی فایل در حال رشد — در فصل ۱۷ جزئی‌تر است.

---

## ۲۲.۷ لایه‌های هزینه (مدل ذهنی)

از گران به سمت قابل‌حذف‌بودن نسبی در مسیر داغ:

1. دیسک فیزیکی / شبکهٔ واقعی
2. syscall و عبور هسته
3. کپی حافظه (Heap ↔ Native ↔ Kernel)
4. تخصیص شیء و GC
5. منطق اپلیکیشن روی بایت‌ها

بهینه‌سازی را از لایهٔ ۱–۳ شروع کنید (الگوریتم کمتر بخواند، Cache، zero-copy). میکرو‌بهینهٔ ۴ قبل از اندازه‌گیری اغلب اتلاف وقت است.

---

## ۲۲.۸ دام‌های Performance

- بنچمارک فقط روی فایل Cached بدون اعلام Cold/Warm.
- ساخت Direct در هر Request بدون Pool.
- `available()` را به‌عنوان اندازهٔ کل فایل فرض کردن.
- Buffer خیلی بزرگ روی Heap → فشار GC.
- همگام‌سازی افراطی دور یک Channel از چند Thread بدون نیاز.
- فراموش کردن که لاگ همزمان روی همان دیسک، بنچمارک را خراب می‌کند.

---

## ۲۲.۹ چک‌لیست انتخاب سریع

1. آیا متن است؟ Charset صریح.
2. آیا یک‌بار کپی است؟ `Files.copy` / `transferTo`.
3. آیا دسترسی تصادفی روی فایل بزرگ است؟ mmap یا FileChannel موقعیتی.
4. آیا هزاران اتصال است؟ Selector/Framework.
5. آیا Buffer در مسیر Native داغ است؟ Direct + Pool.
6. آیا اندازه گرفتم؟ اگر نه، حدس را باور مطلق نکنید.

---

**قبلی:** [۲۱. امنیت Path و ضد leak](21-security-temp-files-and-leak-prevention.md)  
**بعدی:** [۲۳. آزمایشگاه عملی و پروژه‌های Expert](23-hands-on-labs-and-expert-projects.md)
