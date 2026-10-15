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

# فصل ۸: رشته در زبان‌های برنامه‌نویسی

`len("😀")` در یک زبان `1` و در دیگری `2` می‌شود؛ هر دو می‌توانند «درست» باشند اگر واحد شمارش فرق کند. این فصل مدل رشته در Python، JavaScript، Java و C#/.NET را مقایسه می‌کند: Code Point، UTF-16 Code Unit، Surrogate، و مرز با فایل/API.

**پیش‌نیاز:** [فصل ۲ — Code Point](02-what-is-unicode-characters-and-code-points.md)، [فصل ۴ — UTF-16 و Surrogate](04-utf-16-utf-32-and-bom.md)، [فصل ۷ — Mojibake](07-mojibake-detection-and-file-conversion.md)

**خروجی پایان فصل:** می‌گویید هر زبان رشته را با چه واحدی نگه می‌دارد؛ پیمایش امن برای Emoji می‌نویسید؛ و هنگام صحبت با فایل یا شبکه Encoding را صریح می‌کنید. برای Grapheme Cluster (خوشهٔ نگاره‌ای) به [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) بروید.

**قبلی:** [فصل ۷](07-mojibake-detection-and-file-conversion.md) · **بعدی:** [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md)

## فهرست مطالب

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [سه لایهٔ «طول» که باید جدا شوند](#سه-لایهٔ-طول-که-باید-جدا-شوند)
3. [Python 3](#python-3)
4. [JavaScript](#javascript)
5. [Java](#java)
6. [C# و .NET](#c-و-net)
7. [جدول مقایسه](#جدول-مقایسه)
8. [ارتباط با فایل و API](#ارتباط-با-فایل-و-api)
9. [خطاهای رایج](#خطاهای-رایج)
10. [تمرین](#تمرین)
11. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

- تفاوت Code Point، UTF-16 Code Unit و Grapheme را در عمل ببینید.
- بدانید چرا `😀` در سیستم‌های UTF-16 دو واحد است (Surrogate Pair).
- API درست پیمایش را در هر زبان انتخاب کنید.
- `str` / `bytes` (یا معادل) را هنگام I/O قاطی نکنید.

## سه لایهٔ «طول» که باید جدا شوند

| لایه | چه می‌شمارد | مثال تقریبی برای `😀` |
|------|-------------|------------------------|
| UTF-16 Code Unit | واحد ۱۶بیتی داخلی بسیاری از زبان‌ها | ۲ |
| Code Point | شمارهٔ یونیکد `U+1F600` | ۱ |
| Grapheme Cluster | آنچه کاربر یک «حرف» می‌بیند | ۱ (گاهی چند Code Point برای یک خوشه) |

`len` بدون گفتن لایه بی‌معناست. فصل ۱۰ لایهٔ Grapheme را عمیق می‌کند؛ اینجا تمرکز روی مدل زبان‌هاست.

## Python 3

در Python 3:

- `str` دنباله‌ای از Unicode Code Pointهاست (از دید برنامه‌نویس؛ پیاده‌سازی داخلی ممکن است فشرده باشد).
- `bytes` دنبالهٔ بایت خام است و Encoding جدا دارد.

```python
s = "سلام"
print(len(s))          # 4 — چهار Code Point
print(list(s))         # ['س', 'ل', 'ا', 'م']

e = "😀"
print(len(e))          # 1
print(hex(ord(e)))     # 0x1f600
print(e.encode("utf-8"))  # b'\xf0\x9f\x98\x80' — چهار بایت
print(len(e.encode("utf-8")))  # 4
```

پیمایش:

```python
for ch in "😀سلام":
    print(ch, hex(ord(ch)))
```

تبدیل به بایت فقط با Encoding صریح:

```python
data = "سلام".encode("utf-8")
text = data.decode("utf-8")
```

هرگز `str` را جای `bytes` به سوکت ندهید مگر کتابخانه خودش encode کند — و Charset قرارداد API را بخوانید.

## JavaScript

رشته در JavaScript از نظر تاریخی دنبالهٔ UTF-16 Code Unit است. Code Pointهای خارج از BMP نیاز به Surrogate Pair دارند؛ بنابراین:

```javascript
const e = "😀";
console.log(e.length);           // 2 — دو Code Unit
console.log(e.charCodeAt(0).toString(16)); // d83d — high surrogate
console.log(e.charCodeAt(1).toString(16)); // de00 — low surrogate
console.log(e.codePointAt(0).toString(16)); // 1f600 — یک Code Point
```

پیمایش اشتباه در برابر درست:

```javascript
// اشتباه برای Emoji: نصف‌کردن Surrogate
for (let i = 0; i < e.length; i++) {
  console.log(e[i]); // ممکن است نیمه‌نویسه‌های یتیم ببینید
}

// بهتر: for...of روی Code Pointها پیمایش می‌کند
for (const ch of e) {
  console.log(ch, ch.codePointAt(0).toString(16));
}

// یا
const chars = [...e]; // ["😀"]
console.log(chars.length); // 1
```

`charAt` / ایندکس براکتی روی Code Unit کار می‌کنند؛ برای برش امن متن کاربر معمولاً به کتابخانهٔ Grapheme یا حداقل `codePointAt` نیاز دارید.

## Java

`String` در Java دنبالهٔ `char` است و هر `char` یک UTF-16 Code Unit. شمارش Code Point جداست:

```java
String e = "😀";
System.out.println(e.length());              // 2
System.out.println(e.codePointCount(0, e.length())); // 1
System.out.println(Integer.toHexString(e.codePointAt(0))); // 1f600
```

پیمایش Code Point:

```java
String s = "😀سلام";
for (int i = 0; i < s.length(); ) {
    int cp = s.codePointAt(i);
    System.out.println(Integer.toHexString(cp));
    i += Character.charCount(cp);
}
```

خواندن فایل را با `StandardCharsets.UTF_8` صریح کنید؛ `InputStreamReader` بدون Charset به Encoding پیش‌فرض پلتفرم وابسته است.

## C# و .NET

در .NET نیز `string` دنبالهٔ `char` با UTF-16 است:

```csharp
var e = "😀";
Console.WriteLine(e.Length);                 // 2
Console.WriteLine(e[0]);                     // high surrogate به‌صورت char
Console.WriteLine(char.ConvertToUtf32(e, 0).ToString("X")); // 1F600
```

ابزارهای سطح بالاتر:

| نوع | نقش |
|-----|-----|
| `char` | یک UTF-16 Code Unit |
| `Rune` | یک Unicode Code Point |
| `StringInfo` / Text Elements | نزدیک به عنصر متنی (برای بسیاری سناریوها؛ جزئیات Grapheme در فصل ۱۰) |

```csharp
using System.Globalization;
using System.Text;

foreach (var rune in "😀سلام".EnumerateRunes())
{
    Console.WriteLine($"{rune} U+{rune.Value:X4}");
}

var te = StringInfo.GetTextElementEnumerator("👨‍💻");
while (te.MoveNext())
{
    Console.WriteLine(te.GetTextElement());
}
```

فایل و شبکه:

```csharp
File.WriteAllText("a.txt", "سلام", new UTF8Encoding(encoderShouldEmitUTF8Identifier: false));
var bytes = Encoding.UTF8.GetBytes("سلام");
var text = Encoding.UTF8.GetString(bytes);
```

## جدول مقایسه

| موضوع | Python 3 | JavaScript | Java | C# / .NET |
|-------|----------|------------|------|-----------|
| نوع رشته | `str` ≈ Code Point | UTF-16 Code Unit | UTF-16 `char` | UTF-16 `char` |
| بایت جدا | `bytes` | `Uint8Array` / `Buffer` | `byte[]` | `byte[]` |
| `len`/`Length` برای 😀 | ۱ | ۲ | ۲ | ۲ |
| Code Point API | `ord` / iterate | `codePointAt`, `for...of` | `codePointAt`, `codePointCount` | `Rune`, `ConvertToUtf32` |
| Surrogate | معمولاً از برنامه‌نویس پنهان | باید مراقب باشید | باید مراقب باشید | باید مراقب باشید |
| I/O Encoding | آرگومان `encoding=` | صریح در Buffer/TextDecoder | `Charset` | `Encoding` |

## ارتباط با فایل و API

قواعد مشترک فارغ از زبان:

1. داخل حافظه با مدل رشتهٔ زبان کار کنید؛ روی سیم/دیسک Encoding نام ببرید (معمولاً UTF-8).
2. JSON مدرن متن Unicode است؛ لایهٔ انتقال اغلب UTF-8. دوبار encode نکنید ([فصل ۷](07-mojibake-detection-and-file-conversion.md)).
3. محدودیت طول در پروتکل را بپرسید: بایت است یا Code Unit یا «کاراکتر» مبهم؟
4. برش رشته برای UI با `substring(0, n)` روی UTF-16 می‌تواند Surrogate را نصف کند یا Grapheme را بشکند — برای متن کاربر به فصل ۱۰ رجوع کنید.
5. مقایسهٔ امنیتی یا یکتایی ممکن است به Normalization نیاز داشته باشد ([فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md)).

## خطاهای رایج

- فرض اینکه `length === تعداد حرف دیده‌شده`.
- حلقه روی ایندکس `char` در JS/Java/C# برای Emoji.
- قاطی کردن `str` و `bytes` در Python هنگام hashlib یا شبکه.
- encode با UTF-8 و decode با Encoding پیش‌فرض سیستم.
- ذخیرهٔ نصف Surrogate Pair پس از `substring` ناشیانه.

## تمرین

1. در Python، JavaScript و در صورت دسترسی یک زبان JVM یا .NET، `len`/`length` را برای `"سلام"`، `"😀"` و `"👨‍💻"` چاپ کنید و جدول شخصی بسازید.
2. در JavaScript تفاوت `charCodeAt` و `codePointAt` را برای یک Emoji نشان دهید.
3. یک تابع بنویسید که رشته را به‌صورت لیست Code Point (hex) برگرداند؛ در JS با `for...of` و در Python با `ord`.
4. فایلی را با UTF-8 بنویسید و با Encoding غلط بخوانید تا Mojibake بسازید؛ سپس با Encoding درست تعمیر کنید.

## جمع‌بندی

مدل رشتهٔ زبان‌ها یکسان نیست: Python بیشتر با Code Point راحت است؛ JS و Java و .NET با UTF-16 Code Unit و Surrogate Pair. قبل از بحث دربارهٔ `len`، واحد را نام ببرید. برای آنچه کاربر یک نویسه می‌بیند، Grapheme را در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) ادامه دهید؛ برای یکسان‌سازی شکل ذخیره به [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md) بروید.

**قبلی:** [فصل ۷ — Mojibake، تشخیص Encoding اشتباه و تبدیل فایل](07-mojibake-detection-and-file-conversion.md)

**بعدی:** [فصل ۹ — Normalization: NFC، NFD، NFKC، NFKD](09-normalization-nfc-nfd-nfkc-nfkd.md)
