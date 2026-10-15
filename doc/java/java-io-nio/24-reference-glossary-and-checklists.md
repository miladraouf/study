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

# ۲۴. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** یک صفحهٔ مرور سریع برای تصمیم روزانه، واژه‌های کلیدی دوره، و جدول‌های Cheat Sheet — نه جایگزین فصل‌های عمیق.

**پیش‌نیاز:** برای «نگاه کردن» هیچ؛ برای «فهمیدن هر سطر» کل مجموعه، به‌ویژه [۰۰-README](00-README.md) و فصل‌های مرتبط.

**خروجی پایان فصل:** کنار دست داشتن واژه‌نامه، چک‌لیست انتخاب API، و لیست اشتباهات رایج هنگام کدنویسی IO.

**قبلی:** [فصل ۲۳](23-hands-on-labs-and-expert-projects.md) | **بعدی:** [بازگشت به فهرست مجموعه](00-README.md)

---

## ۲۴.۱ واژه‌نامهٔ فشرده

| اصطلاح | معنی کوتاه در این دوره |
|---------|-------------------------|
| Stream | جریان بایت/کاراکتر ترتیبی (`InputStream` / `Reader` و زوج نوشتن) |
| Channel | مجرای NIO برای IO با Buffer؛ اغلب قابل‌پیکربندی Blocking/Non-blocking |
| Buffer | ظرف داده با `capacity` / `position` / `limit` (`ByteBuffer` و viewها) |
| Flip / Clear / Compact | عملیات وضعیت Buffer قبل از خواندن/نوشتن دوباره |
| Charset | نگاشت کاراکتر ↔ بایت (مثل UTF-8) |
| Encoder / Decoder | موتور تبدیل Charset روی Bufferها |
| FD / File Descriptor | توصیف‌گر منبع در OS؛ Handle باز |
| Path / Files | API مدرن NIO.2 برای مسیر و عملیات فایل |
| File vs Path | `java.io.File` کلاسیک در برابر مدل NIO.2 |
| RandomAccessFile | دسترسی خواندن/نوشتن با Seek موقعیتی (مدل قدیمی‌تر/مکمل) |
| DataInput / DataOutput | خواندن/نوشتن انواع بدوی و UTF اصلاح‌شده به‌صورت باینری |
| Serialization | تبدیل گراف شیء به بایت با Object Stream (دام نسخه و امنیت) |
| Scatter / Gather | خواندن/نوشتن چند Buffer در یک عملیات Channel |
| transferTo / transferFrom | انتقال بین Channelها؛ مسیر بهینه‌سازی‌شدهٔ OS در صورت پشتیبانی |
| mmap / MappedByteBuffer | نگاشت فایل روی حافظهٔ مجازی فرایند |
| Selector | مالتی‌پلکس رویداد Ready بودن چند SelectableChannel |
| SelectionKey | ثبت علاقه به OP_ACCEPT/READ/WRITE/CONNECT |
| Non-blocking | عملیات فوراً برمی‌گردد؛ شاید صفر بایت |
| AIO / AsynchronousChannel | شروع عملیات و تکمیل با Future یا CompletionHandler |
| CompletionHandler | Callback تکمیل/شکست AIO |
| AsynchronousChannelGroup | گروه اجرایی Thread برای Channelهای Asynchronous |
| WatchService | اطلاع از تغییر Entryهای یک Directory |
| FileStore | نمای یک حجم/ذخیره‌گاه و فضای آزاد |
| BasicFileAttributes | اندازه، نوع، زمان‌های پایه |
| ATOMIC_MOVE | جابه‌جایی اتمیک در صورت پشتیبانی FileStore |
| CREATE_NEW | ایجاد فقط اگر نبود؛ جلوگیری ازOverwrite |
| DirectByteBuffer | Buffer خارج Heap برای مسیر Native/I/O |
| Page Cache | کش صفحات فایل در RAM سیستم‌عامل |
| try-with-resources | بستن خودکار `AutoCloseable` |
| Path Traversal | خروج از ریشه با `..` در Path کاربر |
| Mojibake | نمایش غلط متن به‌خاطر Charset اشتباه |
| TOCTOU | شکاف زمانی بین Check و Use |
| Zero-copy | کاهش کپی میانی بین فضای کاربر/هسته در مسیرهای خاص |
| Blocking | فراخوانی تا اتمام یا خطا منتظر می‌ماند |

