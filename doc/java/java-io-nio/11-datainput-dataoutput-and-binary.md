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

# ۱۱. DataInput / DataOutput و فرمت باینری

**هدف یادگیری:** با `DataInputStream` / `DataOutputStream` انواع اولیه را به بایت تبدیل کنید، Endianness (ترتیب بایت) و `readUTF` را بفهمید، و یک فرمت فایل باینری ساده طراحی کنید.

**پیش‌نیاز:** [فصل ۱۰ — Path و Files](10-nio2-path-and-files-everyday.md)؛ سلسله‌مراتب Stream از فصل ۶.

**خروجی پایان فصل:** یک فایل با Magic Number، نسخه، و چند فیلد typed می‌نویسید/می‌خوانید؛ می‌دانید چرا رشته را Length-Prefix می‌کنند؛ و تفاوت این مدل با `ByteBuffer` را می‌گویید.

---

## ۱۱.۱ DataInput و DataOutput

این دو Interface قرارداد خواندن/نوشتن مقادیر اولیهٔ جاوا روی جریان بایتی‌اند:

- `readBoolean` / `writeBoolean`
- `readByte` / `writeByte` (و unsigned: `readUnsignedByte`)
- `readShort` / `writeShort`
- `readInt` / `writeInt`
- `readLong` / `writeLong`
- `readFloat` / `writeFloat`
- `readDouble` / `writeDouble`
- `readUTF` / `writeUTF`
- `readFully` — دقیقاً N بایت یا Exception

پیاده‌سازی رایج روی Stream: `DataInputStream` و `DataOutputStream`. روی فایل موقعیتی بعداً `RandomAccessFile` هم همین Interfaceها را پیاده می‌کند ([فصل ۱۳](13-random-access-file.md)).

## ۱۱.۲ نوشتن و خواندن اعداد — Big-Endian

`DataOutputStream.writeInt` و بقیهٔ چندبایتی‌ها به‌صورت **Big-Endian** (بایت پراهمیت اول — network byte order) نوشته می‌شوند. این مستقل از Endian سخت‌افزار JVM است؛ برای تبادل فایل/پروتکل قابل‌پیش‌بینی است.

```java
Path path = Path.of("nums.bin");
try (DataOutputStream out = new DataOutputStream(
        new BufferedOutputStream(Files.newOutputStream(path)))) {
    out.writeInt(0x01020304);
    out.writeLong(99L);
    out.writeDouble(3.14);
}

try (DataInputStream in = new DataInputStream(
        new BufferedInputStream(Files.newInputStream(path)))) {
    int i = in.readInt();    // 0x01020304
    long L = in.readLong();
    double d = in.readDouble();
}
```

اگر پروتکل طرف مقابل Little-Endian است، یا خودتان Byte بسازید یا از `ByteBuffer.order(ByteOrder.LITTLE_ENDIAN)` استفاده کنید.

## ۱۱.۳ رشته‌ها: writeUTF و Length-Prefix

`writeUTF` فرمت خاصی دارد (مربوط به Modified UTF-8 جاوا): ابتدا یک `unsigned short` طول بایتی، بعد بایت‌های Encoded. محدودیت: طول Encoded حداکثر ۶۵۵۳۵ بایت.

```java
out.writeUTF("سلام"); // ممکن است برای متن خیلی بلند مناسب نباشد
String s = in.readUTF();
```

برای کنترل بیشتر، Length-Prefix دستی رایج است:

```java
void writeString(DataOutput out, String s) throws IOException {
    byte[] utf8 = s.getBytes(StandardCharsets.UTF_8);
    out.writeInt(utf8.length); // یا writeShort اگر مطمئنید کوچک است
    out.write(utf8);
}

String readString(DataInput in) throws IOException {
    int len = in.readInt();
    if (len < 0 || len > 1_000_000) {
        throw new IOException("invalid string length: " + len);
    }
    byte[] buf = new byte[len];
    in.readFully(buf);
    return new String(buf, StandardCharsets.UTF_8);
}
```

