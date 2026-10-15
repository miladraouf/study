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

# ۲. نقشهٔ پکیج‌ها: `java.io` در برابر `java.nio` و زیرپکیج‌ها

**هدف یادگیری:** نقشهٔ ذهنی پکیج‌های IO جاوا را بسازید تا قبل از باز کردن Javadoc بدانید کدام API برای کدام کار است و تاریخچهٔ NIO / NIO.2 چه معنایی دارد.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-files-fd-and-bytes.md) — مدل فایل، FD و بایت از دید OS.

**خروجی پایان فصل:** بتوانید برای یک سناریو بگویید سراغ `java.io` بروید، `java.nio.file`، `Buffer`/`Channel`، یا `Charset`؛ و مرز «چه چیزی داخل این پکیج‌ها نیست» را روشن کنید.

---

## ۲.۱ تصویر کلی — چند پکیج، یک هدف

همهٔ این پکیج‌ها حول **ورود/خروج داده** می‌چرخند، اما لایه‌ها فرق دارند:

| پکیج | نقش اصلی |
|------|----------|
| `java.io` | Stream کلاسیک بایت/کاراکتر، `File` قدیمی، Serialization پایه |
| `java.nio` | Bufferها (`ByteBuffer` و خانواده‌اش) |
| `java.nio.channels` | Channel، Selector، Pipe، انتقال فایل/شبکه |
| `java.nio.charset` | Charset، Encoder، Decoder |
| `java.nio.file` | NIO.2: `Path`، `Files`، Attribute، `WatchService` |

قانون سرانگشتی:

- کار روزمره با **مسیر و فایل** → ترجیحاً `java.nio.file`.
- جریان سادهٔ بایت با ترکیب Decoratorها → `java.io` هنوز زنده و مفید است.
- کنترل دقیق حافظه و Non-blocking → `channels` + `nio` Buffer.
- متن و Encoding → همیشه `charset` را صریح در نظر بگیرید.

## ۲.۲ خط زمانی تاریخی

```
JDK 1.0 (1996)   java.io — InputStream/OutputStream، Reader/Writer، File
JDK 1.1          بهبود Reader/Writer و پل‌های Character Stream
JDK 1.4 (2002)   NIO: java.nio، channels، charset — Buffer، Channel، Selector
JDK 1.7 (2011)   NIO.2: java.nio.file — Path، Files، WatchService، Attribute
JDK 11+          بهبودهای جزئی Files، HttpClient جدا، الگوی مدرن‌تر try-with-resources
```

نکات مهم:

- **NIO** مخفف New I/O بود؛ امروز معمولاً به مدل Buffer/Channel/Selector گفته می‌شود.
- **NIO.2** بیشتر API فایل‌سیستم مدرن است؛ جایگزین کامل `java.io` برای Stream نیست.
- هیچ‌کدام دیگری را «حذف» نکرده‌اند؛ کد قدیمی با `FileInputStream` هنوز معتبر است، ولی برای مسیر و Directory معمولاً `Path`/`Files` بهتر است.

## ۲.۳ `java.io` — چه وقت؟

مناسب وقتی:

- باید با API یا Libraryای کار کنید که `InputStream`/`OutputStream` می‌گیرد (بسیار رایج).
- Decoratorهایی مثل `BufferedInputStream`، `DataInputStream`، `ObjectInputStream` لازم دارید.
- مدل ذهنی «لولهٔ یک‌طرفهٔ متوالی» کافی است.

نمونهٔ ترکیب کلاسیک:

```java
try (InputStream raw = new FileInputStream("data.bin");
     BufferedInputStream in = new BufferedInputStream(raw)) {
    byte[] buf = new byte[8192];
    int n;
    while ((n = in.read(buf)) != -1) {
        // پردازش n بایت
    }
}
```

کلاس `java.io.File` هنوز وجود دارد؛ محدودیت‌ها و مهاجرت به `Path` در فصل ۸ می‌آید.

## ۲.۴ `java.nio` — پکیج Buffer

این پکیج عمدتاً **Buffer** است: پنجرهٔ حافظه با `position`، `limit`، `capacity`.

```java
ByteBuffer buf = ByteBuffer.allocate(1024);
buf.putInt(42);
buf.flip();
int v = buf.getInt();
```

بدون Channel هم Buffer مفید است (مثلاً پروتکل باینری در حافظه)، اما قدرت واقعی‌اش با `ReadableByteChannel` / `WritableByteChannel` دیده می‌شود. عمق Buffer در فصل ۱۴ است؛ اینجا فقط جای آن را روی نقشه بدانید.

## ۲.۵ `java.nio.file` — NIO.2 روزمره

برای تقریباً هر کار جدید با فایل و Directory:

```java
Path p = Path.of("logs", "app.log");
List<String> lines = Files.readAllLines(p, StandardCharsets.UTF_8);
Files.createDirectories(p.getParent());
```