---

## ۲۴.۲ چک‌لیست تصمیم: کدام API؟

1. **متن روزمره روی فایل؟** → `Files.newBufferedReader/Writer` یا `readString/writeString` با `StandardCharsets.UTF_8`.
2. **کپی فایل؟** → `Files.copy`؛ اگر نیاز خاص Throughput → `FileChannel.transferTo`.
3. **باینری ساخت‌یافته؟** → `DataOutputStream` / `DataInputStream` یا `ByteBuffer` با ترتیب بایت مشخص.
4. **دسترسی تصادفی؟** → `FileChannel` موقعیت‌دار یا در موارد خاص mmap / `RandomAccessFile`.
5. **فایل چند گیگابایتی با اسکن تصادفی زیاد؟** → ارزیابی mmap (فصل ۱۷) با محدودیت اندازه.
6. **هزاران اتصال شبکه؟** → Selector یا Framework؛ نه یک Thread بلاک‌شونده به‌ازای هر Socket بدون حد.
7. **عملیات فایل ناهم‌زمان زیاد؟** → `AsynchronousFileChannel` (فصل ۱۹).
8. **نظارت بر پوشه؟** → `WatchService` + آمادگی برای OVERFLOW و Debounce.
9. **جایگزینی امن Config؟** → نوشتن temp + `ATOMIC_MOVE` (با Fallback).
10. **Path از کاربر؟** → `normalize` + `startsWith(root)` قبل از هر باز کردن.

---

## ۲۴.۳ چک‌لیست اشتباهات رایج

- [ ] باز کردن Stream/Channel بدون try-with-resources
- [ ] فراموش کردن `flip` قبل از خواندن از Buffer پرشده
- [ ] تکیه بر Charset پیش‌فرض پلتفرم به‌جای UTF-8 صریح
- [ ] استفاده از `File` برای کد جدید وقتی `Path`/`Files` کافی است
- [ ] فرض اینکه `InputStream.available()` برابر اندازهٔ کل است
- [ ] Serialization بدون سخت‌سازی و نسخه‌بندی برای دادهٔ غیرقابل‌اعتماد
- [ ] یک `ByteBuffer` مشترک بین چند Thread/عملیات Asynchronous
- [ ] کار Blocking سنگین داخل `CompletionHandler`
- [ ] نادیده گرفتن `OVERFLOW` در WatchService
- [ ] `ATOMIC_MOVE` بین دو دیسک بدون Catch
- [ ] Path کاربر بدون محدودسازی Root
- [ ] `deleteOnExit` به‌جای حذف صریح در سرویس طولانی‌عمر
- [ ] بنچمارک بدون تفکیک Cold/Warm Page Cache
- [ ] نگه داشتن Direct Buffer در Cache تا OOM Native
- [ ] فرض تکمیل کامل `SocketChannel.write` در یک فراخوانی

---

## ۲۴.۴ Cheat Sheet: متدهای پرکاربرد InputStream

| متد | نقش |
|------|-----|
| `read()` | یک بایت (۰–۲۵۵) یا ۱- |
| `read(byte[])` | پر کردن آرایه؛ تعداد واقعی ممکن است کمتر باشد |
| `readNBytes(int)` | تلاش برای خواندن دقیقاً n (جاوا ۹+) |
| `transferTo(OutputStream)` | کپی به خروجی |
| `skip(long)` / `skipNBytes` | رد شدن از بایت‌ها |
| `available()` | تخمین بایت بدون بلاک — نه اندازهٔ فایل |
| `mark` / `reset` | فقط اگر `markSupported` |
| `close()` | آزادسازی؛ ترجیحاً با try-with-resources |

زوج متداول: `OutputStream.write`، `flush`، `close`. برای متن: `Reader`/`Writer` نه تبدیل دستی با Charset فراموش‌شده.

---

## ۲۴.۵ Cheat Sheet: متدهای پرکاربرد Files

