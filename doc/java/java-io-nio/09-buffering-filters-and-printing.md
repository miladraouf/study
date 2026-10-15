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

# ۹. Buffering، Filter Stream و چاپ متنی

**هدف یادگیری:** بفهمید چرا Buffering مهم است، الگوی Decorator (تزیین‌گر) در Filter Streamها چگونه کار می‌کند، و تفاوت `PrintStream` با `PrintWriter` را در عمل بدانید.

**پیش‌نیاز:** [فصل ۸ — File کلاسیک](08-classic-file-api-and-limits.md)؛ سلسله‌مراتب Stream و Reader از فصل‌های ۶ و ۷.

**خروجی پایان فصل:** روی Streamهای فایل Buffer می‌گذارید، یک Pushback ساده می‌نویسید، و برای خروجی متنی بین `PrintStream` و `PrintWriter` آگاهانه انتخاب می‌کنید (از جمله wrapping روی `System.out`).

---

## ۹.۱ چرا Buffering مهم است؟

هر `read()`/`write()` کوچک روی `FileInputStream` خام می‌تواند به Syscall (فراخوانی هسته) و جابه‌جایی با Page Cache منجر شود. هزینهٔ ثابت هر فراخوانی بالاست؛ خواندن ۸۱۹۲ بایت یک‌جا معمولاً خیلی ارزان‌تر از ۸۱۹۲ بار خواندن یک‌بایتی است.

```java
// کند روی فایل بزرگ
try (InputStream in = new FileInputStream("big.bin")) {
    int b;
    while ((b = in.read()) != -1) { /* ... */ }
}

// بهتر
try (InputStream in = new BufferedInputStream(new FileInputStream("big.bin"))) {
    int b;
    while ((b = in.read()) != -1) { /* هنوز منطقاً بایت‌به‌بایت، ولی از بافر حافظه */ }
}
```

حتی وقتی API شما بایت‌به‌بایت است، لایهٔ Buffer تعداد I/O واقعی را کم می‌کند.

## ۹.۲ BufferedInputStream و BufferedOutputStream

اندازهٔ پیش‌فرض معمولاً ۸۱۹۲ بایت است؛ می‌توانید عوض کنید:

```java
int bufSize = 64 * 1024; // 64 KiB — برای فایل ترتیبی بزرگ گاهی بهتر
try (InputStream in = new BufferedInputStream(
        new FileInputStream("video.bin"), bufSize);
     OutputStream out = new BufferedOutputStream(
             new FileOutputStream("copy.bin"), bufSize)) {
    in.transferTo(out); // جاوا ۹+
}
```

نکته‌ها:

- Buffer خیلی بزرگ = حافظه بیشتر؛ سود بعد از حدی کم می‌شود.
- قبل از اینکه طرف دیگر داده را ببیند (مثلاً Socket)، `flush()` روی `BufferedOutputStream` لازم است.
- روی NIO.2، `Files.newInputStream` را هم معمولاً با Buffer بپیچید مگر خود API بافر داشته باشد.

## ۹.۳ Filter Stream و الگوی Decorator

`FilterInputStream` / `FilterOutputStream` پایهٔ Streamهایی هستند که یک Stream دیگر را **می‌پوشانند** و رفتار اضافه می‌کنند: Buffer، Count، Pushback، Digest، …

```text
FileInputStream
    └─ BufferedInputStream
         └─ DataInputStream
```

```java
try (DataInputStream in = new DataInputStream(
        new BufferedInputStream(
                new FileInputStream("payload.bin")))) {
    int magic = in.readInt();
}
```

ترتیب مهم است: معمولاً **Buffer نزدیک منبع**، بعد لایه‌های معنایی (`Data*`، Cipher، …). برعکس کردن می‌تواند Buffer را بی‌اثر یا غلط کند.

این همان Decorator است: رابط `InputStream` حفظ می‌شود؛ مسئولیت‌ها روی هم سوار می‌شوند بدون ارث‌بری انفجاری.

## ۹.۴ PushbackInputStream

گاهی Parser یک بایت را می‌خواند و می‌فهمد «مال من نبود» — باید برگرداند. `unread` دقیقاً همین کار را می‌کند:

