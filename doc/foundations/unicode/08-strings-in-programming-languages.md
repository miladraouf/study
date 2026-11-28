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

# رشته در زبان‌های برنامه‌نویسی

**هدف یادگیری:** ببینید چرا طول «سارا محمدی» در Python و JavaScript یکی است و طول 😀 در همان دو زبان یکی نیست.

**پیش‌نیاز:** [Code Point](02-what-is-unicode-characters-and-code-points.md)، [UTF-16 و Surrogate](04-utf-16-utf-32-and-bom.md)، و [Mojibake](07-mojibake-detection-and-file-conversion.md).

**خروجی پایان فصل:** می‌گویید هر زبان رشته را با چه واحدی نگه می‌دارد، برای Emoji پیمایش امن می‌نویسید، و روی فایل و شبکه Encoding را صریح می‌کنید.

---

**قبلی:** [Mojibake، تشخیص Encoding اشتباه و تبدیل فایل](07-mojibake-detection-and-file-conversion.md) | **بعدی:** [Normalization: NFC، NFD، NFKC و NFKD](09-normalization-nfc-nfd-nfkc-nfkd.md)

## سه لایهٔ طول برای نام داخل سفارش

`len("😀")` در یک زبان ۱ و در دیگری ۲ می‌شود و هر دو می‌توانند درست باشند اگر واحد شمارش فرق کند. UTF-16 Code Unit واحد ۱۶بیتی داخلی بسیاری از زبان‌هاست و برای این ایموجی برابر ۲ است. Code Point شمارهٔ یونیکد است و برای `U+1F600` برابر ۱ است. Grapheme Cluster (خوشهٔ نگاره‌ای) چیزی است که کاربر یک حرف می‌بیند و اینجا هم ۱ است، هرچند گاهی چند Code Point یک خوشه می‌سازند. `len` بدون نام لایه بی‌معناست و لایهٔ Grapheme در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) عمیق می‌شود.

نام «سارا محمدی» داخل `order.json` ده Code Point در BMP است، پس در UTF-16 هم ده Code Unit است. فاصلهٔ میان نام و نام خانوادگی هم یک Code Point است و در این شمارش هست. ایموجی اگر کنار رسید سفارش بیاید از BMP بیرون است و همان‌جاست که عددها می‌شکنند. در Python 3، `str` از دید برنامه‌نویس دنبالهٔ Code Point است و پیاده‌سازی داخلی ممکن است فشرده باشد. `bytes` بایت خام است و Encoding جدا دارد.

`len("سلام")` برابر ۴ است و `list("سلام")` همان چهار حرف را می‌دهد. `len("😀")` برابر ۱ است، `hex(ord("😀"))` برابر `0x1f600` است، و `encode("utf-8")` بایت‌های `b'\xf0\x9f\x98\x80'` را می‌سازد که طولشان ۴ است. حلقهٔ `for ch in "😀سلام"` هر Code Point را جدا چاپ می‌کند. Surrogate در Python معمولاً از برنامه‌نویس پنهان می‌ماند.

```python
print(len("سلام"), list("سلام"))
print(len("سارا محمدی"), len("😀"), hex(ord("😀")))
print("😀".encode("utf-8"), len("😀".encode("utf-8")))
```

تبدیل به بایت فقط با Encoding صریح است، یعنی `"سلام".encode("utf-8")` و برگشت با `decode("utf-8")`. `str` را جای `bytes` به سوکت ندهید، مگر کتابخانه خودش encode کند، و Charset قرارداد API را بخوانید. قاطی کردن `str` و `bytes` در hashlib یا شبکه، یا decode با Encoding پیش‌فرض سیستم، همان Mojibake فصل قبل را برمی‌گرداند. نام مشتری وقتی از حافظه به JSON می‌رود باید یک‌بار و با UTF-8 رمز شود.

## JavaScript و Java همان نام را با Code Unit می‌شمارند

رشته در JavaScript از نظر تاریخی دنبالهٔ UTF-16 Code Unit است و Code Point بیرون BMP به Surrogate Pair نیاز دارد. `"😀".length` برابر ۲ است. `charCodeAt(0)` مقدار `d83d` یعنی High Surrogate را می‌دهد و `charCodeAt(1)` مقدار `de00` یعنی Low Surrogate را. `codePointAt(0)` همان `1f600` است، یعنی یک Code Point. برای «سارا محمدی» مقدار `length` برابر ۱۰ می‌ماند، چون هر حرف BMP است و با شمارش Code Point در Python یکی است.

ایندکس براکتی و `charAt` روی Code Unit کار می‌کنند و حلقهٔ `for` با `e[i]` ممکن است نیمه‌نویسهٔ یتیم نشان دهد. `for...of` روی Code Point پیمایش می‌کند و `[..."😀"]` آرایه‌ای به طول ۱ می‌سازد. برش با `substring(0, n)` می‌تواند Surrogate را نصف کند. برای متنی که کاربر یک نویسه می‌بیند معمولاً کتابخانهٔ Grapheme لازم است و جزئیاتش در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) است.

