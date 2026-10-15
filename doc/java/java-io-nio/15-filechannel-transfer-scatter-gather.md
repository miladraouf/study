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

# ۱۵. FileChannel، انتقال صفرکپی و Scatter/Gather

`FileChannel` پل اصلی بین فایل و `ByteBuffer` است: خواندن/نوشتن موقعیتی، Truncate، Force به دیسک، انتقال کارآمد بین Channelها، و Scatter/Gather.

**هدف یادگیری:** باز کردن Channel از `Files` یا `RandomAccessFile`، کار با `read`/`write`/`position`/`truncate`/`force`، مفهوم Zero-Copy با `transferTo`/`transferFrom`، و Scatter/Gather را به‌کار ببرید؛ با `FileLock` در حد آگاهی.

**پیش‌نیاز:** [فصل ۱۴ — ByteBuffer](14-bytebuffer-and-typed-buffers.md).

**خروجی پایان فصل:** فایل را با Buffer می‌خوانید/می‌نویسید، یک کپی با `transferTo` می‌سازید، و Header+Body را با Gathering می‌نویسید.

---

## ۱۵.۱ باز کردن FileChannel

```java
Path path = Path.of("data.bin");

try (FileChannel ch = FileChannel.open(path,
        StandardOpenOption.CREATE, StandardOpenOption.READ, StandardOpenOption.WRITE)) {
    // ...
}

try (RandomAccessFile raf = new RandomAccessFile("data.bin", "rw");
     FileChannel ch = raf.getChannel()) {
    // همان فایل؛ Channel و RAF یک View مشترک از موقعیت دارند — با احتیاط
}
```

گزینه‌های رایج: `READ`، `WRITE`، `CREATE`، `TRUNCATE_EXISTING`، `APPEND`. برای فقط‌خواندنی، فقط `READ` بدهید.

## ۱۵.۲ read / write و position

```java
ByteBuffer buf = ByteBuffer.allocate(1024);
int n = ch.read(buf);          // از position فعلی Channel؛ ممکن است < capacity
buf.flip();
ch.write(buf);

long pos = ch.position();
ch.position(0L);               // پرش؛ شبیه seek
ch.read(buf, 64L);             // خواندن مطلق از offset ۶۴ بدون تغییر ماندگار position (overload موقعیتی)
```

مثل Stream، `read` ممکن است کمتر از حد انتظار برگرداند؛ برای پر کردن کامل، حلقه بزنید یا منطق پروتکل داشته باشید. `write` هم ممکن است همهٔ بایت‌های باقی‌مانده را یک‌جا ننویسد — تا `hasRemaining` حلقه کنید.

## ۱۵.۳ truncate و force

```java
ch.truncate(1024);             // اگر بزرگ‌تر بود کوتاه می‌شود
ch.force(true);                // true = محتوا + Metadata؛ false = بیشتر محتوا
```

`force` درخواست Flush به حافظهٔ پایدار است (تا حد پشتیبانی OS). برای تراکنش‌مانند بودن فایل حیاتی است؛ هزینهٔ دیسک دارد. Metadata شامل اندازه/زمان و موارد مشابه است.

## ۱۵.۴ transferTo / transferFrom و Zero-Copy

```java
try (FileChannel src = FileChannel.open(Path.of("big.bin"), StandardOpenOption.READ);
     FileChannel dst = FileChannel.open(Path.of("copy.bin"),
             StandardOpenOption.CREATE, StandardOpenOption.WRITE, StandardOpenOption.TRUNCATE_EXISTING)) {
    long size = src.size();
    long transferred = 0;
    while (transferred < size) {
        transferred += src.transferTo(transferred, size - transferred, dst);
    }
}
```

ایدهٔ **Zero-Copy (انتقال صفرکپی):** OS در صورت پشتیبانی، داده را بدون کپی کامل به فضای کاربر JVM از فایل مبدأ به مقصد (یا Socket) منتقل می‌کند. تضمین مطلق در همهٔ پلتفرم‌ها یکسان نیست؛ ولی API همین نیت را دارد و معمولاً برای فایل بزرگ یا ارسال فایل روی شبکه از حلقهٔ دستی Buffer سریع‌تر/سبک‌تر است.

`transferFrom` جهت معکوس دارد: از Channel مبدأ به این `FileChannel`.

## ۱۵.۵ Scatter / Gather

- **GatheringByteChannel:** یک `write(ByteBuffer[] srcs)` — چند بافر پشت‌سرهم نوشته می‌شوند (مثلاً Header جدا از Body).
- **ScatteringByteChannel:** یک `read(ByteBuffer[] dsts)` — بایت‌های ورودی به ترتیب بافرها پخش می‌شوند.

```java
ByteBuffer header = ByteBuffer.allocate(8);
ByteBuffer body = ByteBuffer.allocate(256);
header.putInt(0xCAFE);
header.putInt(42);
header.flip();
body.put("payload".getBytes(StandardCharsets.UTF_8)).flip();

ch.write(new ByteBuffer[]{ header, body }); // Gather
```

خواندن Scatter:

```java
ByteBuffer h = ByteBuffer.allocate(8);
ByteBuffer b = ByteBuffer.allocate(256);
ch.read(new ByteBuffer[]{ h, b });
h.flip();
b.flip();
```

`FileChannel` این اینترفیس‌ها را پیاده می‌کند؛ Socket Channelها هم برای فریم‌های شبکه‌ای همین الگو را دارند.

## ۱۵.۶ FileLock به‌صورت خلاصه

```java
try (FileLock lock = ch.lock(0L, Long.MAX_VALUE, false)) { // exclusive
    // بخش یا کل فایل قفل است (مشاوره‌ای یا اجباری بسته به OS)
}
// tryLock غیرمسدودکننده است و ممکن است null برگرداند
```

قفل فایل بین Processهاست نه جایگزین Synchronization داخل یک JVM. جزئیات اجباری/مشاوره‌ای و رفتار Windows/Linux متفاوت است؛ فقط وقتی چند Process روی یک فایل می‌نویسند سراغش بروید.

## ۱۵.۷ دام‌های رایج

1. **یک‌بار `write` بدون حلقه** و فرض تکمیل کامل.
2. **`force` بیش از حد** در هر بایت → دیسک می‌میرد.
3. **اشتراک بی‌نظم RAF و Channel** روی یک فایل بدون هماهنگی position.
4. **انتظار Zero-Copy جادویی** روی همهٔ OSها و برای همهٔ مقصدها.
5. **فراموش کردن بستن Channel** (try-with-resources).

## ۱۵.۸ تمرین کوتاه

فایلی با Gathering بنویسید (۸ بایت Header + متن)؛ با Scatter بخوانید؛ سپس همان فایل را با `transferTo` به مسیر دوم کپی کنید و اندازه‌ها را مقایسه کنید.

---

**قبلی:** [۱۴. ByteBuffer و Bufferهای typed](14-bytebuffer-and-typed-buffers.md)  
**بعدی:** [۱۶. Charset Encoder/Decoder و CharBuffer](16-charset-encoder-decoder-charbuffer.md)
