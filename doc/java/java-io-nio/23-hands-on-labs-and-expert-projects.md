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

# ۲۳. آزمایشگاه عملی و پروژه‌های Expert

**هدف یادگیری:** مفاهیم فصل‌های ۱ تا ۲۲ را با آزمایش قابل‌اندازه‌گیری و اسکلت کد تثبیت کنید؛ هر Lab یک خروجی مشاهده‌پذیر دارد.

**پیش‌نیاز:** تا Lab ۳ فصل‌های ۶–۱۱ و ۱۴–۱۵؛ Lab ۴ به [فصل ۱۸](18-nonblocking-selector.md)؛ Lab ۵ به [فصل ۲۰](20-watchservice-attributes-atomic-ops.md). برای پروژه‌های Expert کل مسیر Advanced مفید است.

**خروجی پایان فصل:** پوشهٔ `io-lab` با نتایج زمان‌سنجی Lab1، فایل UTF-8 درست در Lab2، فرمت باینری Lab3، اسکلت echo Selector، و Watch روی یک پوشه؛ به‌علاوهٔ یک ایدهٔ Expert انتخاب‌شده با طراحی یک‌صفحه‌ای.

**قبلی:** [فصل ۲۲](22-internals-and-performance.md) | **بعدی:** [فصل ۲۴ — مرجع و واژه‌نامه](24-reference-glossary-and-checklists.md)

---

## ۲۳.۱ آماده‌سازی محیط

```text
io-lab/
  data/
  out/
  notes.md
```

- JDK 17 یا ۲۱؛ `java -version` را در `notes.md` بنویسید.
- آزمایش‌ها را روی دیسک محلی انجام دهید؛ مسیر شبکهٔ کند بنچمارک را خراب می‌کند.
- هر Lab: فرمان/کلاس، نتیجه، و یک جمله «چه یاد گرفتم».

---

## Lab 1 — کپی فایل: Stream در برابر Files.copy در برابر transferTo

**هدف:** سه روش کپی را از نظر کد و زمان مقایسه کنید.

1. یک فایل حدود ۱۰۰–۲۰۰ MiB بسازید (یا از فایل بزرگ موجود کپی بگیرید).
2. سه پیاده‌سازی:

```java
// A) Stream کلاسیک با بافر
void copyStream(Path src, Path dst) throws IOException {
    try (InputStream in = new BufferedInputStream(Files.newInputStream(src));
         OutputStream out = new BufferedOutputStream(Files.newOutputStream(dst))) {
        in.transferTo(out);
    }
}

// B) NIO.2
void copyFiles(Path src, Path dst) throws IOException {
    Files.copy(src, dst, StandardCopyOption.REPLACE_EXISTING);
}

// C) FileChannel.transferTo
void copyTransfer(Path src, Path dst) throws IOException {
    try (FileChannel in = FileChannel.open(src, StandardOpenOption.READ);
         FileChannel out = FileChannel.open(dst,
                 StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING,
                 StandardOpenOption.WRITE)) {
        long pos = 0, size = in.size();
        while (pos < size) {
            pos += in.transferTo(pos, size - pos, out);
        }
    }
}
```

3. هر کدام را حداقل دو بار اجرا کنید (Cold تقریباً یک‌بار، سپس Warm).
4. زمان را با `System.nanoTime` ثبت کنید.

**قبول:** جدول سه ستونی زمان + توضیح یک‌خطی کدام برای کار روزمره کافی است (معمولاً `Files.copy` مگر نیاز خاص).

---

## Lab 2 — رفت‌وبرگشت UTF-8 و رفع Mojibake

**هدف:** Charset را صریح کنید و متن خراب را تشخیص دهید.

1. رشتهٔ فارسی + emoji را با UTF-8 بنویسید:

```java
String text = "سلام IO — فایل «آزمایش» ✨";
Path p = Path.of("data/utf8-roundtrip.txt");
Files.writeString(p, text, StandardCharsets.UTF_8);
String back = Files.readString(p, StandardCharsets.UTF_8);
System.out.println(back.equals(text));
```

2. عمداً همان بایت‌ها را با Charset اشتباه بخوانید (مثلاً `ISO_8859_1`) و خروجی را ببینید — این **Mojibake** (متن به‌هم‌ریخته) است.
3. بایت‌ها را دوباره با UTF-8 درست بخوانید و ثابت کنید داده روی دیسک سالم بوده.

**قبول:** در `notes.md` بنویسید چرا «درست به نظر رسیدن در Console» جایگزین Charset صریح نیست.

---

## Lab 3 — فرمت باینری کوچک با DataOutput

**هدف:** یک Record ثابت بنویسید/بخوانید.

قالب پیشنهادی:

- `int` نسخه = ۱
- `UTF` نام (Modified UTF-8 مربوط به `DataOutput`)
- `long` timestamp
- `double` مقدار