```java
try (PushbackInputStream in = new PushbackInputStream(
        new BufferedInputStream(new FileInputStream("tokens.txt")), 8)) {
    int b = in.read();
    if (b == '#') {
        // شروع توضیح؛ یا unread و مسیر دیگر
        in.unread(b);
        // ...
    }
}
```

اندازهٔ Pushback Buffer را در سازنده بدهید؛ بیش از ظرفیت `unread` → Exception.

## ۹.۵ CheckedInputStream (اشاره)

`java.util.zip.CheckedInputStream` همراه با `Checksum` (مثل `CRC32`) موقع خواندن Checksum را به‌روز می‌کند — مفید برای صحت فایل یا آرشیو:

```java
Checksum crc = new CRC32();
try (CheckedInputStream in = new CheckedInputStream(
        new BufferedInputStream(new FileInputStream("a.bin")), crc)) {
    in.transferTo(OutputStream.nullOutputStream());
}
long value = crc.getValue();
```

جزئیات ZIP خارج از این فصل است؛ ایده: Filter می‌تواند «اثر جانبی» روی خواندن داشته باشد.

## ۹.۶ PrintStream در برابر PrintWriter

| | `PrintStream` | `PrintWriter` |
|--|---------------|---------------|
| واحد | بایت (+ Charset در سازنده‌های جدید) | کاراکتر |
| پایه | `FilterOutputStream` | `Writer` |
| خطا | معمولاً قورت داده؛ `checkError()` | مشابه |
| کاربرد کلاسیک | `System.out` / `System.err` | فایل متنی، گزارش |

```java
try (PrintStream ps = new PrintStream(
        new BufferedOutputStream(new FileOutputStream("out.bin")),
        false,
        StandardCharsets.UTF_8)) {
    ps.println("hello");
}

try (PrintWriter pw = new PrintWriter(
        new BufferedWriter(
                new OutputStreamWriter(
                        new FileOutputStream("out.txt"),
                        StandardCharsets.UTF_8)),
        true)) { // autoFlush
    pw.println("سلام");
}
```

برای متن خالص و Charset صریح، `PrintWriter` روی Writer معمولاً شفاف‌تر است. `PrintStream` وقتی لازم است با API بایتی یا `System.out` هم‌تراز بمانید.

## ۹.۷ autoFlush و System.out

`autoFlush=true` در `PrintStream`/`PrintWriter` یعنی بعد از `println`، `printf` با `\n`، یا نوشتن `byte[]` (در PrintStream) ممکن است `flush` شود — نه لزوماً بعد از هر `print`.

```java
PrintWriter out = new PrintWriter(
        new OutputStreamWriter(System.out, StandardCharsets.UTF_8), true);
out.println("visible soon");
```

Wrapping روی `System.out`:

```java
PrintStream old = System.out;
try {
    System.setOut(new PrintStream(
            new BufferedOutputStream(new FileOutputStream("console.log")),
            true,
            StandardCharsets.UTF_8));
    System.out.println("redirected");
} finally {
    System.setOut(old);
}
```

هشدار: Buffer روی stdout در سناریوی Interactive ممکن است خروجی را دیر نشان دهد؛ برای CLI تعاملی گاهی Buffer کمتر یا Flush صریح بهتر است.

## ۹.۸ دام‌های رایج

- دو لایه Buffer تو در تو بدون دلیل — معمولاً یکی کافی است.
- فراموش کردن `flush` قبل از خواندن پاسخ در پروتکل Request/Response روی Socket.
- اعتماد کامل به اینکه `Print*` خطا را نشان می‌دهد — برای دادهٔ حیاتی `checkError` یا Writer معمولی + Exception.
- تغییر `System.out` در Library بدون Restore → رفتار غافلگیرکننده در بقیهٔ برنامه.
- اندازهٔ Buffer صفر یا خیلی کوچک روی شبکهٔ با Latency بالا.

---

**قبلی:** [۸. API کلاسیک File و محدودیت‌هایش](08-classic-file-api-and-limits.md)  
**بعدی:** [۱۰. NIO.2 روزمره: Path و Files](10-nio2-path-and-files-everyday.md)
