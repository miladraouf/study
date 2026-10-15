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

# ۴. مدل ذهنی: Stream، Channel و Buffer

**هدف یادگیری:** سه مفهوم مرکزی IO جاوا — Stream، Channel، Buffer — را طوری از هم جدا کنید که انتخاب API از روی عادت نباشد، از روی مدل باشد.

**پیش‌نیاز:** فصل‌های [۱](01-prerequisites-files-fd-and-bytes.md)، [۲](02-package-map-io-vs-nio.md) و [۳](03-bytes-vs-characters-and-charset.md).

**خروجی پایان فصل:** بتوانید روی کاغذ تفاوت لولهٔ متوالی با Endpoint دوسویه و پنجرهٔ حافظه را توضیح دهید، Blocking را از Non-blocking جدا کنید، و برای یک سناریو مسیر تصمیم بگیرید.

---

## ۴.۱ Stream — لولهٔ متوالی

**Stream (جریان)** در `java.io` یک لولهٔ یک‌طرفهٔ متوالی است:

- `InputStream` / `Reader`: داده را **بخوان**، جلو برو؛ معمولاً عقب‌گرد محدود یا ناممکن است.
- `OutputStream` / `Writer`: داده را **بنویس** و جلو برو.

```
منبع ──► [ InputStream ] ──► برنامه
برنامه ──► [ OutputStream ] ──► مقصد
```

ویژگی‌ها:

- مدل ذهنی ساده و سازگار با هزاران Library.
- اغلب Blocking.
- ترکیب با Decorator (`Buffered*`، `Data*`، …) رایج است.
- موقعیت دلخواه مثل «برو به بایت ۱۰۲۴» ذاتی نیست (برای آن `RandomAccessFile` یا `FileChannel` بهتر است).

```java
try (InputStream in = Files.newInputStream(Path.of("a.bin"))) {
    int first = in.read(); // یک بایت؛ یا -1 برای EOF
}
```

## ۴.۲ Channel — Endpoint دوسویه (اغلب)

**Channel (کانال)** در NIO بیشتر شبیه **دو سرِ باز یک اتصال** است تا یک لولهٔ یک‌طرفه:

- همان Channel ممکن است Readable و Writable باشد (`ByteChannel`).
- می‌تواند به فایل، Socket یا Pipe وصل باشد.
- گاهی Non-blocking می‌شود؛ گاهی با `Selector` چندتایی مدیریت می‌شود.
- با **Buffer** صحبت می‌کند، نه آرایهٔ خام به‌تنهایی (هرچند زیر پوست همان بایت‌هاست).

```
          ┌────────────┐
 برنامه ⟷ │  Channel   │ ⟷ فایل / Socket / Pipe
          │ + Buffer   │
          └────────────┘
```

```java
try (SeekableByteChannel ch = Files.newByteChannel(Path.of("a.bin"),
        StandardOpenOption.READ)) {
    ByteBuffer buf = ByteBuffer.allocate(256);
    int n = ch.read(buf);
}
```

`FileChannel` علاوه بر خواندن/نوشتن، `position`، `truncate`، `transferTo` و Mapping دارد — قدرت «کنترل» بیشتر از Stream خام.

## ۴.۳ Buffer — پنجرهٔ حافظه

**Buffer** یک آرایهٔ منطقی با سه شاخص کلاسیک است:

| شاخص | معنی |
|------|------|
| `capacity` | ظرفیت ثابت بافر |
| `limit` | تا کجا می‌توان خواند/نوشت |
| `position` | جای بعدی خواندن یا نوشتن |

```
capacity = 8
| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| D | D | D | D |   |   |   |   |
          ^position=4
                      ^limit=8   (حالت نوشتن پس از clear)

پس از flip برای خواندن:
| D | D | D | D |   |   |   |   |
^position=0
          ^limit=4
                      ^capacity=8
```

چرخهٔ رایج:

1. داده را با `put`/`channel.read` داخل Buffer بریزید.
2. `flip` کنید تا از اول تا `position` قبلی قابل خواندن شود.
3. با `get` یا `channel.write` مصرف کنید.
4. `clear` یا `compact` برای دور بعد.

```java
ByteBuffer buf = ByteBuffer.allocate(4);
buf.put((byte) 1).put((byte) 2);
buf.flip();
while (buf.hasRemaining()) {
    System.out.println(buf.get());
}
buf.clear();
```

بدون این مدل ذهنی، `flip` فراموش‌شده منبع باگ‌های خاموش است. عمق در فصل ۱۴؛ اینجا فقط جایگاه Buffer را در مثلث بدانید.

