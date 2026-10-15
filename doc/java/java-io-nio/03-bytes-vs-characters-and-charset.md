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

# ۳. بایت در برابر کاراکتر و نقش Charset

**هدف یادگیری:** تفاوت `byte` و `char` در جاوا را دقیق بفهمید، نقش Charset را در پل بایت↔متن یاد بگیرید، و بدانید چرا Default Encoding خطرناک است.

**پیش‌نیاز:** [فصل ۱](01-prerequisites-files-fd-and-bytes.md) و [فصل ۲](02-package-map-io-vs-nio.md).

**خروجی پایان فصل:** بتوانید متن را فقط با Charset صریح بخوانید/بنویسید، Mojibake را تشخیص دهید، و `InputStreamReader` / `OutputStreamWriter` را به‌عنوان پل درست به کار ببرید.

---

## ۳.۱ دو دنیا: بایت خام و متن

| مفهوم | در جاوا | معنی |
|--------|---------|------|
| `byte` | ۸ بیت (در جاوا signed: ‎-128..127) | واحد دادهٔ OS، فایل، شبکه |
| `char` | ۱۶ بیت | یک **UTF-16 Code Unit**، نه لزوماً یک «حرف قابل‌دیدن» |
| `String` | دنباله‌ای از `char` (مفهوماً) | متن منطقی؛ روی دیسک بدون Encoding ذخیره نمی‌شود |

سیستم‌عامل فایل را به‌صورت بایت نگه می‌دارد. وقتی می‌گویید «محتوای متنی»، باید بگویید **با کدام Charset** آن بایت‌ها را تفسیر کنیم.

```java
byte b = (byte) 0xD8; // یک بایت؛ به‌تنهایی «حرف» نیست
char c = 'س';        // یک code unit؛ ممکن است بخشی از زوج باشد
```

## ۳.۲ `char` یعنی UTF-16 Code Unit

در جاوا، `char` یک Code Unit از UTF-16 است:

- بیشتر نویسه‌های BMP در یک `char` جا می‌شوند.
- نویسه‌های Supplementary (مثل بعضی Emoji) به **Surrogate Pair** نیاز دارند: دو `char`.
- پس `string.length()` تعداد Code Unit است، نه همیشه تعداد Grapheme قابل‌دیدن.

```java
String emoji = "😀";
System.out.println(emoji.length());      // 2 (دو char)
System.out.println(emoji.codePointCount(0, emoji.length())); // 1
```

برای IO متنی روزمره، مهم‌تر از Surrogate این است: **فایل UTF-8 بایت‌های متغیر ۱–۴ تایی دارد؛ داخل JVM معمولاً UTF-16 می‌شود.**

## ۳.۳ Charsetهای رایج

**Charset (مجموعهٔ نویسه / کدگذاری):** نگاشت استاندارد بین دنبالهٔ بایت و نویسه.

| Charset | کاربرد عملی |
|---------|-------------|
| `UTF-8` | پیش‌فرض مدرن وب، لاگ، JSON، سورس؛ بایت متغیر |
| `UTF-16` / `UTF-16BE` / `UTF-16LE` | نزدیک مدل داخلی جاوا؛ برای فایل گاهی با BOM |
| `ISO-8859-1` (Latin-1) | یک بایت = یک نویسه در محدودهٔ ۰–۲۵۵؛ برای فارسی کافی نیست |
| `US-ASCII` | زیرمجموعه؛ ۷ بیت مفید |

```java
import java.nio.charset.StandardCharsets;
import java.nio.charset.Charset;

Charset utf8 = StandardCharsets.UTF_8;
Charset latin1 = StandardCharsets.ISO_8859_1;
Charset byName = Charset.forName("UTF-8"); // در صورت نیاز به نام پویا
```

ترجیح دهید `StandardCharsets.UTF_8` را به‌جای رشتهٔ `"UTF-8"`؛ خطای تایپی و Checked Exception مربوط به نام نامعتبر کمتر می‌شود (`forName` می‌تواند `UnsupportedCharsetException` بدهد).

## ۳.۴ چرا Platform Default خطرناک است؟

متدهایی مثل `new String(bytes)` بدون Charset، یا `FileReader` قدیمی بدون Charset، از **Default Charset سیستم** استفاده می‌کنند.

```java
// خطرناک: روی ماشین شما UTF-8، روی سرور قدیمی شاید windows-1256
String s = new String(bytes);
try (FileReader fr = new FileReader("note.txt")) { // قبل از APIهای Charsetدار
    // ...
}
```

پیامد: همان فایل روی CI سبز و روی لپ‌تاپ همکار خراب است. قرارداد تیم باید باشد: **همیشه Charset را صریح بنویسید** مگر منبع واقعاً بایت خام باشد.