همیشه طول را Validate کنید تا فایل خراب یا خصمانه حافظه را منفجر نکند.

## ۱۱.۴ طراحی یک فرمت باینری ساده

اجزای معمول یک فایل سفارشی:

1. **Magic Number** — چند بایت ثابت برای شناسایی نوع فایل (`0xCAFEBABE`-مانند خودتان).
2. **Version** — برای سازگاری آینده.
3. **Header** — تعداد رکورد، فلگ‌ها، Offsetها.
4. **Payload** — رکوردهای تکراری با Layout ثابت یا Length-Prefix.

```java
static final int MAGIC = 0x4A494F31; // "JIO1" به‌صورت int

void writeRecords(Path path, List<String> names, int[] scores) throws IOException {
    if (names.size() != scores.length) {
        throw new IllegalArgumentException("size mismatch");
    }
    try (DataOutputStream out = new DataOutputStream(
            new BufferedOutputStream(Files.newOutputStream(path)))) {
        out.writeInt(MAGIC);
        out.writeShort(1); // version
        out.writeInt(names.size());
        for (int i = 0; i < names.size(); i++) {
            writeString(out, names.get(i));
            out.writeInt(scores[i]);
        }
    }
}

void readRecords(Path path) throws IOException {
    try (DataInputStream in = new DataInputStream(
            new BufferedInputStream(Files.newInputStream(path)))) {
        if (in.readInt() != MAGIC) {
            throw new IOException("bad magic");
        }
        int version = in.readUnsignedShort();
        if (version != 1) {
            throw new IOException("unsupported version: " + version);
        }
        int n = in.readInt();
        for (int i = 0; i < n; i++) {
            String name = readString(in);
            int score = in.readInt();
            System.out.println(name + " => " + score);
        }
    }
}
```

مستند Layout را کنار کد نگه دارید؛ بدون Schema، فایل باینری سریع غیرقابل‌نگهداری می‌شود.

## ۱۱.۵ مقایسه با ByteBuffer

| | `Data*Stream` | `ByteBuffer` |
|--|---------------|--------------|
| مدل | جریان ترتیبی | بافر با position/limit |
| Endian | ثابت Big-Endian | قابل تنظیم با `order` |
| مناسب برای | فایل/Socket خطی | Channel، پروتکل، Zero-copy نسبی |
| Random access داخل بافر | خیر (مگر چند Stream) | بله با `position` |

```java
ByteBuffer buf = ByteBuffer.allocate(16);
buf.order(ByteOrder.BIG_ENDIAN);
buf.putInt(MAGIC);
buf.putInt(42);
buf.flip();
int magic = buf.getInt();
```

برای Channel و NIO عمیق‌تر به [فصل ۱۴](14-bytebuffer-and-typed-buffers.md) بروید. قانون سرانگشتی: جریان کلاسیک + فرمت ساده → `Data*Stream`؛ کار با `FileChannel`/شبکه NIO → `ByteBuffer`.

## ۱۱.۶ دام‌های رایج

- مخلوط کردن متن خط‌محور (`Writer`) با فیلدهای `Data*` در یک فایل بدون مرز روشن.
- فراموش کردن Buffer دور `Data*Stream` روی فایل بزرگ.
- اعتماد به `readUTF` برای رشته‌های چندمگابایتی یا کاراکترهای خاص Modified UTF-8.
- نخواندن `readFully` و فرض اینکه `read(byte[])` همیشه بافر را پر می‌کند.
- نداشتن Magic/Version → بعداً نمی‌فهمید فایل مال کدام نسخه است.

---

**قبلی:** [۱۰. NIO.2 روزمره: Path و Files](10-nio2-path-and-files-everyday.md)  
**بعدی:** [۱۲. Serialization با Object Stream](12-object-serialization.md)