اینجا پیدا می‌کنید: کپی/جابه‌جایی، خواندن Attribute، Symlink، `FileVisitor`، `WatchService`، و عملیات اتمیک‌تر. فصل ۱۰ نقطهٔ شروع Daily Use است.

## ۲.۶ `java.nio.channels` — Endpoint دوسویه و پیشرفته

**Channel (کانال)** اتصال به موجودیت IO است که اغلب می‌تواند بخواند و بنویسد، و گاهی Non-blocking یا Memory-Mapped شود:

- `FileChannel`
- `SocketChannel` / `ServerSocketChannel`
- `DatagramChannel`
- `Pipe`
- `AsynchronousFileChannel` / `AsynchronousSocketChannel`
- `Selector` برای Multiplexing

```java
try (FileChannel ch = FileChannel.open(Path.of("a.bin"),
        StandardOpenOption.READ)) {
    ByteBuffer buf = ByteBuffer.allocate(4096);
    while (ch.read(buf) > 0) {
        buf.flip();
        // مصرف بایت‌ها
        buf.clear();
    }
}
```

اگر فقط «محتوای یک فایل متنی را بخوان» دارید، معمولاً `Files` ساده‌تر از Channel دستی است. Channel وقتی می‌درخشد که کنترل موقعیت، `transferTo`، Mapping، یا شبکهٔ مقیاس‌پذیر لازم باشد.

## ۲.۷ `java.nio.charset` — پل بایت ↔ کاراکتر

```java
Charset utf8 = StandardCharsets.UTF_8;
byte[] bytes = "سلام".getBytes(utf8);
String s = new String(bytes, utf8);
```

`Charset.forName("UTF-8")` و `StandardCharsets` اینجا ریشه دارند. Encoder/Decoder برای جریان‌های پیشرفته در فصل ۱۶ می‌آید؛ فصل ۳ مبانی byte/char را می‌سازد.

## ۲.۸ جدول تصمیم سریع

| سناریو | انتخاب اولیه |
|--------|----------------|
| خواندن کل فایل متنی کوچک | `Files.readString` / `readAllLines` + Charset صریح |
| کپی باینری ساده | `Files.copy` یا Stream با Buffer |
| Library فقط `InputStream` می‌خواهد | `java.io` یا `Files.newInputStream` |
| پروتکل باینری با Fieldهای typed | `ByteBuffer` یا `DataInputStream` |
| سرور با اتصال زیاد | Channel + Selector یا Framework بالاتر |
| نظارت روی تغییر Directory | `WatchService` (`java.nio.file`) |
| Encoding نامشخص از کاربر | Charset صریح؛ هرگز فقط Default |

## ۲.۹ چه چیزی داخل این پکیج‌ها نیست؟

عمداً جای دیگر:

- **HTTP Client کامل مدرن** → `java.net.http` (از ۱۱)، نه داخل `java.io`.
- **SQL / JDBC Stream** → `java.sql`؛ فقط گاهی `InputStream` برای BLOB.
- **Compression gzip به‌عنوان پکیج nio** → `java.util.zip` روی Stream سوار می‌شود.
- **JSON/XML parsers** → پکیج‌های جدا یا Library ثالث.
- **Netty / gRPC** → خارج از JDK؛ روی همان مفاهیم Channel/Buffer بنا شده‌اند.

دانستن مرز جلوی «در `java.nio` دنبال HTTP بگردم» را می‌گیرد.

## ۲.۱۰ دام‌های رایج

- فکر کردن که «NIO همیشه سریع‌تر از IO است» — برای فایل کوچک اغلب فرق محسوس نیست یا حتی Stream ساده‌تر برنده است.
- قاطی کردن **NIO** (Buffer/Channel) با **NIO.2** (`Path`/`Files`).
- استفاده از `File` در API جدید بدون دلیل، در حالی که `Path` غنی‌تر است.
- فراموش کردن Charset چون «در پکیج channels نیست» — Encoding همیشه مسئلهٔ جداست.
- باز کردن Channel و مدیریت Buffer بدون فهم `flip`/`clear` (فصل ۱۴).

## ۲.۱۱ چک‌لیست

- [ ] پنج پکیج اصلی و نقش هر کدام را بلدم.
- [ ] خط زمانی ۱.۰ → ۱.۴ → ۱.۷ را می‌دانم.
- [ ] برای فایل روزمره اول `java.nio.file` را در نظر می‌گیرم.
- [ ] می‌دانم `java.io` برای Stream و سازگاری هنوز حیاتی است.
- [ ] مرز HTTP/ZIP/JSON را با IO قاطی نمی‌کنم.

---

**قبلی:** [۱. پیش‌نیازها: فایل، File Descriptor و مدل بایت](01-prerequisites-files-fd-and-bytes.md)  
**بعدی:** [۳. بایت در برابر کاراکتر و نقش Charset](03-bytes-vs-characters-and-charset.md)
