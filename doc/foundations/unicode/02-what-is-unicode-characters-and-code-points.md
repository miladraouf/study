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

# Unicode چیست: Character، Code Point و Plane

این فصل تعریف دقیق **Unicode** را می‌سازد: استانداردی برای هویت نویسه‌ها و شمارهٔ یکتا، نه فونت و نه Encoding ذخیره‌سازی. پس از این فصل باید بتوانید `U+0633` را بخوانید، Character را از Glyph جدا کنید، و بگویید Emoji چرا اغلب خارج از BMP است.

**پیش‌نیاز فصل:** [فصل ۱](01-prerequisites-bytes-ascii-and-code-pages.md) — Bit، Byte، ASCII و مشکل Code Page.

**خروجی پایان فصل:** می‌توانید Unicode را از UTF-8 تمیز کنید، یک Code Point را با نماد `U+XXXX` بنویسید، Plane و Block را در سطح مفهومی توضیح دهید، و چند نویسهٔ فارسی و یک Emoji را در جداول جستجو کنید.

---

**قبلی:** [پیش‌نیازها: بایت، ASCII و Code Page](01-prerequisites-bytes-ascii-and-code-pages.md) | **بعدی:** [UTF-8: Encoding غالب دنیای امروز](03-utf-8-encoding.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Unicode چیست و چیست نیست](#۲-unicode-چیست-و-چیست-نیست)
3. [Character در برابر Code Point در برابر Glyph](#۳-character-در-برابر-code-point-در-برابر-glyph)
4. [نماد U+XXXX](#۴-نماد-uxxxx)
5. [Planeها: BMP و Astral](#۵-planeها-bmp-و-astral)
6. [Blockها در یک نگاه](#۶-blockها-در-یک-نگاه)
7. [Assigned، Reserved و Private Use](#۷-assigned-reserved-و-private-use)
8. [چگونه نویسه را Lookup کنیم](#۸-چگونه-نویسه-را-lookup-کنیم)
9. [مثال‌های فارسی و Emoji](#۹-مثالهای-فارسی-و-emoji)
10. [خطاهای رایج](#۱۰-خطاهای-رایج)
11. [تمرین](#۱۱-تمرین)
12. [جمع‌بندی](#۱۲-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- یک تعریف دقیق از Unicode بدهید که شامل «فونت» یا «UTF-8» نباشد؛
- تفاوت Character (نویسه)، Code Point (نقطهٔ کد) و Glyph (شکل دیده‌شده) را با مثال نشان دهید؛
- نماد `U+0633` و `U+1F600` را تفسیر کنید؛
- BMP را از Supplementary Plane جدا کنید و بگویید Surrogate Pair چرا در UTF-16 لازم می‌شود ([فصل ۴](04-utf-16-utf-32-and-bom.md))؛
- وضعیت Assigned در برابر Reserved و Private Use را توضیح دهید؛
- با ابزار ساده، Code Point یک نویسهٔ فارسی را پیدا کنید.

## ۲. Unicode چیست و چیست نیست

**Unicode** استانداردی بین‌المللی است که:

1. مجموعهٔ نویسه‌های نوشتاری و نمادها را فهرست و هویت می‌دهد؛
2. به هر نویسهٔ پذیرفته‌شده یک **Code Point** یکتا اختصاص می‌دهد؛
3. خواص (Properties) مثل «حرف است؟»، «رقم است؟»، جهت BiDi، و قواعد Normalization را تعریف می‌کند.

### Unicode نیست

| سوءتفاهم | واقعیت |
|---|---|
| Unicode یک فونت است | فونت Glyph می‌کشد؛ Unicode هویت نویسه را تعریف می‌کند |
| Unicode همان UTF-8 است | UTF-8 یک Encoding برای ذخیره/انتقال Code Point است ([فصل ۳](03-utf-8-encoding.md)) |
| Unicode «زبان برنامه‌نویسی متن» است | استاندارد داده و الگوریتم است؛ زبان‌ها فقط پیاده‌سازی می‌کنند |
| نصب Unicode یعنی همهٔ زبان‌ها نمایش داده می‌شوند | نمایش به Font + Shaping + BiDi هم وابسته است ([فصل ۶](06-persian-arabic-rtl-shaping-and-joining.md)) |

جملهٔ کلیدی مجموعه را تکرار کنید:

> Unicode می‌گوید «کدام نویسه»؛ Encoding می‌گوید «کدام بایت‌ها».

## ۳. Character در برابر Code Point در برابر Glyph

این سه واژه را قاطی نکنید:

| مفهوم | معنی | مثال |
|---|---|---|
| Character (نویسه) | واحد انتزاعی نوشتار در استاندارد | حرف «س» |
| Code Point (نقطهٔ کد) | شمارهٔ صحیح یکتا برای آن واحد | `U+0633` = ۱۵۸۷ |
| Glyph (شکل دیده‌شده) | تصویر رسم‌شده توسط فونت/موتور رندر | شکل «س» در یک فونت خاص؛ یا شکل متصل وسط کلمه |

نکات ظریف:

- یک Character معمولاً یک Code Point دارد؛ اما آنچه کاربر «یک حرف» می‌بیند گاهی چند Code Point است (Combining Mark — [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md)).
- یک Code Point می‌تواند در فونت‌های مختلف Glyphهای متفاوت داشته باشد.
- در فارسی/عربی، شکل Glyph بسته به اتصال به همسایه‌ها عوض می‌شود؛ Code Point همان می‌ماند. این Shaping است، نه تغییر Encoding.

مدل فشرده:

```text
کاربر می‌بیند:     Glyph / Grapheme
استاندارد می‌گوید: Character ↔ Code Point
دیسک ذخیره می‌کند: Byteها پس از Encoding
```

## ۴. نماد U+XXXX

قرارداد نوشتن Code Point چنین است:

```text
U+0633
│ └── رقم‌های شانزده‌شانزدهی (حداقل ۴ رقم رایج برای BMP)
└──── پیشوند ثابت Unicode
```

قواعد خواندن:

- `U+0041` = حرف لاتین `A` (همان ASCII ۶۵)؛
- `U+0633` = حرف عربی/فارسی «س»؛
- `U+1F600` = 😀 (Grinning Face) — بیش از چهار رقم Hex چون خارج از BMP است.

محدودهٔ نظری فعلی Unicode تا `U+10FFFF` است (۱٬۱۱۴٬۱۱۲ مقدار ممکن). همهٔ این خانه‌ها «حرف واقعی» نیستند؛ بسیاری Reservedاند یا برای سازوکارهای فنی‌اند.

در Python:

```python
print(ord("س"))           # 1587
print(hex(ord("س")))      # 0x633
print(f"U+{ord('س'):04X}")  # U+0633
print(chr(0x0633))        # س
```

در PowerShell:

```powershell
[int][char]'س'                    # برای BMP
'U+{0:X4}' -f [int][char]'س'
```

برای نویسه‌های خارج از BMP در .NET/PowerShell باید با Surrogate یا APIهای رشتهٔ مدرن کار کنید؛ جزئیات UTF-16 در [فصل ۴](04-utf-16-utf-32-and-bom.md).

## ۵. Planeها: BMP و Astral

فضای Code Point به **Plane**های ۶۵۵۳۶تایی تقسیم می‌شود:

| Plane | محدوده | نام رایج | محتوا (نمونه) |
|---|---|---|---|
| 0 | `U+0000`–`U+FFFF` | BMP (Basic Multilingual Plane) | لاتین، عربی، فارسی، بیشتر زبان‌های رایج |
| 1 | `U+10000`–`U+1FFFF` | SMP | بسیاری از Emoji، خط‌های تاریخی |
| 2 | `U+20000`–`U+2FFFF` | SIP | گسترش‌های CJK |
| … | … | … | … |
| 16 | `U+100000`–`U+10FFFF` | SSP و … | عمدتاً Private Use سطح بالا |

نویسه‌های **خارج از BMP** را گاهی Astral یا Supplementary می‌نامند.

چرا مهم است؟

- در **UTF-8** تفاوت فقط تعداد بایت است (۳ یا ۴ بایت برای بسیاری از Astralها)؛
- در **UTF-16** نویسه‌های > `U+FFFF` با **Surrogate Pair** دو Code Unit می‌شوند ([فصل ۴](04-utf-16-utf-32-and-bom.md))؛
- در زبان‌هایی که «طول رشته» را با Code Unit شمارش می‌کنند، یک Emoji ممکن است `length === 2` بدهد.

## ۶. Blockها در یک نگاه

**Block** بازه‌ای نام‌گذاری‌شده از Code Pointهاست؛ برای سازمان‌دهی مستندات و فونت‌ها مفید است، نه برای منطق برنامه به‌تنهایی.

نمونه‌های مرتبط با این مجموعه:

| Block | محدوده تقریبی | محتوا |
|---|---|---|
| Basic Latin | `U+0000`–`U+007F` | معادل ASCII |
| Arabic | `U+0600`–`U+06FF` | حروف عربی پایه؛ شامل بسیاری حروف فارسی رایج |
| Arabic Presentation Forms | بازه‌های جدا | اشکال نمایشی — معمولاً نباید دستی تایپ شوند |
| Emoticons / سایر Emoji | مثلاً حول `U+1F600` | چهره‌ها و نمادها |
| Private Use Area | مثلاً `U+E000`–`U+F8FF` | استفادهٔ خصوصی توافقی |

حروف فارسی رایج اغلب در Block عربی پایه قرار دارند (مثلاً «س» در `U+0633`). برخی نویسه‌های خاص فارسی/عربی در گسترش‌های دیگرند؛ برای کار روزمره Lookup دقیق بهتر از حفظ جدول کامل است.

## ۷. Assigned، Reserved و Private Use

هر Code Point از نظر وضعیت تقريباً یکی از این‌هاست:

| وضعیت | معنی | پیامد عملی |
|---|---|---|
| Assigned | به یک نویسهٔ استاندارد اختصاص یافته | در متن عادی مجاز و معنادار |
| Reserved / Unassigned | هنوز اختصاص نیافته یا برای آینده نگه داشته شده | نباید فرض کنید «حرف بی‌نام» است؛ Validator سخت‌گیر ممکن است رد کند |
| Private Use | برای توافق خصوصی بین سیستم‌ها | بدون توافق قبلی بین فرستند و گیرنده بی‌معناست |
| Surrogate | `U+D800`–`U+DFFF` | Code Point مستقل معتبر برای نویسه نیستند؛ قطعات UTF-16اند |
| Noncharacter | مقادیر خاص رزرو‌شده | معمولاً نباید در متن باز رد و بدل شوند |

برای امنیت ورودی، «یونیکد بودن بایت‌ها» کافی نیست؛ باید از Surrogate تنها، Noncharacter و گاهی Private Use هم سیاست داشته باشید ([فصل ۱۴](14-security-homoglyphs-idn-and-overlong.md)).

## ۸. چگونه نویسه را Lookup کنیم

روش‌های عملی:

1. **Python `unicodedata`:**

```python
import unicodedata
ch = "س"
print(f"U+{ord(ch):04X}", unicodedata.name(ch))
# U+0633 ARABIC LETTER SEEN
```

2. **سایت‌ها و جداول رسمی:** Unicode Code Charts و ابزارهای آنلاین Lookup (نام نویسه، Block، Properties).

3. **ویرایشگر:** در VS Code / Cursor می‌توان Code Point را با افزونه یا فرمان‌های مرتبط دید؛ Encoding فایل را با Encoding فایل قاطی نکنید.

4. **مرورگر:** در کنسول:

```javascript
[..."س"].map(c => "U+" + c.codePointAt(0).toString(16).toUpperCase())
```

هنگام Lookup به این فیلدها توجه کنید:

- Name رسمی (انگلیسی استاندارد)؛
- Code Point؛
- Block و Script؛
- General Category (حرف، علامت، کنترل، …)؛
- Bidirectional Class (برای فارسی مهم است — [فصل ۱۳](13-bidi-algorithm-and-control-characters.md)).

## ۹. مثال‌های فارسی و Emoji

### ۹.۱ حرف «س»

| فیلد | مقدار |
|---|---|
| Character | س |
| Code Point | `U+0633` |
| ده‌دهی | ۱۵۸۷ |
| Name | ARABIC LETTER SEEN |
| Plane | BMP |
| UTF-8 (پیش‌نمایش) | `D8 B3` — جزئیات در [فصل ۳](03-utf-8-encoding.md) |

```python
print("س".encode("utf-8").hex())  # d8b3
```

### ۹.۲ چند نویسهٔ فارسی دیگر برای تمرین Lookup

| نویسه | Code Point |
|---|---|
| ا | `U+0627` |
| ب | `U+0628` |
| پ | `U+067E` |
| گ | `U+06AF` |
| ی | `U+06CC` (ی فارسی؛ با ی عربی `U+064A` اشتباه نشود) |

تفاوت `ی` فارسی و عربی نمونهٔ کلاسیک «ظاهر شبیه، هویت متفاوت» است و بعداً در Homoglyph و Normalization مهم می‌شود.

### ۹.۳ Emoji به‌عنوان نمونهٔ غیر-BMP

| فیلد | مقدار |
|---|---|
| Glyph تقریبی | 😀 |
| Code Point | `U+1F600` |
| Plane | SMP (Astral) |
| UTF-8 | ۴ بایت |
| UTF-16 | یک Surrogate Pair (دو Code Unit) |

```python
print(f"U+{ord('😀'):X}")           # U+1F600
print(len("😀"))                    # 1 در Python 3 (Code Point)
print("😀".encode("utf-8").hex())   # f09f9880
```

در JavaScript قدیمی‌تر، `"😀".length` ممکن است `2` باشد چون UTF-16 Code Unit می‌شمارد — پلی به [فصل ۴](04-utf-16-utf-32-and-bom.md) و [فصل ۸](08-strings-in-programming-languages.md).

### ۹.۴ آنچه هنوز Glyph یک‌به‌یک نیست

کلمهٔ «سلام» چهار Code Point دارد؛ اما در نمایش متصل، Glyphهای میانی شکل عوض می‌کنند. همچنین یک Emoji پرچم یا خانواده ممکن است چند Code Point با ZWJ باشد ([فصل ۱۲](12-emoji-zwj-and-variation-selectors.md)). در این فصل فقط بدانید: **شمردن «چیزی که می‌بینید» ≠ شمردن Code Point.**

## ۱۰. خطاهای رایج

1. **«Unicode همان UTF-8 است»:** یکی استاندارد هویت است، دیگری Encoding.
2. **«Code Point همان بایت است»:** فقط برای ASCII در UTF-8 اتفاقاً یکی می‌شوند.
3. **«اگر Glyph درست است، Code Point درست است»:** Homoglyphها ظاهر شبیه با هویت متفاوت دارند.
4. **استفاده از Presentation Forms عربی به‌جای حروف پایه:** متن را برای جستجو و Normalization خراب می‌کند.
5. **فرض اینکه همهٔ نویسه‌های مفید در BMPاند:** Emoji و بسیاری نمادها Astralاند.
6. **ذخیرهٔ Surrogate به‌عنوان نویسهٔ مستقل:** `U+D800` به‌تنهایی Character معتبر نیست.

## ۱۱. تمرین

1. برای نویسه‌های `A`، `س` و `گ` مقدار `U+XXXX` و نام `unicodedata` را بنویسید.
2. توضیح دهید چرا Unicode فونت نیست؛ یک مثال بیاورید که فونت عوض شود ولی Code Point ثابت بماند.
3. `U+1F600` در کدام Plane است؟ در UTF-16 چند Code Unit می‌خواهد؟ (حدس مستند؛ جزئیات فصل ۴)
4. فرق `U+06CC` و `U+064A` را Lookup کنید و یک سناریوی باگ جستجو بنویسید.
5. جمله‌ای بنویسید که Assigned را از Private Use برای همکار توسعه‌دهنده روشن کند.

## ۱۲. جمع‌بندی

- Unicode استاندارد هویت نویسه و Code Point است؛ فونت و UTF-8 نیست.
- Character ≠ Code Point ≠ Glyph؛ لایه‌ها را جدا نگه دارید.
- نماد `U+XXXX` زبان مشترک مستندات است.
- BMP تا `U+FFFF` است؛ Astralها Encoding و طول رشته را پیچیده‌تر می‌کنند.
- Block فقط سازمان‌دهی است؛ Assigned/Reserved/Private Use وضعیت معنایی دارند.
- Lookup با `unicodedata` و جداول رسمی مهارت پایهٔ عیب‌یابی متن است.

گام بعد: تبدیل Code Point به بایت با الگوهای بیت UTF-8 در [فصل ۳](03-utf-8-encoding.md).
