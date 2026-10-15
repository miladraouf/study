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

# ۶. سلسله‌مراتب `InputStream` و `OutputStream`

**هدف یادگیری:** درخت کلاس‌های بایت‌محور `java.io` را بشناسید، الگوی Filter/Decorator را ببینید، و کپی فایل و دام‌های `available` / `mark` را درست به کار ببرید.

**پیش‌نیاز:** [فصل ۵](05-exceptions-try-with-resources-and-closing.md)؛ آشنایی با بایت از [فصل ۳](03-bytes-vs-characters-and-charset.md).

**خروجی پایان فصل:** بتوانید برای خواندن/نوشتن باینری کلاس درست را انتخاب کنید، فایل را با Buffer کپی کنید، و بگویید `available()` اندازهٔ فایل نیست.

---

## ۶.۱ ریشهٔ انتزاعی

```java
public abstract class InputStream implements Closeable {
    public abstract int read() throws IOException; // 0..255 یا -1
    public int read(byte[] b, int off, int len) throws IOException { ... }
    public long transferTo(OutputStream out) throws IOException { ... } // ۹+
    public void close() throws IOException { }
    // mark/reset، skip، available — اختیاری/پیش‌فرض محدود
}

public abstract class OutputStream implements Closeable, Flushable {
    public abstract void write(int b) throws IOException;
    public void write(byte[] b, int off, int len) throws IOException { ... }
    public void flush() throws IOException { }
    public void close() throws IOException { }
}
```

قرارداد طلایی `read()`: مقدار برگشتی `-1` یعنی EOF؛ در غیر این صورت بایت به‌صورت `int` بدون علامت ۰–۲۵۵. هرگز نتیجه را بدون بررسی EOF مستقیم به `byte` نریزید اگر منطق‌تان به `-1` حساس است.

## ۶.۲ نقشهٔ کلاس‌های پرکاربرد

| کلاس | نقش |
|------|-----|
| `FileInputStream` / `FileOutputStream` | فایل از مسیر/`File`؛ کلاسیک |
| `ByteArrayInputStream` / `ByteArrayOutputStream` | بایت در حافظه؛ عالی برای تست |
| `BufferedInputStream` / `BufferedOutputStream` | کاهش Syscall با بافر |
| `DataInputStream` / `DataOutputStream` | primitiveهای باینری (`readInt` و …) |
| `ObjectInputStream` / `ObjectOutputStream` | Serialization اشیاء |
| `PipedInputStream` / `PipedOutputStream` | لوله بین Threadها |
| `SequenceInputStream` | چند InputStream پشت‌سرهم مثل یکی |
| `FilterInputStream` / `FilterOutputStream` | پایهٔ Decorator |

از جاوا ۷+ اغلب به‌جای `new FileInputStream(path)` از `Files.newInputStream(Path)` استفاده می‌شود؛ همان مدل Stream را می‌دهد با Path مدرن.

## ۶.۳ الگوی FilterInputStream (Decorator)

بسیاری از قابلیت‌ها «دور» یک Stream دیگر پیچیده می‌شوند:

```
FileInputStream
    └─ BufferedInputStream
         └─ DataInputStream
```

```java
try (InputStream file = Files.newInputStream(Path.of("data.bin"));
     InputStream buffered = new BufferedInputStream(file);
     DataInputStream data = new DataInputStream(buffered)) {
    int version = data.readInt();
    String label = data.readUTF();
}
```

`FilterInputStream` فیلد `protected InputStream in` دارد و متدها را به آن تفویض می‌کند؛ زیرکلاس‌ها رفتار اضافه می‌کنند (بافر، شمارش، Pushback، …).

## ۶.۴ کپی فایل — چند شکل درست

### الف) ساده با `transferTo` (جاوا ۹+)

```java
Path src = Path.of("in.bin");
Path dst = Path.of("out.bin");
try (InputStream in = Files.newInputStream(src);
     OutputStream out = Files.newOutputStream(dst)) {
    in.transferTo(out);
}
```

### ب) حلقهٔ کلاسیک با بافر

```java
try (InputStream in = new BufferedInputStream(Files.newInputStream(src));
     OutputStream out = new BufferedOutputStream(Files.newOutputStream(dst))) {
    byte[] buf = new byte[8192];
    int n;
    while ((n = in.read(buf)) != -1) {
        out.write(buf, 0, n);
    }
}
```

### ج) یک‌خطی NIO.2

```java
Files.copy(src, dst, StandardCopyOption.REPLACE_EXISTING);
```

برای کپی روزمره، `Files.copy` معمولاً بهترین انتخاب است؛ حلقه وقتی لازم است که میانهٔ راه پردازش/رمزنگاری/آمارگیری کنید.

## ۶.۵ ByteArray* — حافظه به‌جای دیسک

```java
ByteArrayOutputStream baos = new ByteArrayOutputStream();
baos.write("hi".getBytes(StandardCharsets.UTF_8));
byte[] bytes = baos.toByteArray();

try (InputStream in = new ByteArrayInputStream(bytes)) {
    // تست بدون فایل واقعی
}
```

