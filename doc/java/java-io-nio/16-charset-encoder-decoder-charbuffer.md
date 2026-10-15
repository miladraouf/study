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

# ۱۶. Charset Encoder/Decoder و CharBuffer

`String.getBytes("UTF-8")` برای کار ساده کافی است؛ وقتی Stream ناقص، خطای Encoding، یا تبدیل جریانی دارید، باید `CharsetEncoder` / `CharsetDecoder` و `CharBuffer` را بشناسید.

**هدف یادگیری:** `Charset.forName`، ساخت Encoder/Decoder، `CodingErrorAction`، `encode`/`decode` با Bufferها، ورودی malformed، و Decoding افزایشی برای Stream را درست به کار ببرید.

**پیش‌نیاز:** [فصل ۱۵ — FileChannel](15-filechannel-transfer-scatter-gather.md) و مبانی بایت/کاراکتر در [فصل ۳](03-bytes-vs-characters-and-charset.md).

**خروجی پایان فصل:** متن را با Encoder به بایت و برعکس تبدیل می‌کنید، رفتار REPLACE/REPORT را تنظیم می‌کنید، و یک تکهٔ UTF-8 ناقص را Incremental Decode می‌کنید.

---

## ۱۶.۱ Charset، Encoder و Decoder

```java
Charset utf8 = StandardCharsets.UTF_8;          // ترجیح برای UTF-8
Charset cs = Charset.forName("Windows-1256"); // نام رسمی IANA/Java

CharsetEncoder enc = utf8.newEncoder();
CharsetDecoder dec = utf8.newDecoder();
```

`StandardCharsets` ثابت‌های امن و بدون Exception نام دارد. `forName` اگر Charset نباشد `UnsupportedCharsetException` می‌دهد.

## ۱۶.۲ CharBuffer در کنار ByteBuffer

`CharBuffer` همان مدل اندیس Buffer را برای `char` دارد: `allocate`، `wrap(String)` / `wrap(char[])`، `flip`، `clear`.

```java
CharBuffer chars = CharBuffer.wrap("سلام NIO");
ByteBuffer bytes = StandardCharsets.UTF_8.encode(chars); // میان‌بر؛ خروجی آمادهٔ خواندن است
CharBuffer back = StandardCharsets.UTF_8.decode(bytes);
```

میان‌برهای `Charset.encode`/`decode` داخلی Encoder/Decoder می‌سازند؛ برای کنترل خطا و حالت جریانی، نمونهٔ Encoder را نگه دارید.

## ۱۶.۳ CodingErrorAction

وقتی بایت/کاراکتر غیرقابل‌نگاشت است:

| Action | رفتار |
|--------|--------|
| `REPORT` | `MalformedInputException` / `UnmappableCharacterException` (پیش‌فرض بسیاری Encoderها) |
| `REPLACE` | جایگزینی با بایت/کاراکتر جایگزین (مثلاً `?`) |
| `IGNORE` | حذف خاموش |

```java
CharsetDecoder dec = StandardCharsets.UTF_8.newDecoder()
        .onMalformedInput(CodingErrorAction.REPLACE)
        .onUnmappableCharacter(CodingErrorAction.REPLACE);

CharsetEncoder enc = StandardCharsets.US_ASCII.newEncoder()
        .onUnmappableCharacter(CodingErrorAction.REPORT);
```

برای دادهٔ غیرقابل‌اعتماد شبکه اغلب REPLACE یا REPORT آگاهانه؛ IGNORE را فقط وقتی عمداً می‌خواهید نویز را دور بریزید.

## ۱۶.۴ encode / decode سطح پایین با CoderResult

```java
CharsetEncoder enc = StandardCharsets.UTF_8.newEncoder();
CharBuffer in = CharBuffer.wrap("Hello");
ByteBuffer out = ByteBuffer.allocate(32);

CoderResult cr = enc.encode(in, out, true); // true = endOfInput
if (cr.isError()) {
    cr.throwException();
}
enc.flush(out);
out.flip();
```

`CoderResult` می‌تواند `OVERFLOW` (بافر خروجی کوچک)، `UNDERFLOW` (ورودی تمام یا ناقص)، یا Error باشد. در حلقهٔ جریانی OVERFLOW را با بزرگ‌کردن/خالی‌کردن خروجی و UNDERFLOW را با خواندن بایت بیشتر مدیریت می‌کنید.

## ۱۶.۵ Malformed input و UTF-8 ناقص

یک Code Point چندبایتی ممکن است وسط Packet قطع شود. Decoder حالت داخلی دارد؛ نباید برای هر تکه Decoder جدید بسازید اگر می‌خواهید مرز multibyte درست شود.

```java
CharsetDecoder dec = StandardCharsets.UTF_8.newDecoder()
        .onMalformedInput(CodingErrorAction.REPORT);

ByteBuffer incoming = ByteBuffer.allocate(256);
CharBuffer decoded = CharBuffer.allocate(256);

// فرض: چند بار از Socket خوانده‌اید و به incoming put کرده‌اید
incoming.flip();
CoderResult r = dec.decode(incoming, decoded, false); // هنوز endOfInput نیست
incoming.compact(); // باقی‌ماندهٔ بایت ناقص برای دور بعد

// وقتی Stream تمام شد:
incoming.flip();
dec.decode(incoming, decoded, true);
dec.flush(decoded);
decoded.flip();
```

این همان الگوی Incremental Decoding برای Stream است که `InputStreamReader` پشت صحنه انجام می‌دهد.

## ۱۶.۶ چه وقت از Reader ساده استفاده کنیم؟

برای فایل متنی روزمره: `Files.newBufferedReader(path, UTF_8)` یا `InputStreamReader` کافی است. Encoder/Decoder صریح وقتی لازم است که:

- با `ByteBuffer` / Channel کار می‌کنید؛
- باید خطای Encoding را سیاست‌گذاری کنید؛
- پروتکل باینری مخلوط با متن دارید؛
- Decoding را بین چند خواندن نگه می‌دارید.

## ۱۶.۷ دام‌های رایج

1. **استفاده از Charset پیش‌فرض پلتفرم** به‌جای UTF-8 صریح.
2. **Decoder جدید برای هر Chunk** و شکستن کاراکتر چندبایتی.
3. **نادیده گرفتن `flush`** در پایان Encode/Decode جریانی.
4. **فرض اینکه `encode(String)` همیشه بدون خطا است** روی Charset محدود مثل US-ASCII با متن فارسی.
5. **مخلوط کردن `asCharBuffer` (UTF-16 خام) با UTF-8 فایل.**

## ۱۶.۸ تمرین کوتاه

رشتهٔ فارسی را با UTF-8 Encode کنید؛ عمداً یک بایت وسط Sequence را خراب کنید؛ یک‌بار با REPORT و یک‌بار با REPLACE Decode کنید و تفاوت Exception/خروجی را ببینید. سپس دو Chunk ناقص UTF-8 را با یک Decoder جریانی به هم بچسبانید.

---

**قبلی:** [۱۵. FileChannel، انتقال صفرکپی و Scatter/Gather](15-filechannel-transfer-scatter-gather.md)  
**بعدی:** [۱۷. Memory-Mapped File و MappedByteBuffer](17-memory-mapped-files.md)
