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

# ۱۷. Memory-Mapped File و MappedByteBuffer

Memory-Mapped File فایل را (یا بخشی از آن را) به فضای آدرس مجازی Process نگاشت می‌کند تا مثل آرایهٔ بزرگی از بایت در حافظه به آن دسترسی داشته باشید؛ OS صفحات را به‌تدریج Page-in می‌کند.

**هدف یادگیری:** `FileChannel.map` با حالت‌های `READ_ONLY` / `READ_WRITE` / `PRIVATE`، نقش `MappedByteBuffer.force`، محدودیت‌ها و Caveatهای عملی، و اینکه چه وقت از Stream/Channel معمولی سریع‌تر است را بفهمید.

**پیش‌نیاز:** [فصل ۱۶ — Charset Encoder/Decoder](16-charset-encoder-decoder-charbuffer.md) و کار با `FileChannel` در [فصل ۱۵](15-filechannel-transfer-scatter-gather.md).

**خروجی پایان فصل:** یک ناحیه را map می‌کنید، می‌خوانید/می‌نویسید، `force` می‌زنید، و محدودیت اندازه و مسائل قفل Windows را در سطح مفهومی توضیح می‌دهید.

---

## ۱۷.۱ مفهوم از دید OS

به‌جای `read` سیستمی به بافر کاربر، Kernel یک Mapping بین Virtual Memory و فایل می‌سازد. دسترسی به اندیس بافر ممکن است Page Fault بسازد و صفحه از دیسک بیاید؛ نوشتن بعداً توسط OS به فایل Write-back می‌شود (مگر `force`).

مزیت: برای دسترسی تصادفی پرتکرار یا اسکن بزرگ، Overhead کمتر از حلقهٔ `read` کاربر؛ یکپارچگی با Page Cache سیستم.

## ۱۷.۲ FileChannel.map

```java
try (FileChannel ch = FileChannel.open(path,
        StandardOpenOption.READ, StandardOpenOption.WRITE)) {
    MappedByteBuffer map = ch.map(FileChannel.MapMode.READ_WRITE, 0, ch.size());
    byte b = map.get(0);
    map.put(0, (byte) (b + 1));
    map.force(); // تلاش برای نوشتن تغییرات به فایل
}
```

| MapMode | معنی |
|---------|------|
| `READ_ONLY` | فقط خواندن؛ Channel باید خواندنی باشد |
| `READ_WRITE` | تغییر در بافر به فایل منعکس می‌شود (با تأخیر OS) |
| `PRIVATE` | Copy-on-Write؛ تغییر برای Process شماست و لزوماً به فایل نوشته نمی‌شود |

پارامترها: `position` شروع در فایل، `size` طول ناحیهٔ نگاشت‌شده (نه لزوماً کل فایل).

## ۱۷.۳ MappedByteBuffer

زیرکلاس `ByteBuffer` است: همان `get`/`put`، Order، Viewها. متد مهم اضافه:

- `force()` — درخواست همگام‌سازی محتوای نگاشت‌شده با فایل (مشابه ایدهٔ `FileChannel.force` برای آن ناحیه).

اندیس‌های Buffer از ۰ تا size نگاشت هستند؛ با `position` فایل اشتباه نگیرید.

```java
MappedByteBuffer map = ch.map(FileChannel.MapMode.READ_ONLY, 1024, 4096);
// map.get(0) = بایت offset ۱۰۲۴ فایل
IntBuffer ints = map.order(ByteOrder.LITTLE_ENDIAN).asIntBuffer();
```

## ۱۷.۴ چه وقت سریع‌تر از Stream است؟

مناسب وقتی:

- فایل بزرگ است و Access Pattern تصادفی یا چندباره دارید (Index، ساختار ثابت، جستجو)؛
- می‌خواهید الگوریتم «روی آرایه» بنویسید بدون مدیریت دستی بافر؛
- چند Thread فقط‌خواندنی روی یک Mapping (با هماهنگی) کار می‌کنند.

کمتر مناسب وقتی:

- یک‌بار Sequential خواندن ساده (`Files.readAllBytes` / Stream بافر‌شده کافی است)؛
- فایل مدام رشد می‌کند و باید دوباره map کنید؛
- اندازه از حد عملی آدرس‌دهی/حافظه مجازی خارج است.

## ۱۷.۵ محدودیت اندازه و Caveatها