مراقب رشد بی‌کران `ByteArrayOutputStream` روی دادهٔ بزرگ کاربر باشید — همه چیز روی Heap است.

## ۶.۶ Data* و Object* — فقط اشارهٔ نقشه

- `DataOutputStream.writeInt` / `readInt`: ترتیب بایت بزرگ‌اندیان (Big-endian)، مناسب پروتکل ساده.
- `ObjectOutputStream`: گراف اشیاء `Serializable`؛ قدرت و خطر امنیتی بالا (فصل ۱۲).

```java
try (DataOutputStream out = new DataOutputStream(
        new BufferedOutputStream(Files.newOutputStream(Path.of("p.bin"))))) {
    out.writeInt(1);
    out.writeDouble(3.14);
}
```

## ۶.۷ Piped* و SequenceInputStream

**Piped:** خروجی یک Thread به ورودی Thread دیگر؛ هر دو سر را در یک Thread با Buffer کوچک می‌توانید Deadlock کنید.

```java
PipedOutputStream pos = new PipedOutputStream();
PipedInputStream pis = new PipedInputStream(pos);
// یکی را در Thread جدا بنویسید/بخوانید
```

**SequenceInputStream:** چند منبع را پشت‌سرهم بچسبانید:

```java
InputStream seq = new SequenceInputStream(
        Files.newInputStream(Path.of("part1.bin")),
        Files.newInputStream(Path.of("part2.bin")));
try (seq) {
    seq.transferTo(Files.newOutputStream(Path.of("all.bin")));
}
```

## ۶.۸ `mark` / `reset`

بعضی Streamها (`BufferedInputStream`، `ByteArrayInputStream`) از علامت‌گذاری پشتیبانی می‌کنند:

```java
try (BufferedInputStream in = new BufferedInputStream(Files.newInputStream(path))) {
    if (in.markSupported()) {
        in.mark(64);          // تا ۶۴ بایت می‌توان عقب آمد
        int b1 = in.read();
        in.reset();           // برگشت به mark
        int b2 = in.read(); // همان بایت اول
    }
}
```

اگر `markSupported()` برابر `false` باشد، `reset` پرتاب می‌کند. برای Peek کردن Magic Number فایل، Buffer دار کردن اغلب پیش‌نیاز است.

## ۶.۹ افسانه‌های `available()`

```java
int n = in.available();
```

این متد می‌گوید **الان بدون Blocking تقریباً چند بایت آماده است** — نه اندازهٔ کل فایل، نه تضمین خواندن کامل.

- روی فایل محلی گاهی تقریبی از باقی‌مانده می‌دهد؛ قرارداد عمومی نیست.
- روی شبکه اغلب `0` حتی وقتی بعداً داده می‌آید.
- حلقهٔ `while (available() > 0)` برای خواندن کل منبع **غلط** است.

اندازهٔ فایل را از `Files.size` / Attribute بگیرید؛ پایان خواندن را با `-1` تشخیص دهید.

## ۶.۱۰ `skip`، `readNBytes`، `readAllBytes`

```java
in.skip(16);                          // ممکن است کمتر از ۱۶ رد شود
byte[] exact = in.readNBytes(16);     // جاوا ۹+؛ تلاش برای دقیقاً ۱۶ یا کمتر تا EOF
byte[] all = in.readAllBytes();       // کل باقی‌مانده در حافظه — برای فایل بزرگ خطرناک
```

همیشه قرارداد نسخهٔ JDK را در نظر بگیرید؛ برای فایل عظیم به‌جای `readAllBytes` حلقه یا Channel/Map.

## ۶.۱۱ دام‌های رایج

- کپی با `write(buf)` به‌جای `write(buf, 0, n)` → زباله بعد از `n` هم نوشته می‌شود.
- فراموش کردن `Buffered*` روی فایل‌های زیادخوان → Syscall افراطی.
- اعتماد به `available()` برای EOF.
- `FileInputStream` روی Directory یا مسیر قفل‌شده بدون پیام واضح برای کاربر.
- مخلوط کردن متن UTF-8 با `DataOutputStream.writeUTF` بدون دانستن فرمت Modified UTF-8.
- رها کردن `ObjectInputStream` روی دادهٔ غیرقابل‌اعتماد (RCE تاریخی).

## ۶.۱۲ چک‌لیست

- [ ] قرارداد `read` و `-1` را بلدم.
- [ ] Decorator بافر/داده را درست زنجیره می‌کنم و با try-with-resources می‌بندم.
- [ ] کپی را با `Files.copy` یا `transferTo` یا حلقهٔ `n`-آگاه انجام می‌دهم.
- [ ] `available()` را اندازهٔ فایل فرض نمی‌کنم.
- [ ] جای `Data*` / `Object*` / `Piped*` / `Sequence*` را روی نقشه می‌دانم.

---

**قبلی:** [۵. Exception و try-with-resources](05-exceptions-try-with-resources-and-closing.md)  
**بعدی:** [۷. سلسله‌مراتب Reader و Writer](07-reader-writer-hierarchy.md)