```javascript
const e = "😀";
console.log(e.length);
console.log(e.charCodeAt(0).toString(16), e.charCodeAt(1).toString(16));
console.log(e.codePointAt(0).toString(16), [...e].length);
```

`String` در Java دنبالهٔ `char` است و هر `char` یک UTF-16 Code Unit. `"😀".length()` برابر ۲ است، `codePointCount(0, length())` برابر ۱ است، و `Integer.toHexString(codePointAt(0))` برابر `1f600` است. پیمایش درست با `codePointAt` شروع می‌شود و اندیس را به اندازهٔ `Character.charCount(cp)` جلو می‌برد. خواندن فایل را با `StandardCharsets.UTF_8` صریح کنید، چون `InputStreamReader` بدون Charset به Encoding پیش‌فرض پلتفرم وابسته است.

```java
String s = "😀سلام";
for (int i = 0; i < s.length(); ) {
    int cp = s.codePointAt(i);
    i += Character.charCount(cp);
}
```

بایت جدا در JavaScript از نوع `Uint8Array` یا `Buffer` است و متن شبکه را `TextDecoder` با Charset صریح می‌خواند. در Java بایت جدا `byte[]` است. هر دو زبان اگر فقط `length` ایموجی را به کلاینت سفارش گزارش کنند عدد ۲ می‌فرستند، در حالی که Python عدد ۱ می‌فرستد. برای نام «سارا محمدی» این اختلاف خاموش است و برای 😀 روشن می‌شود.

## .NET، سیم UTF-8، و دام برش رشته

در .NET هم `string` دنبالهٔ `char` با UTF-16 است. `Length` برای 😀 برابر ۲ است، `e[0]` خود High Surrogate را به‌صورت `char` برمی‌گرداند، و `char.ConvertToUtf32(e, 0)` برابر `1F600` است. `char` یک Code Unit است و `Rune` یک Code Point. `EnumerateRunes` روی `"😀سلام"` هر Rune را جدا می‌دهد. `StringInfo.GetTextElementEnumerator("👨‍💻")` به عنصر متنی نزدیک است و شرح Grapheme در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) است.

```csharp
var e = "😀";
Console.WriteLine(e.Length);
Console.WriteLine(e[0]);
Console.WriteLine(char.ConvertToUtf32(e, 0).ToString("X"));
```

`File.WriteAllText` با `new UTF8Encoding(encoderShouldEmitUTF8Identifier: false)` رشتهٔ «سلام» را UTF-8 بدون BOM می‌نویسد. `Encoding.UTF8.GetBytes` و `GetString` رفت و برگشت بایت و متن‌اند و بایت جدا این‌جا هم `byte[]` است. قاعده در هر چهار زبان یکی است: داخل حافظه با مدل رشتهٔ زبان کار کنید و روی دیسک و سیم Encoding را نام ببرید، معمولاً UTF-8. JSON مدرن متن Unicode است و لایهٔ انتقال همین سفارش اغلب UTF-8 است. دوبار encode نکنید، وگرنه نام دوباره به Mojibake [فصل ۷](07-mojibake-detection-and-file-conversion.md) برمی‌گردد.

محدودیت طول در پروتکل را بپرسید که بایت است، Code Unit است، یا واژهٔ مبهم «کاراکتر». مقایسهٔ امنیتی یا یکتایی نام ممکن است به Normalization نیاز داشته باشد و آن در [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md) است. فرض اینکه `length` تعداد حرف دیده‌شده است غلط است. حلقه روی ایندکس `char` در JavaScript و Java و C# برای Emoji نیمه‌کاره می‌ماند. `substring` ناشیانه می‌تواند نصف Surrogate Pair را ذخیره کند و رشته را نامعتبر کند.

در Python و JavaScript، و اگر JVM یا .NET در دسترس است، `len` یا `Length` را برای `"سلام"` و `"😀"` و `"👨‍💻"` چاپ کنید و جدول واحدها را برای خودتان بنویسید. در JavaScript فرق `charCodeAt` و `codePointAt` را برای همان ایموجی نشان دهید. تابعی بنویسید که فهرست Code Point را به‌صورت hex برگرداند، در JS با `for...of` و در Python با `ord`. یک فایل UTF-8 از نام مشتری بنویسید، با Encoding غلط Mojibake بسازید، و با Encoding درست تعمیر کنید.

```json
{
  "customerId": 42,
  "customerName": "سارا محمدی",
  "item": "چای",
  "cup": 1
}
```

مدل رشته یکسان نیست. Python با Code Point راحت است و JavaScript و Java و .NET با UTF-16 Code Unit و Surrogate Pair. برای «سارا محمدی» هر دو واحد ۱۰ است و برای 😀 یکی ۱ و دیگری ۲. پیش از بحث دربارهٔ `len`، واحد را نام ببرید. آنچه کاربر یک نویسه می‌بیند در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) ادامه دارد و یکسان‌سازی شکل ذخیره در [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md) است.
