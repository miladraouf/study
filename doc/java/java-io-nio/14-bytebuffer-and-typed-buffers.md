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

# ۱۴. ByteBuffer و Bufferهای typed

قلب مدل NIO یک Buffer است: ظرفی با اندیس‌های صریح، نه فقط آرایهٔ خام. بدون فهم `capacity` / `position` / `limit` / `mark`، تقریباً همهٔ Channelها گیج‌کننده می‌شوند.

**هدف یادگیری:** حالت‌های Buffer، `allocate` در برابر `allocateDirect`، `wrap`، عملیات `flip`/`clear`/`compact`/`rewind`، get/put نسبی و مطلق، Viewهای typed و Byte Order را مسلط شوید.

**پیش‌نیاز:** [فصل ۱۳ — RandomAccessFile](13-random-access-file.md) و مدل ذهنی Channel/Buffer از [فصل ۴](04-mental-model-stream-channel-buffer.md).

**خروجی پایان فصل:** یک دور کامل «پر کردن → flip → خالی کردن → clear/compact» را روی کاغذ و در کد اجرا می‌کنید و Viewهای `asIntBuffer` را با Endian درست می‌خوانید.

---

## ۱۴.۱ چهار اندیس کلیدی

برای هر `Buffer`:

| ویژگی | معنی |
|-------|------|
| `capacity` | ظرفیت ثابت بافر |
| `position` | اندیس بعدی خواندن/نوشتن |
| `limit` | اولین اندیس غیرمجاز |
| `mark` | نقطهٔ یادآوری اختیاری برای `reset` |

Invariant: `0 ≤ mark ≤ position ≤ limit ≤ capacity`.

ناحیهٔ قابل‌خواندن بعد از `flip`: از `position` تا `limit`.

## ۱۴.۲ ساخت: allocate، allocateDirect، wrap

```java
ByteBuffer heap = ByteBuffer.allocate(1024);       // روی Heap JVM
ByteBuffer direct = ByteBuffer.allocateDirect(1024); // خارج Heap (معمولاً)
byte[] arr = new byte[64];
ByteBuffer wrapped = ByteBuffer.wrap(arr);         // روی همان آرایه
ByteBuffer sliceOfArr = ByteBuffer.wrap(arr, 8, 16); // offset + length
```

- **Heap Buffer:** ساخت ارزان؛ برای منطق خالص جاوا مناسب.
- **Direct Buffer:** کپی کمتر بین JVM و OS در IO شبکه/فایل؛ تخصیص و آزادسازی گران‌تر؛ جزئیات در فصل ۲۲.
- **wrap:** بدون کپی؛ تغییر Buffer همان آرایه را عوض می‌کند و برعکس.

## ۱۴.۳ flip، clear، compact، rewind

الگوی کلاسیک Channel:

```java
ByteBuffer buf = ByteBuffer.allocate(256);
int n = channel.read(buf);     // بایت‌ها نوشته می‌شوند؛ position جلو می‌رود
buf.flip();                    // limit = position قبلی؛ position = 0
channel.write(buf);            // از position تا limit می‌خواند/می‌فرستد
buf.clear();                   // آمادهٔ نوشتن دوباره (داده پاک نمی‌شود؛ اندیس‌ها ریست)
```

- `rewind()`: `position = 0`؛ `limit` ثابت — برای خواندن دوبارهٔ همان محتوا.
- `compact()`: بایت‌های خوانده‌نشده را به ابتدای بافر می‌کشد؛ بعد می‌توانید دوباره `read` کنید (پروتکل‌های جریانی).
- `mark()` / `reset()`: برگشت به علامت؛ اگر mark نامعتبر باشد Exception.

**دام:** بعد از نوشتن در بافر، بدون `flip` خواندن/نوشتن Channel اشتباه است.

## ۱۴.۴ get/put: نسبی در برابر مطلق

```java
ByteBuffer b = ByteBuffer.allocate(16);
b.put((byte) 1);          // نسبی: از position؛ بعد position++
b.putInt(0x01020304);     // چهار بایت طبق byteOrder
byte x = b.get(0);        // مطلق: position عوض نمی‌شود
int v = b.getInt(1);      // مطلق از اندیس ۱
```

نسبی برای پر/خالی کردن ترتیبی؛ مطلق برای Header در offset ثابت بدون به‌هم‌زدن `position`.

## ۱۴.۵ Byte Order

پیش‌فرض `ByteBuffer`: `ByteOrder.BIG_ENDIAN` (شبکه و DataInput جاوا).

```java
buf.order(ByteOrder.LITTLE_ENDIAN);
buf.putInt(1); // بایت‌ها: 01 00 00 00 روی little-endian
```

قبل از خواندن ساختار باینری خارجی (فایل Windows، برخی پروتکل‌ها) Order را صریح تنظیم کنید.

## ۱۴.۶ Viewهای typed و as*Buffer

```java
ByteBuffer raw = ByteBuffer.allocate(16);
raw.order(ByteOrder.BIG_ENDIAN);
IntBuffer ints = raw.asIntBuffer();
ints.put(0, 100);
ints.put(1, 200);
// raw حالا هشت بایت اول را به‌صورت دو int دارد

CharBuffer chars = raw.asCharBuffer();
LongBuffer longs = raw.asLongBuffer();
FloatBuffer floats = raw.asFloatBuffer();
DoubleBuffer doubles = raw.asDoubleBuffer();
ShortBuffer shorts = raw.asShortBuffer();
```

View روی همان حافظه است؛ `position` بافر View مستقل از بافر بایت است (اشتراک محتوا، نه لزوماً اندیس یکسان). برای متن، اغلب `CharsetEncoder`/`CharBuffer` فصل ۱۶ مناسب‌تر از `asCharBuffer` خام است مگر فرمت UTF-16 ثابت داشته باشید.

## ۱۴.۷ duplicate و slice

```java
ByteBuffer dup = buf.duplicate(); // همان محتوا؛ اندیس مستقل
ByteBuffer sl = buf.slice();      // از position فعلی تا limit؛ capacity کوچک‌تر
```

`slice` برای فرستادن «پنجره» به متد دیگر بدون کپی مفید است. تغییر محتوا در slice روی اصل دیده می‌شود.

## ۱۴.۸ دام‌های رایج

1. **`clear` را با پاک‌کردن محتوا یکی دانستن:** فقط اندیس‌ها عوض می‌شوند.
2. **فراموش کردن `flip` بین write-into و read-from.**
3. **مخلوط کردن Order پیش‌فرض با فایل little-endian.**
4. **فرض اینکه Direct همیشه سریع‌تر است** برای بافرهای خیلی کوچک یا بدون IO واقعی.
5. **نگه داشتن Direct Bufferهای بزرگ بدون رها کردن مرجع** → فشار Native Memory.

## ۱۴.۹ تمرین کوتاه

۲۵۶ بایت allocate کنید؛ چند `int` با LITTLE_ENDIAN بنویسید؛ `flip` کنید؛ با `asIntBuffer` بخوانید؛ سپس `compact` را در یک حلقهٔ فرضی «نیمه‌خوانده» آزمایش کنید.

---

**قبلی:** [۱۳. RandomAccessFile و دسترسی موقعیتی](13-random-access-file.md)  
**بعدی:** [۱۵. FileChannel، انتقال صفرکپی و Scatter/Gather](15-filechannel-transfer-scatter-gather.md)