| متد | نقش |
|------|-----|
| `Files.readString` / `writeString` | متن کامل با Charset |
| `Files.readAllBytes` / `write` | بایت کامل |
| `Files.newBufferedReader/Writer` | متن خط‌به‌خط با Buffer |
| `Files.newInputStream/OutputStream` | Stream روی Path |
| `Files.copy` / `move` / `delete` / `deleteIfExists` | عملیات فایل |
| `Files.createDirectories` | ساخت زنجیرهٔ پوشه |
| `Files.exists` / `isRegularFile` / `isDirectory` | پرس‌وجو (با آگاهی از TOCTOU) |
| `Files.size` / `getLastModifiedTime` | Metadata سریع |
| `Files.readAttributes` | Attribute ساختاریافته |
| `Files.walk` / `list` / `find` | پیمایش Directory |
| `Files.createTempFile` | فایل موقت امن‌تر |
| `Files.newByteChannel` | Channel گزینه‌ای روی Path |

Optionهای مهم: `StandardOpenOption` (`CREATE`, `CREATE_NEW`, `APPEND`, `TRUNCATE_EXISTING`, `DELETE_ON_CLOSE`, …) و `StandardCopyOption` (`REPLACE_EXISTING`, `ATOMIC_MOVE`, `COPY_ATTRIBUTES`).

---

## ۲۴.۶ Cheat Sheet: وضعیت ByteBuffer

| عملیات | اثر خلاصه |
|---------|------------|
| `allocate` / `allocateDirect` | ساخت؛ position=0، limit=capacity |
| `put` / `get` | نوشتن/خواندن نسبی؛ position جلو می‌رود |
| `flip` | limit=position؛ position=0 (آمادهٔ خواندن) |
| `clear` | position=0؛ limit=capacity (آمادهٔ نوشتن دوباره؛ داده پاک نمی‌شود) |
| `compact` | بایت‌های خوانده‌نشده را به ابتدای می‌آورد |
| `rewind` | position=0؛ limit ثابت |
| `remaining` | limit − position |

---

## ۲۴.۷ نقشهٔ برگشت به فصل‌ها

| موضوع | فصل |
|--------|------|
| FD و بایت | [۰۱](01-prerequisites-files-fd-and-bytes.md) |
| نقشهٔ پکیج | [۰۲](02-package-map-io-vs-nio.md) |
| Charset | [۰۳](03-bytes-vs-characters-and-charset.md) ، [۱۶](16-charset-encoder-decoder-charbuffer.md) |
| مدل Stream/Channel/Buffer | [۰۴](04-mental-model-stream-channel-buffer.md) |
| بستن منبع | [۰۵](05-exceptions-try-with-resources-and-closing.md) ، [۲۱](21-security-temp-files-and-leak-prevention.md) |
| Stream / Reader | [۰۶](06-inputstream-outputstream-hierarchy.md) ، [۰۷](07-reader-writer-hierarchy.md) |
| Path/Files | [۱۰](10-nio2-path-and-files-everyday.md) |
| باینری و Serialization | [۱۱](11-datainput-dataoutput-and-binary.md) ، [۱۲](12-object-serialization.md) |
| FileChannel و mmap | [۱۵](15-filechannel-transfer-scatter-gather.md) ، [۱۷](17-memory-mapped-files.md) |
| Selector / AIO | [۱۸](18-nonblocking-selector.md) ، [۱۹](19-asynchronous-channels.md) |
| Watch و Attribute | [۲۰](20-watchservice-attributes-atomic-ops.md) |
| Performance | [۲۲](22-internals-and-performance.md) |
| تمرین | [۲۳](23-hands-on-labs-and-expert-projects.md) |
| فهرست کامل | [۰۰-README](00-README.md) |

---

## ۲۴.۸ یک پاراگراف جمع‌بندی دوره

IO در جاوا لایهٔ نازکی روی منبع سیستم‌عامل است: بایت را از کاراکتر جدا کنید، منبع را ببندید، API را با الگوی بار انتخاب کنید (Stream برای سادگی، Files برای روزمره، Channel/Buffer برای کنترل، Selector/AIO برای مقیاس، mmap برای دسترسی تصادفی حساب‌شده)، و Path و Secret را جدی بگیرید. وقتی شک دارید، به [README](00-README.md) و چک‌لیست بخش ۲۴.۲ برگردید.

---

**قبلی:** [۲۳. آزمایشگاه و پروژه‌های Expert](23-hands-on-labs-and-expert-projects.md)  
**بعدی:** [فهرست مجموعه — 00-README.md](00-README.md)
