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

# UTF-16، UTF-32 و BOM

این فصل Encodingهای **UTF-16** و **UTF-32**، مفهوم Code Unit، Surrogate Pair برای نویسه‌های بالای `U+FFFF`، نقش BOM، و Endianness را پوشش می‌دهد. هدف این است که بفهمید چرا Windows و برخی موتورهای JavaScript داخلی با UTF-16 زنده‌اند، و چرا برای فایل و شبکه معمولاً باید UTF-8 را ترجیح دهید.

**پیش‌نیاز فصل:** [فصل ۲](02-what-is-unicode-characters-and-code-points.md) و [فصل ۳](03-utf-8-encoding.md).

**خروجی پایان فصل:** می‌توانید Surrogate Pair را برای یک Emoji حساب کنید، BOMهای رایج را از روی Hex بشناسید، تفاوت UTF-16LE/BE و UTF-32 را بگویید، و دام‌های تبدیل را فهرست کنید.

---

**قبلی:** [UTF-8: Encoding غالب دنیای امروز](03-utf-8-encoding.md) | **بعدی:** [ابزارهای روزمره: ویرایشگر، CLI و مرورگر](05-everyday-tools-editors-cli-and-browsers.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Code Unit در برابر Code Point](#۲-code-unit-در-برابر-code-point)
3. [UTF-16 و Surrogate Pair](#۳-utf-16-و-surrogate-pair)
4. [مثال دستی: Emoji با Surrogate](#۴-مثال-دستی-emoji-با-surrogate)
5. [UTF-32](#۵-utf-32)
6. [BOM چیست؟](#۶-bom-چیست)
7. [Endianness: LE و BE](#۷-endianness-le-و-be)
8. [کجا UTF-16 دیده می‌شود؟](#۸-کجا-utf-16-دیده-میشود)
9. [کی UTF-8 را ترجیح دهیم؟](#۹-کی-utf-8-را-ترجیح-دهیم)
10. [دام‌های تبدیل و Interop](#۱۰-دامهای-تبدیل-و-interop)
11. [مثال‌های عملی](#۱۱-مثالهای-عملی)
12. [خطاهای رایج](#۱۲-خطاهای-رایج)
13. [تمرین](#۱۳-تمرین)
14. [جمع‌بندی](#۱۴-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- Code Unit را از Code Point جدا کنید؛
- محدودهٔ Surrogateهای بالا و پایین را بشناسید و یک Astral را Pair کنید؛
- UTF-32 را به‌عنوان عرض ثابت ۴ بایتی توضیح دهید؛
- `EF BB BF`، `FE FF` و `FF FE` را نام ببرید؛
- بگویید چرا `length` در JavaScript برای Emoji گاهی ۲ است؛
- تصمیم بگیرید برای فایل جدید UTF-8 بهتر است یا UTF-16.

## ۲. Code Unit در برابر Code Point

| مفهوم | تعریف | در UTF-8 | در UTF-16 | در UTF-32 |
|---|---|---|---|---|
| Code Point | شمارهٔ یونیکد نویسه | منطقی یکسان | منطقی یکسان | منطقی یکسان |
| Code Unit | واحد ذخیره در Encoding | ۱ Byte | ۱۶ Bit | ۳۲ Bit |

یک Code Point:

- در UTF-8 → ۱ تا ۴ Code Unit بایتی؛
- در UTF-16 → ۱ یا ۲ Code Unit شانزده‌بیتی؛
- در UTF-32 → همیشه ۱ Code Unit سی‌و‌دوبیتی.

بسیاری از باگ‌های `length` از شمردن Code Unit به‌جای Code Point (یا Grapheme) می‌آیند ([فصل ۸](08-strings-in-programming-languages.md) و [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md)).

## ۳. UTF-16 و Surrogate Pair

**UTF-16** هر Code Point داخل BMP (`U+0000`–`U+FFFF` به‌جز Surrogateها) را با **یک** Code Unit ۱۶بیتی ذخیره می‌کند.

برای Code Pointهای `U+10000`–`U+10FFFF` از **Surrogate Pair** استفاده می‌شود: دو Code Unit پشت‌سرهم.

محدوده‌ها:

| نام | محدوده | نقش |
|---|---|---|
| High Surrogate (Lead) | `U+D800`–`U+DBFF` | نیمهٔ اول Pair |
| Low Surrogate (Trail) | `U+DC00`–`U+DFFF` | نیمهٔ دوم Pair |

خود این مقادیر **نویسهٔ مستقل معتبر** نیستند؛ فقط قطعات Encodingاند. Encode کردن یک Surrogate تنها به‌صورت UTF-8 هم غیرمجاز است ([فصل ۳](03-utf-8-encoding.md)).

الگوریتم خلاصه از Code Point `U` (که `U ≥ 0x10000`):

```text
u' = U - 0x10000          # ۲۰ بیت باقی می‌ماند
high = 0xD800 + (u' >> 10)
low  = 0xDC00 + (u' & 0x3FF)
```

معکوس:

```text
U = 0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00)
```

## ۴. مثال دستی: Emoji با Surrogate

😀 = `U+1F600`

```text
U = 0x1F600
u' = 0x1F600 - 0x10000 = 0x0F600

high = 0xD800 + (0x0F600 >> 10) = 0xD800 + 0x3D = 0xD83D
low  = 0xDC00 + (0x0F600 & 0x3FF) = 0xDC00 + 0x200 = 0xDE00
```

پس در UTF-16 (صرف‌نظر از Endian):

```text
Code Units: D83D DE00
```

در UTF-16LE روی دیسک (بدون BOM):

```text
3D D8 00 DE
```

در UTF-8 همان نویسه `F0 9F 98 80` بود — هیچ Surrogateی در UTF-8 ظاهر نمی‌شود.

تأیید Python:

```python
print("😀".encode("utf-16-le").hex())  # 3dd800de
print("😀".encode("utf-8").hex())     # f09f9880
```

حرف «س» (`U+0633`) داخل BMP است → یک Unit:

```python
print("س".encode("utf-16-le").hex())  # 3306
```

## ۵. UTF-32

**UTF-32** هر Code Point را در یک واحد ۳۲بیتی می‌گذارد. Surrogate Pair ندارد؛ دسترسی با Index به Code Point ساده‌تر است.

هزینه:

- برای متن انگلیسی ۴ برابر UTF-8 حجم می‌گیرد؛
- برای فارسی BMP هم معمولاً ۲ برابر UTF-8 (۴ بایت در برابر ۲)؛
- در تبادل شبکه و فایل‌های متنی روزمره نادر است.

کاربرد مفهومی: الگوریتم‌های داخلی، برخی پردازش‌های علمی، یا وقتی سادگی Index از حافظه مهم‌تر است. حتی آنجا هم اغلب از ساختارهای Library (مثل ICU — [فصل ۱۶](16-icu-algorithms-internals-and-performance.md)) استفاده می‌شود نه فایل خام UTF-32 برای کاربران نهایی.

## ۶. BOM چیست؟

**BOM** (Byte Order Mark) نویسهٔ `U+FEFF` است که در ابتدای جریان به‌عنوان امضای ترتیب بایت یا occasionally امضای UTF-8 گذاشته می‌شود.

| Encoding تقریبی | بایت‌های ابتدای فایل | معنی رایج |
|---|---|---|
| UTF-8 با BOM | `EF BB BF` | «این UTF-8 است» (ترتیب بایت مطرح نیست) |
| UTF-16BE | `FE FF` | Big Endian |
| UTF-16LE | `FF FE` | Little Endian |
| UTF-32BE | `00 00 FE FF` | Big Endian ۳۲بیتی |
| UTF-32LE | `FF FE 00 00` | Little Endian ۳۲بیتی |

نکات عملی:

- در وب و بسیاری ابزارهای Unix، **UTF-8 بدون BOM** ترجیح داده می‌شود؛
- برخی محیط‌های Windows (مثلاً Notepad قدیمی) UTF-8 را با BOM می‌نویسند؛
- اگر BOM را به‌عنوان بخشی از «متن منطقی» بخوانید، ممکن است کاراکتر نامرئی اول رشته در مقایسه، Hash یا Header خراب کند؛
- `U+FEFF` اگر وسط متن بیاید معنای Zero Width No-Break Space / رفتار خاص دارد؛ بهتر است فقط به‌عنوان BOM ابتدای جریان مصرف شود.

## ۷. Endianness: LE و BE

**Endianness** ترتیب ذخیره‌سازی بایت‌های یک واحد چندبایتی است.

برای Code Unit‏ `0x0633` در UTF-16:

| گونه | بایت‌ها روی دیسک |
|---|---|
| UTF-16BE | `06 33` |
| UTF-16LE | `33 06` |

ویندوز دسکتاپ معمولاً Little Endian است؛ بنابراین فایل‌های UTF-16 بومی ویندوز اغلب **UTF-16LE**اند.

UTF-8 دنبالهٔ بایت تعریف‌شده دارد و «UTF-8LE» به‌معنای استاندارد نداریم. همین سادگی یکی از دلایل برتری UTF-8 برای تبادل است.

اگر BOM نباشد، تشخیص UTF-16LE از BE نیاز به Heuristic یا Metadata خارجی دارد — منبع خطا.

## ۸. کجا UTF-16 دیده می‌شود؟

موارد رایج:

1. **Windows API تاریخی:** بسیاری توابع `wchar_t` / UTF-16LE؛
2. **Java و .NET:** مدل رشتهٔ داخلی مبتنی بر UTF-16 Code Unit (با جزئیات نسخه‌ای)؛
3. **JavaScript:** از نظر مشخصات، رشته دنبالهٔ UTF-16 Code Unit است؛ بنابراین:

```javascript
console.log("س".length);   // 1
console.log("😀".length);  // 2  ← Surrogate Pair
console.log([..."😀"].length); // 1 با iterator مبتنی بر Code Point
```

4. **برخی پایگاه‌داده‌ها و پروتکل‌های قدیمی** با `NVARCHAR` یا UCS-2 تاریخی (UCS-2 فقط BMP؛ بدون astral درست).

دانستن این‌ها برای Debugging طول رشته، Slice کردن Emoji، و تبدیل به بایت شبکه ضروری است.

## ۹. کی UTF-8 را ترجیح دهیم؟

پیش‌فرض پیشنهادی این مجموعه:

| سناریو | انتخاب |
|---|---|
| فایل متنی جدید، JSON، HTML، سورس کد | UTF-8 بدون BOM |
| API و پروتکل‌های وب | UTF-8 |
| لاگ و CLI روی Linux/macOS | UTF-8 |
| اجبار Windows API بومی | UTF-16LE در مرز API؛ در مرز فایل/شبکه ترجیحاً UTF-8 |
| نیاز به Index ثابت Code Point در حافظهٔ خیلی خاص | شاید UTF-32 داخلی — نه لزوماً روی دیسک |

جمع‌بندی تصمیم:

- **تبادل و ذخیره:** UTF-8؛
- **مرز سیستم‌عامل ویندوز:** ممکن است UTF-16 لازم شود؛ تبدیل را صریح و یک‌جا انجام دهید؛
- **داخل موتور زبان:** هرچه Runtime گفت؛ اما در Serialization دوباره UTF-8.

## ۱۰. دام‌های تبدیل و Interop

1. **بریدن رشته روی Code Unit:** `s.slice(0,1)` روی Emoji ممکن است نصف Surrogate بدهد → رشتهٔ نامعتبر.
2. **فرض UCS-2:** سیستم قدیمی astral را پشتیبانی نمی‌کند و `?` یا دو نویسهٔ خراب می‌سازد.
3. **BOM ناخواسته در CSV/JSON:** اولین کلید یا هدر با کاراکتر نامرئی خراب می‌شود.
4. **Double Encoding:** متن UTF-8 را دوباره به‌عنوان Latin-1 بخوانند و دوباره UTF-8 کنند ([فصل ۷](07-mojibake-detection-and-file-conversion.md)).
5. **مقایسهٔ باینری فایل UTF-8 با/بدون BOM:** محتوا از نظر کاربر یکی است؛ Hash فرق می‌کند.
6. **نوشتن UTF-16 بدون اعلام Encoding:** گیرنده حدس می‌زند و گاهی UTF-8 می‌خواند → آشغال کامل.
7. **ترکیب CRLF و BOM و Code Page** در فایل‌های میراثی ویندوز: قبل از تبدیل، Backup و نمونهٔ Hex بگیرید.

## ۱۱. مثال‌های عملی

### ۱۱.۱ Python: گونه‌های مختلف

```python
s = "س😀"
print(s.encode("utf-8").hex())
print(s.encode("utf-16-le").hex())
print(s.encode("utf-16-be").hex())
print(s.encode("utf-32-le").hex())
```

### ۱۱.۲ تشخیص BOM

```python
def sniff_bom(data: bytes) -> str:
    if data.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    if data.startswith(b"\xff\xfe\x00\x00"):
        return "utf-32-le"
    if data.startswith(b"\x00\x00\xfe\xff"):
        return "utf-32-be"
    if data.startswith(b"\xff\xfe"):
        return "utf-16-le"
    if data.startswith(b"\xfe\xff"):
        return "utf-16-be"
    return "unknown/no-bom"

print(sniff_bom(b"\xff\xfe\x33\x06"))
```

در Python، `utf-8-sig` هنگام خواندن BOM را مصرف می‌کند و هنگام نوشتن می‌تواند BOM بگذارد — آگاهانه انتخاب کنید.

### ۱۱.۳ PowerShell

```powershell
[System.IO.File]::WriteAllText(
  "$env:TEMP\u16.txt",
  "سلام",
  [System.Text.Encoding]::Unicode)  # UTF-16LE معمولاً با BOM
Format-Hex -Path "$env:TEMP\u16.txt" | Select-Object -First 3
```

### ۱۱.۴ جلوگیری از نصف‌کردن Emoji در JS

```javascript
const s = "A😀B";
console.log(Array.from(s).slice(0, 2).join("")); // A😀
// نه: s.slice(0, 2) که ممکن است Surrogate را بشکند
```

## ۱۲. خطاهای رایج

1. **«UTF-16 یعنی ۲ بایت برای هر حرف دنیا»:** فقط برای BMP؛ astral چهار بایت (دو Unit) است.
2. **«BOM برای UTF-8 اجباری است»:** نیست؛ اغلب نامطلوب است.
3. **یکی‌گرفتن `FF FE` با محتوای متن:** امضای Encoding است نه حروف فارسی.
4. **ذخیرهٔ High Surrogate بدون Low:** دادهٔ نامعتبر.
5. **اندازه‌گیری طول با `.length` و انتظار تعداد حرف دیده‌شده:** در JS برای Emoji شکست می‌خورد.
6. **تبدیل کور UTF-16 فایل ویندوز به UTF-8 بدون تأیید Hex:** اگر قبلاً UTF-8 بوده، Double encoding می‌سازید.

## ۱۳. تمرین

1. برای `U+1F4A9` Surrogate Pair را حساب کنید و با Python `encode('utf-16-be')` چک کنید.
2. سه فایل فرضی با شروع `EF BB BF`، `FF FE` و بدون BOM را از نظر Encoding محتمل برچسب بزنید.
3. توضیح دهید چرا `"😀".length` در JavaScript برابر ۲ است ولی در Python 3 برابر ۱.
4. سناریو: API باید JSON به کلاینت لینوکس بدهد؛ سرور داخلی .NET است. Encoding روی سیم را چه می‌گذارید و کجا تبدیل می‌کنید؟
5. یک چک‌لیست سه‌آیتمی برای Review کردن PRای که فایل UTF-16 را UTF-8 می‌کند بنویسید.

## ۱۴. جمع‌بندی

- UTF-16 با Code Unitهای ۱۶بیتی کار می‌کند؛ astralها Surrogate Pair می‌خواهند.
- UTF-32 عرض ثابت و پرحجم است؛ برای تبادل روزمره مناسب نیست.
- BOM ترتیب بایت یا امضای UTF-8 را اعلام می‌کند: `FE FF`، `FF FE`، `EF BB BF`.
- Windows/JS اغلب با مدل UTF-16 زنده‌اند؛ فایل و شبکه را ترجیحاً UTF-8 نگه دارید.
- بریدن رشته، BOM ناخواسته و اعلام‌نکردن Encoding دام‌های اصلی Interopاند.

گام بعد: کار روزمره با ویرایشگر، CLI و مرورگر در [فصل ۵](05-everyday-tools-editors-cli-and-browsers.md).
