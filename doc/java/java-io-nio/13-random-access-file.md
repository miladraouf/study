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

# ۱۳. RandomAccessFile و دسترسی موقعیتی

Stream معمولاً یک‌طرفه و Sequential (ترتیبی) است. وقتی باید وسط فایل بپرید، رکوردهای با اندازهٔ ثابت بخوانید، یا Index (فهرست) بسازید، `RandomAccessFile` ابزار کلاسیک `java.io` است.

**هدف یادگیری:** حالت‌های `"r"` / `"rw"`، `seek` / `getFilePointer`، `length`، `readFully` و ترکیب با `DataInput` را درست به کار ببرید و بدانید چه وقت `FileChannel.position` جایگزین بهتری است.

**پیش‌نیاز:** [فصل ۱۲ — Serialization](12-object-serialization.md) و آشنایی با `DataInput` / `DataOutput` از [فصل ۱۱](11-datainput-dataoutput-and-binary.md).

**خروجی پایان فصل:** یک فایل با Header + رکوردهای ثابت می‌نویسید/به‌روز می‌کنید، Pointer را کنترل می‌کنید، و تفاوت RAF با Channel را توضیح می‌دهید.

---

## ۱۳.۱ مدل ذهنی: یک Pointer روی فایل

`RandomAccessFile` یک File Pointer (اشاره‌گر فایل) نگه می‌دارد. هر `read`/`write` از همان موقعیت شروع می‌شود و Pointer را جلو می‌برد. با `seek(long pos)` می‌توانید به بایت دلخواه بپرید؛ با `getFilePointer()` موقعیت فعلی را می‌خوانید؛ با `length()` طول فایل را می‌گیرید و با `setLength` می‌توانید Truncate یا Extend کنید.

برخلاف `FileInputStream`، اینجا «فقط از اول تا آخر» اجباری نیست.

## ۱۳.۲ Modeها: `"r"` و `"rw"`

```java
try (RandomAccessFile raf = new RandomAccessFile("data.bin", "r")) {
    // فقط خواندن؛ اگر فایل نباشد FileNotFoundException
}

try (RandomAccessFile raf = new RandomAccessFile("data.bin", "rw")) {
    // خواندن و نوشتن؛ اگر نباشد معمولاً ساخته می‌شود
}
```

حالت‌های دیگر (`"rws"`، `"rwd"`) برای Sync فوری Metadata/محتوا روی دیسک‌اند؛ هزینهٔ عملکرد دارند. برای شروع همان `"r"` و `"rw"` کافی است.

## ۱۳.۳ seek، length و readFully

```java
try (RandomAccessFile raf = new RandomAccessFile("records.bin", "rw")) {
    raf.seek(0);
    raf.writeInt(1);           // نسخهٔ Header
    raf.writeLong(0L);         // تعداد رکورد (بعداً به‌روز می‌شود)

    long dataStart = raf.getFilePointer();
    raf.writeUTF("Alice");
    raf.writeInt(30);

    raf.seek(4);               // روی فیلد count
    raf.writeLong(1L);

    raf.seek(dataStart);
    String name = raf.readUTF();
    int age = raf.readInt();

    byte[] block = new byte[8];
    raf.seek(0);
    raf.readFully(block);      // یا همه را می‌خواند یا EOFException
}
```

`readFully` تضمین می‌کند کل آرایه پر شود؛ برای پروتکل باینری از `read(byte[])` که ممکن است کوتاه برگردد امن‌تر است.

## ۱۳.۴ ترکیب با DataInput / DataOutput

`RandomAccessFile` خودش `DataInput` و `DataOutput` را پیاده می‌کند: `readInt`، `writeDouble`، `readUTF` و بقیه در دسترس‌اند. همان قراردادهای فصل ۱۱ (Endianness شبکهٔ بزرگ‌اندین برای متدهای Data*) اینجا هم برقرار است.

برای ساختار Index ساده:

```java
// offset رکورد i = HEADER + i * RECORD_SIZE
static final int HEADER = 16;
static final int RECORD_SIZE = 24;

static void writeRecord(RandomAccessFile raf, int index, long id, int score)
        throws IOException {
    raf.seek(HEADER + (long) index * RECORD_SIZE);
    raf.writeLong(id);
    raf.writeInt(score);
    raf.write(new byte[12]); // padding تا ۲۴ بایت
}
```

## ۱۳.۵ چه وقت در برابر FileChannel.position؟

| نیاز | پیشنهاد |
|------|---------|
| API ساده + DataInput روی یک فایل | `RandomAccessFile` |
| ByteBuffer، transferTo، map، Scatter/Gather | `FileChannel` |
| NIO.2 و Pathمحور | `Files.newByteChannel` → `FileChannel` |
| قفل فایل، force، truncate پیشرفته | معمولاً Channel |

می‌توانید از همان RAF کانال بگیرید: `raf.getChannel()` — فصل ۱۵ این مسیر را عمیق می‌کند. برای کد جدید که با Buffer کار می‌کند، اغلب مستقیم `FileChannel` تمیزتر است؛ RAF هنوز برای ابزارهای کوچک و پایگاه‌دادهٔ خیلی سبک (databases-lite) رایج است.

## ۱۳.۶ کاربردهای واقعی

- **Index فایل:** جدول offset در ابتدای فایل؛ پرش به رکورد بدون Scan کامل.
- **به‌روزرسانی درجا:** تغییر یک فیلد بدون بازنویسی کل فایل.
- **Log با Header:** شمارنده یا checksum در offset ثابت.
- **آموزش ساختار فایل:** قبل از رفتن به Memory-Mapped یا موتور ذخیرهٔ واقعی.

## ۱۳.۷ دام‌های رایج

1. **فراموش کردن `seek` قبل از نوشتن دوباره:** Pointer بعد از خواندن جلو رفته؛ بازنویسی Header بدون `seek(0)` داده را خراب می‌کند.
2. **فرض اینکه `read` همیشه پر می‌کند:** برای بلوک ثابت از `readFully` استفاده کنید.
3. **رکورد با طول متغیر بدون Index:** `seek` به «رکورد nام» بدون offset ذخیره‌شده ممکن نیست مگر Scan کنید.
4. **باز گذاشتن بدون try-with-resources:** Handle فایل Leak می‌شود.
5. **مقایسه با Stream برای کپی خطی بزرگ:** برای انتقال یک‌طرفه، Channel/`Files.copy` معمولاً ساده‌تر و سریع‌تر است.

## ۱۳.۸ تمرین کوتاه

فایلی با Header هشت‌بایتی (`long count`) و رکوردهای ۱۶ بایتی بسازید؛ سه رکورد بنویسید، count را به‌روز کنید، سپس رکورد دوم را با `seek` بخوانید.

---

**قبلی:** [۱۲. Serialization با Object Stream](12-object-serialization.md)  
**بعدی:** [۱۴. ByteBuffer و Bufferهای typed](14-bytebuffer-and-typed-buffers.md)