- روی JVM ۳۲بیتی فضای آدرس تنگ است؛ نگاشت‌های بزرگ شکست می‌خورند.
- حتی ۶۴بیت: نگاشت چند‌ده‌گیگابایتی ممکن است از نظر Virtual Address یا منابع OS محدود شود؛ گاهی چند پنجرهٔ map پشت‌سرهم بهتر است.
- **Unmapping صریح در API عمومی نیست.** آزادسازی قطعی Mapping تا GC (و رفتار پیاده‌سازی) به تأخیر می‌افتد؛ نگه‌داشتن مرجعهای Mapped بزرگ = فشار منابع. این یکی از دام‌های کلاسیک NIO است.
- رشد فایل: `map` روی size قبلی؛ بعد از Append باید دوباره map کنید یا از اول با size بزرگ‌تر (و مدیریت هوشمند) کار کنید.
- معناشناسی همگام‌سازی بین Processها و لحظهٔ دیده شدن نوشته‌ها وابسته به OS است.

## ۱۷.۶ مسائل قفل فایل در Windows (سطح بالا)

روی Windows، فایلِ باز/نگاشت‌شده اغلب Delete یا Rename کامل را سخت یا غیرممکن می‌کند تا Handle/Mapping بسته شود. اگر Antivirus یا Process دیگر هم قفل داشته باشد، رفتار پیچیده‌تر می‌شود. در سرویس‌های طولانی‌عمر:

- Mapping را بیش از نیاز زنده نگه ندارید؛
- برای Rotate لاگ، الگوی «فایل جدید + بستن Handle» را طراحی کنید؛
- فرض نکنید `Files.delete` بلافاصله بعد از اتمام منطقی کار همیشه موفق است.

جزئیات دقیق Native از نسخه به نسخه فرق دارد؛ اصل این است که Lifetime نگاشت = Lifetime محدودیت روی فایل.

## ۱۷.۷ مثال کامل: Index ثابت روی فایل

فرض کنید فایل دیتای رکوردهای ۱۶ بایتی دارید و می‌خواهید بدون حلقهٔ `seek` مکرر، رکورد `n` را بخوانید:

```java
Path data = Path.of("records.bin");
int recordSize = 16;

try (FileChannel ch = FileChannel.open(data, StandardOpenOption.READ)) {
    long fileSize = ch.size();
    MappedByteBuffer map = ch.map(FileChannel.MapMode.READ_ONLY, 0, fileSize);
    map.order(ByteOrder.BIG_ENDIAN);

    int index = 3;
    int offset = index * recordSize;
    long id = map.getLong(offset);
    int score = map.getInt(offset + 8);
    int flags = map.getInt(offset + 12);
    System.out.println(id + " " + score + " " + flags);
}
```

برای فایل‌های خیلی بزرگ، به‌جای map کل فایل، پنجره‌ای مثلاً ۱ مگابایتی حول ناحیهٔ مورد نیاز باز کنید و هنگام جابه‌جایی پنجره را عوض کنید.

## ۱۷.۸ مقایسهٔ سریع با روش‌های دیگر

| روش | مناسب برای | نکته |
|-----|------------|------|
| Stream / `Files.readAllBytes` | فایل کوچک، یک‌بار خواندن | ساده؛ همه را به Heap می‌آورد |
| `FileChannel` + `ByteBuffer` | کنترل دقیق، کپی، شبکه | حلقه و flip دستی |
| `transferTo` | کپی فایل‌به‌فایل / به Socket | کمتر درگیر Buffer کاربر |
| `MappedByteBuffer` | دسترسی تصادفی پرتکرار، ساختار ثابت | Lifetime نگاشت و Unmap |

اگر فقط یک Sequential Pass دارید، mmap معمولاً برندهٔ واضحی نیست. اگر بارها به offsetهای پراکنده برمی‌گردید، mmap مدل ذهنی و عملکرد بهتری می‌دهد.

## ۱۷.۹ دام‌های رایج

1. **map کل فایل چند‌GB بدون نیاز** و اتمام Virtual Memory.
2. **فراموش کردن `force` وقتی دوام داده حیاتی است** (و بالعکس: force در هر بایت).
3. **انتظار Unmap فوری با `null` کردن مرجع** در حلقهٔ تنگ بدون در نظر گرفتن GC.
4. **نوشتن با `READ_ONLY` map.**
5. **فرض یکسان بودن رفتار Windows و Linux** دربارهٔ حذف فایل باز.
6. **اشتراک Mapping نوشتنی بین Threadها بدون همگام‌سازی** — مثل آرایهٔ مشترک است.

## ۱۷.۱۰ تمرین کوتاه

فایل چند مگابایتی بسازید؛ ناحیهٔ میانی را `READ_WRITE` map کنید؛ چند `int` بنویسید؛ `force` کنید؛ با Channel معمولی از همان offset بخوانید و مقادیر را تأیید کنید. سپس سعی کنید (روی Windows) فایل را در حالی که map زنده است حذف کنید و رفتار را مشاهده کنید.

---

**قبلی:** [۱۶. Charset Encoder/Decoder و CharBuffer](16-charset-encoder-decoder-charbuffer.md)  
**بعدی:** [۱۸. Non-blocking I/O، SelectableChannel و Selector](18-nonblocking-selector.md)