```java
Path bin = Path.of("data/record.bin");
try (DataOutputStream out = new DataOutputStream(
        new BufferedOutputStream(Files.newOutputStream(bin)))) {
    out.writeInt(1);
    out.writeUTF("sensor-A");
    out.writeLong(System.currentTimeMillis());
    out.writeDouble(36.6);
}

try (DataInputStream in = new DataInputStream(
        new BufferedInputStream(Files.newInputStream(bin)))) {
    int ver = in.readInt();
    String name = in.readUTF();
    long ts = in.readLong();
    double v = in.readDouble();
    System.out.printf("ver=%d name=%s ts=%d v=%f%n", ver, name, ts, v);
}
```

**قبول:** فایل را در Hex Viewer نگاه کنید و Offset تقریبی فیلدها را علامت بزنید. تفاوت `writeUTF` با UTF-8 خالص `Files.writeString` را یک جمله بنویسید.

---

## Lab 4 — اسکلت سرور Echo با Selector

**هدف:** Non-blocking Accept/Read/Write مینیمال (نه Production).

```java
try (Selector selector = Selector.open();
     ServerSocketChannel server = ServerSocketChannel.open()) {
    server.bind(new InetSocketAddress(9090));
    server.configureBlocking(false);
    server.register(selector, SelectionKey.OP_ACCEPT);

    ByteBuffer buf = ByteBuffer.allocate(1024);
    while (true) {
        selector.select();
        Iterator<SelectionKey> it = selector.selectedKeys().iterator();
        while (it.hasNext()) {
            SelectionKey key = it.next();
            it.remove();
            if (key.isAcceptable()) {
                SocketChannel client = server.accept();
                client.configureBlocking(false);
                client.register(selector, SelectionKey.OP_READ);
            } else if (key.isReadable()) {
                SocketChannel client = (SocketChannel) key.channel();
                buf.clear();
                int n = client.read(buf);
                if (n < 0) { client.close(); continue; }
                buf.flip();
                client.write(buf); // echo ساده؛ برای پیام ناقص باید تجمع بافر داشته باشید
            }
        }
    }
}
```

تست: با `curl` / `Test-NetConnection` / کلاینت سوکت ساده به `localhost:9090` داده بفرستید.

**قبول:** یک اتصال را Accept و Echo می‌بینید؛ در notes محدودیت «write ناقص» و نیاز به OP_WRITE را یادداشت کنید.

---

## Lab 5 — WatchService روی یک پوشه

**هدف:** رویداد Create/Modify/Delete را مشاهده کنید.

1. پوشهٔ `data/inbox` بسازید و کد فصل ۲۰ را اجرا کنید.
2. از فایل‌اکسپلورر یا ترمینال فایلی بسازید، ویرایش کنید، حذف کنید.
3. اگر ویرایشگر چند رویداد ساخت، تعداد را بشمارید.

**قبول:** لاگ رویدادها + توضیح یک مورد OVERFLOW یا چندMODIFY غیرمنتظره (اگر دیدید).

---

## ۲۳.۲ ایده‌های پروژهٔ Expert

1. **Log Rotator:** `BufferedWriter` روی فایل جاری؛ با عبور از N مگابایت → بستن، `Files.move` با timestamp، فایل جدید؛ اختیاری فشرده‌سازی در Thread جدا.
2. **Key-Value File Store:** Record با طول+کلید+طول+ارزش (`DataOutput`)؛ Index حافظه‌ای `Map<String, Long>`؛ `get`/`put` با `FileChannel`؛ نسخهٔ ۱ بدون Concurrent؛ بحث کوتاه Durability و `force`.
3. **Inbox Processor:** WatchService؛ پردازش فایل جدید و `ATOMIC_MOVE` به `processed/`؛ Path Traversal را طبق فصل ۲۱ مهار کنید.

برای هر پروژه یک README یک‌صفحه‌ای طراحی + اسکلت کد کافی است.

---

## ۲۳.۳ معیار تمام‌شدن و دام‌ها

| Lab | شاهد |
|-----|------|
| ۱ | جدول زمان سه روش |
| ۲ | roundtrip برابر + نمونه mojibake |
| ۳ | خواندن Record + نگاه Hex |
| ۴ | Echo حداقل یک پیام |
| ۵ | لاگ رویداد پوشه |

دام‌ها: آنتی‌ویروس روی پوشهٔ بنچمارک؛ نبستن Selector (پورت اشغال)؛ فرض تکمیل کامل یک `SocketChannel.write`؛ پاک نکردن فایل‌های بزرگ Lab1.

---

**قبلی:** [۲۲. داخلی و Performance](22-internals-and-performance.md)  
**بعدی:** [۲۴. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](24-reference-glossary-and-checklists.md)