از جاوا ۱۱+ بسیاری APIها overload با `Charset` دارند؛ از جاوا ۱۸ به بعد Default Charset معمولاً UTF-8 است — ولی تکیه به «نسخه و OS» به‌جای صراحت، باز هم بوی شکنندگی می‌دهد.

## ۳.۵ Mojibake — وقتی Encoding اشتباه است

**Mojibake (متن درهم / کلمه‌ریختگی):** بایت‌های UTF-8 را با Latin-1 (یا برعکس) بخوانید؛ نتیجه شبیه `Ø³Ù„Ø§Ù…` یا علائم بی‌معنا می‌شود.

```java
byte[] utf8Bytes = "سلام".getBytes(StandardCharsets.UTF_8);

// اشتباه: تفسیر به‌عنوان Latin-1
String broken = new String(utf8Bytes, StandardCharsets.ISO_8859_1);
System.out.println(broken); // mojibake

// درست
String ok = new String(utf8Bytes, StandardCharsets.UTF_8);
System.out.println(ok); // سلام
```

قانون بازیابی: اگر منبع را دارید، دوباره با Charset درست decode کنید؛ اگر فقط رشتهٔ خراب دارید، گاهی می‌توان با `getBytes(wrong)` و `new String(..., right)` برعکس کرد — شکننده است؛ بهتر است ریشه را درست کنید.

## ۳.۶ پل Stream بایت ↔ Reader/Writer

`InputStream` بایت می‌دهد؛ `Reader` کاراکتر منطقی. پل استاندارد:

```java
try (InputStream in = Files.newInputStream(Path.of("note.txt"));
     Reader reader = new InputStreamReader(in, StandardCharsets.UTF_8);
     BufferedReader br = new BufferedReader(reader)) {
    String line;
    while ((line = br.readLine()) != null) {
        System.out.println(line);
    }
}
```

برای نوشتن:

```java
try (OutputStream out = Files.newOutputStream(Path.of("out.txt"));
     Writer w = new OutputStreamWriter(out, StandardCharsets.UTF_8);
     BufferedWriter bw = new BufferedWriter(w)) {
    bw.write("سلام دنیا");
    bw.newLine();
}
```

یا کوتاه‌تر با NIO.2:

```java
Files.writeString(Path.of("out.txt"), "سلام دنیا\n", StandardCharsets.UTF_8);
String text = Files.readString(Path.of("out.txt"), StandardCharsets.UTF_8);
```

## ۳.۷ بایت نامعتبر و CodingErrorAction

اگر بایت‌ها برای Charset نامعتبر باشند، رفتار Decoder قابل تنظیم است: گزارش، جایگزینی، یا نادیده. برای فایل‌های غیرقابل‌اعتماد (آپلود کاربر)، نادیده گرفتن خاموش می‌تواند داده را فاسد کند؛ بهتر است خطا را ببینید یا صریح جایگزین کنید.

```java
CharsetDecoder dec = StandardCharsets.UTF_8
        .newDecoder()
        .onMalformedInput(CodingErrorAction.REPORT);
```

جزئیات Encoder/Decoder در فصل ۱۶ است؛ اینجا فقط بدانید «decode همیشه موفق و بی‌صدا نیست».

## ۳.۸ دام‌های رایج

- `String.getBytes()` بدون Charset.
- فرض اینکه هر `char` یک حرف فارسی/Emoji است.
- خواندن UTF-8 با `ISO-8859-1` چون «هر بایت یک کاراکتر» ساده‌تر به نظر می‌رسد.
- مخلوط کردن BOM و UTF-16 بدون قرارداد مشخص.
- ذخیرهٔ متن در DB/فایل با یک Encoding و خواندن با دیگری بین سرویس‌ها.
- استفاده از `PrintStream` با Encoding پیش‌فرض برای خروجی چندزبانه بدون تنظیم.

## ۳.۹ چک‌لیست

- [ ] `byte` را از `char`/`String` جدا می‌کنم.
- [ ] می‌دانم `char` = UTF-16 code unit.
- [ ] UTF-8 را برای فایل/شبکهٔ متنی جدید پیش‌فرض می‌گذارم و صریح می‌نویسم.
- [ ] Mojibake را به اشتباه Charset نسبت می‌دهم، نه «خراب بودن جاوا».
- [ ] برای متن روی Stream بایت، از `InputStreamReader`/`OutputStreamWriter` یا `Files` با Charset استفاده می‌کنم.

---

**قبلی:** [۲. نقشهٔ پکیج‌ها](02-package-map-io-vs-nio.md)  
**بعدی:** [۴. مدل ذهنی: Stream، Channel و Buffer](04-mental-model-stream-channel-buffer.md)