## ۴.۴ مقایسهٔ سه‌ستونی

| | Stream | Channel | Buffer |
|--|--------|---------|--------|
| استعاره | لوله | درگاه اتصال | پنجرهٔ حافظه |
| جهت | معمولاً یک‌طرفه | اغلب دوطرفه | نه «اتصال»؛ محفظهٔ داده |
| API اصلی | `java.io` | `java.nio.channels` | `java.nio` |
| موقعیت تصادفی | ضعیف | قوی (فایل) | N/A (شاخص داخل بافر) |
| Non-blocking | نادر/غیرمدل اصلی | بله (شبکه) | N/A |

## ۴.۵ Blocking در برابر Non-blocking

**Blocking:** فراخوانی `read` تا داده/EOF صبر می‌کند؛ Thread همان‌جا می‌ماند.

**Non-blocking:** `read` فوراً برمی‌گردد؛ ممکن است صفر بایت بخواند («هنوز چیزی نیست»). برنامه باید بعداً دوباره تلاش کند یا از `Selector` بفهمد کی آماده است.

```
Blocking:     Thread ──wait──► داده آماده ──► ادامه
Non-blocking: Thread ──read──► 0 بایت؟ ──► کار دیگر / select دوباره
```

نکته: Non-blocking برای فایل معمولی روی خیلی پلتفرم‌ها معنای شبکه‌ای ندارد؛ درخشش اصلی‌اش روی Socket Channel است (فصل ۱۸). برای فایل بزرگ بیشتر به Buffering، `FileChannel.transferTo` و Mapping فکر کنید تا به Non-blocking اجباری.

## ۴.۶ نمودار تصمیم (Flowchart متنی)

```
داده متن است؟
  ├─ بله → Charset صریح؟ (اگر نه → اول فصل ۳)
  │         └─ فایل کوچک/روزمره → Files.readString / Reader با Buffer
  │         └─ باید به Library با InputStream بدهی → InputStream + Reader پل
  └─ خیر (باینری)
            ├─ فقط کپی/خواندن ساده → Files.copy یا InputStream بافرشده
            ├─ نیاز به position / map / transfer → FileChannel + ByteBuffer
            ├─ هزاران اتصال شبکه → Non-blocking Channel + Selector (یا Framework)
            └─ تکمیل غیرهمزمان روی Thread کم → AsynchronousChannel (فصل ۱۹)
```

سؤال‌های کمکی:

1. حجم داده چقدر است و چند بار خوانده می‌شود؟
2. آیا Library قراردادی `Stream` دارد؟
3. آیا به Seek نیاز دارید؟
4. آیا گلوگاه تعداد اتصال است یا پهنای باند دیسک؟

## ۴.۷ یک مثال ذهنی واحد

خواندن ۴KB از فایل:

- **Stream:** `BufferedInputStream.read(byte[4096])` — ساده؛ JVM/OS ممکن است بیشتر Prefetch کند.
- **Channel:** `FileChannel.read(ByteBuffer)` — کنترل صریح بافر؛ مسیر به `transferTo` و Map باز است.
- **Files:** یک خط `Files.readAllBytes` — راحت؛ برای فایل عظیم خطرناک (همه‌چیز در Heap).

هر سه می‌توانند درست باشند؛ معیار Convenience، اندازه، و نیاز به کنترل است — نه شعار «NIO بهتر است».

## ۴.۸ دام‌های رایج

- قاطی کردن «Stream جاوا» با Stream APIی `java.util.stream` (نام مشترک، دنیای جدا).
- استفاده از Channel فقط چون «مدرن است»، بدون نیاز به قابلیت اضافه.
- فراموش کردن `flip` بعد از نوشتن در `ByteBuffer`.
- فرض Non-blocking روی فایل مثل Socket.
- خواندن کل فایل چندصد مگابایتی با `readAllBytes` چون مدل ذهنی فقط «ساده» بوده است.

## ۴.۹ چک‌لیست

- [ ] Stream را لولهٔ متوالی می‌بینم.
- [ ] Channel را Endpoint اتصال می‌بینم.
- [ ] Buffer را با position/limit/capacity می‌فهمم.
- [ ] Blocking را از Non-blocking جدا می‌کنم.
- [ ] برای سناریوی روزمره می‌توانم از flowchart بالا یک شاخه انتخاب کنم.

---

**قبلی:** [۳. بایت در برابر کاراکتر و Charset](03-bytes-vs-characters-and-charset.md)  
**بعدی:** [۵. Exception، try-with-resources و بستن منابع](05-exceptions-try-with-resources-and-closing.md)
