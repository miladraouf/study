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

# Grapheme Cluster، Combining Mark و طول رشته

کاربر روی صفحه یک «حرف» می‌بیند؛ برنامه‌نویس اغلب Code Point یا Code Unit می‌شمارد. این سه لایه یکی نیستند. این فصل مرز **Grapheme Cluster (خوشهٔ گرافم)** را روشن می‌کند تا برش رشته، مکان‌نما و Truncation (برش نمایشی) برای فارسی و Emoji نشکنند.

**پیش‌نیاز فصل:** [فصل ۹ — Normalization](09-normalization-nfc-nfd-nfkc-nfkd.md) و مفهوم Combining Mark از همان فصل؛ پیشنهاد می‌شود [فصل ۸](08-strings-in-programming-languages.md) را مرور کنید.

**خروجی پایان فصل:** برای یک رشتهٔ دارای اعراب یا Emoji، طول را در سه لایه (Code Unit، Code Point، Grapheme) جدا گزارش می‌دهید و می‌دانید چرا `s[:1]` خطرناک است.

---

**قبلی:** [Normalization](09-normalization-nfc-nfd-nfkc-nfkd.md) | **بعدی:** [حروف بزرگ/کوچک و Collation](11-case-collation-and-locales.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [سه لایهٔ شمارش](#۲-سه-لایهٔ-شمارش)
3. [Combining Mark و متن فارسی](#۳-combining-mark-و-متن-فارسی)
4. [Grapheme Cluster چیست؟](#۴-grapheme-cluster-چیست)
5. [چرا برش رشته می‌شکند؟](#۵-چرا-برش-رشته-می‌شکند)
6. [ابزارها: Python، JavaScript و `\X`](#۶-ابزارها-python-javascript-و-x)
7. [طول برای UI: مکان‌نما و Truncation](#۷-طول-برای-ui-مکاننما-و-truncation)
8. [ZWJ و خوشهٔ چند‌کدپوینتی](#۸-zwj-و-خوشهٔ-چندکدپوینتی)
9. [خطاهای رایج](#۹-خطاهای-رایج)
10. [تمرین](#۱۰-تمرین)
11. [جمع‌بندی](#۱۱-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- Code Unit، Code Point و Grapheme Cluster را از هم تفکیک کنید؛
- توضیح دهید چرا اعراب فارسی یا Skin Tone یک «کاراکتر کاربری» جدا نیست؛
- برای Truncation امن، روی مرز Grapheme برش بزنید؛
- بدانید `Intl.Segmenter` و الگوی `\X` چه نقشی دارند.

## ۲. سه لایهٔ شمارش

| لایه | معنی تقریبی | مثال ابزار |
|------|-------------|------------|
| **Code Unit** | واحد ذخیره‌سازی Encoding در حافظهٔ زبان | در JS قدیمی/UTF-16: `str.length`؛ در Python 3 برای `str` معمولاً Code Point است |
| **Code Point** | شمارهٔ Unicode یک نویسهٔ منطقی استاندارد | `len("😀")` در Python 3 → `1`؛ در JS با Surrogate ممکن است `2` |
| **Grapheme Cluster** | آنچه کاربر معمولاً یک نویسه می‌پندارد (User-Perceived Character) | خوشه طبق UAX #29 |

«طول» بدون نام لایه عدد بی‌معناست. جملهٔ درست: «این رشته ۳ Grapheme، ۵ Code Point و ۸ UTF-16 Code Unit دارد.»

مثال ذهنی:

- `e` + Combining Acute → اغلب **۱** Grapheme، **۲** Code Point؛
- پرچم منطقه‌ای (دو Regional Indicator) → اغلب **۱** Grapheme، **۲** Code Point؛
- خانوادهٔ Emoji با ZWJ → اغلب **۱** Grapheme، چندین Code Point.

## ۳. Combining Mark و متن فارسی

**Combining Mark (علامت ترکیبی)** Code Pointی است که روی حرف پایه می‌نشیند؛ خودش معمولاً عرض مستقل ندارد.

در فارسی و عربی، اعراب و علائم مشابه می‌توانند به حرف بچسبند. مثال آموزشی با فتحه روی «ب»:

```python
base = "ب"
fatha = "\u064e"  # ARABIC FATHA
s = base + fatha
print(s)           # بَ
print(len(s))      # 2  (دو Code Point در Python 3)
print(list(s))     # ['ب', '\u064e']
```

اگر فقط `s[0]` را بردارید، اعراب می‌افتد یا Mark یتیم می‌ماند. Normalization (NFC) گاهی حرف+اعراب را به یک Code Point پیش‌ترکیب تبدیل می‌کند — ولی **همهٔ ترکیبات فارسی پیش‌ترکیب ندارند**؛ بنابراین NFC جایگزین Grapheme Segmentation نیست.

مدل ذهنی:

1. کاربر یک خوشه می‌بیند؛
2. موتور متن ممکن است چند Code Point را یک Glyph کند؛
3. برنامه اگر روی Index خام ببرد، خوشه را نصف می‌کند.

## ۴. Grapheme Cluster چیست؟

**Extended Grapheme Cluster** در UAX #29 مرزهایی تعریف می‌کند که تقریباً با «یک فشار Backspace / یک نویسهٔ دیده‌شده» هم‌خوان است (با استثنا و پیچیدگی برای Emoji).

خواص مهم:

- یک Cluster می‌تواند چند Code Point داشته باشد؛
- Sequenceهای ZWJ، Variation Selector و Skin Tone Modifier معمولاً داخل همان خوشه می‌مانند؛
- قانون‌ها نسخه‌به‌نسخهٔ Unicode به‌روز می‌شوند؛ Library قدیمی ممکن است Emoji جدید را چند خوشه بشمارد.

تفاوت با Glyph: Glyph واحد Rendering فونت است؛ Grapheme واحد استاندارد قطعه‌بندی متن. یک خوشه ممکن است چند Glyph شود و برعکس؛ برای منطق برنامه معمولاً Grapheme مهم‌تر از Glyph است.

## ۵. چرا برش رشته می‌شکند؟

الگوهای خطرناک:

```python
# فرض آموزشی — ممکن است اعراب یا نصف Emoji بسازد
s = "بَ" + "سلام"
print(s[:1])   # فقط «ب» بدون فتحه

emoji = "👨‍👩‍👧‍👦"
print(emoji[:1])  # احتمالاً فقط بخشی از توالی، نه کل خانواده
```

در JavaScript با UTF-16:

```javascript
const grinning = "😀"; // U+1F600 خارج از BMP
grinning.length;       // 2 (دو Surrogate)
grinning.slice(0, 1);  // نصف Surrogate Pair — رشتهٔ نامعتبر/خراب
```

پس:

- `slice`/`[:n]` روی Code Unit یا حتی Code Point برای UI کافی نیست؛
- حذف از انتهای رشته برای محدود کردن طول نمایش باید روی مرز Grapheme باشد؛
- مکان‌نمای ویرایشگر باید بین خوشه‌ها حرکت کند، نه بین Surrogateها.

## ۶. ابزارها: Python، JavaScript و `\X`

### JavaScript: `Intl.Segmenter`

```javascript
const seg = new Intl.Segmenter("fa", { granularity: "grapheme" });
const text = "بَ😀";
const clusters = [...seg.segment(text)].map((x) => x.segment);
console.log(clusters); // ['بَ', '😀'] تقریباً — بسته به موتور
console.log(clusters.length);
```

پشتیبانی را در محیط هدف بررسی کنید؛ برای مرورگرهای خیلی قدیمی Polyfill یا Library لازم است.

### Python

کتابخانهٔ استاندارد به‌صورت مستقیم «iterator خوشه» پایدار و کامل مثل ICU ندارد. گزینه‌ها:

- بستهٔ ثالث مبتنی بر UAX #29 (مثلاً کتابخانه‌های grapheme/segmentation — نام بسته را با نسخهٔ پروژه هماهنگ کنید)؛
- در برخی موتورهای Regex، الگوی `\X` یک Grapheme Cluster را match می‌کند (وابسته به موتور؛ در `re` استاندارد CPython لزوماً مشابه Perl نیست).

الگوی مفهومی با Regex اگر `\X` در موتور شما فعال باشد:

```text
\X    → یک Extended Grapheme Cluster
```

بدون اطمینان از پشتیبانی `\X`، روی `re` پیش‌فرض حساب نکنید؛ صریحاً آزمایش کنید یا از Library قطعه‌بندی استفاده کنید.

### شمارش لایه‌ای نمونه در Python 3

```python
s = "بَ"  # ب + فتحه

code_points = len(s)                 # 2
utf16_units = len(s.encode("utf-16-le")) // 2
# grapheme_count: با Library مناسب UAX #29
```

## ۷. طول برای UI: مکان‌نما و Truncation

نیازهای رایج محصول:

1. **نمایش «N نویسه» در کارت خلاصه:** N را Grapheme بگیرید، سپس `…` اضافه کنید.
2. **محدودیت فیلد ورودی:** اگر محدودیت «۲۰ کاراکتر» برای انسان است، ۲۰ Grapheme؛ اگر محدودیت بایت شبکه است، UTF-8 byte length جداگانه.
3. **حرکت مکان‌نما با فلش چپ/راست:** یک گام = یک Grapheme Cluster.
4. **Highlight و انتخاب متن:** انتخاب ناقص Combining Mark یا نصف ZWJ Sequence باعث نمایش شکسته می‌شود.

الگوی Truncation امن (مفهومی):

```python
def truncate_graphemes(clusters: list[str], max_n: int) -> str:
    if len(clusters) <= max_n:
        return "".join(clusters)
    return "".join(clusters[:max_n]) + "…"
```

ابتدا Segmentation، بعد برش روی آرایهٔ خوشه‌ها — نه روی `str[:max_n]`.

عرض بصری ترمینال/جدول موضوع جداست؛ تعداد Grapheme با عرض ستون یکی نیست.

## ۸. ZWJ و خوشهٔ چند‌کدپوینتی

**ZWJ (Zero Width Joiner)** با Code Point `U+200D` توالی Emoji را به یک «تصویر ترکیبی» وصل می‌کند. مثال معروف خانواده:

```text
👨 U+1F468
‍  U+200D
👩 U+1F469
‍  U+200D
👧 U+1F467
‍  U+200D
👦 U+1F466
```

کاربر یک Emoji می‌بیند؛ برنامه چندین Code Point می‌بیند. طبق قوانین فعلی UAX #29، این توالی غالباً **یک** Extended Grapheme Cluster است — جزئیات و نسخهٔ Unicode را در موتور خود بسنجید.

پیامد:

- `len` مبتنی بر Code Point برای «تعداد Emoji» غلط است؛
- ذخیره در ستون با محدودیت «طول کاراکتر» مبهم باید تعریف شود؛
- فصل ۱۲ جزئیات Emoji، Skin Tone و Variation Selector را باز می‌کند؛ اینجا فقط پیوند با طول و خوشه مهم است.

## ۹. خطاهای رایج

1. یکی دانستن `len(s)` در Python با «تعداد حروف دیده‌شده».
2. استفاده از `str.length` در JavaScript برای محدود کردن ورودی چندزبانه.
3. Truncation با `substring(0, 140)` برای پیامک/توییت بدون توجه به Grapheme و وزن نویسه.
4. فرض اینکه NFC همیشه یک Code Point به‌ازای یک حرف فارسی+اعراب می‌دهد.
5. حرکت مکان‌نما بر اساس UTF-16 Code Unit و شکستن Surrogate Pair.
6. تست فقط با ASCII و اعلام پشتیبانی Unicode.

## ۱۰. تمرین

1. رشتهٔ `"بَا"` (با فتحه روی ب) را در Python بسازید؛ `len`، `list(s)` و نتیجهٔ برش `s[:1]` را ثبت کنید.
2. در محیطی که `Intl.Segmenter` دارید، همان رشته و یک Emoji ZWJ را Segment کنید و تعداد خوشه را بنویسید.
3. تابعی بنویسید که یک رشته را به لیست Grapheme تبدیل کند (با Library یا Segmenter) و نسخهٔ امن `truncate(s, 10)` بسازد.
4. توضیح دهید چرا برای «حداکثر طول پسورد نمایش‌داده‌شده با ستاره» شمارش Grapheme از Code Unit مناسب‌تر است.
5. تست واحد با Combining Mark یتیم در ابتدای رشته طراحی کنید و رفتار محصول را مشخص کنید.

## ۱۱. جمع‌بندی

- User-Perceived Character تقریباً همان Grapheme Cluster است، نه لزوماً یک Code Point.
- Combining Mark، Surrogate Pair، ZWJ و Modifierها برش خام را می‌شکنند.
- برای UI از Segmentation استاندارد استفاده کنید؛ `\X` و `Intl.Segmenter` ابزارند نه جادو — نسخه و پشتیبانی را بیازمایید.
- همیشه بگویید طول کدام لایه است: بایت، Code Unit، Code Point یا Grapheme.
- فصل بعد Case و Collation را Locale-محور می‌کند؛ باز هم «یک قانون جهانی حروف بزرگ» وجود ندارد.
---
**قبلی:** [Normalization](09-normalization-nfc-nfd-nfkc-nfkd.md) | **بعدی:** [حروف بزرگ/کوچک و Collation](11-case-collation-and-locales.md)
