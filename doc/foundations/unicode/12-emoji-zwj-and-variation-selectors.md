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

# Emoji، ZWJ و Variation Selector

Emoji فقط «یک عکس در فونت» نیست؛ اغلب توالی چند Code Point است که بسیاری‌شان خارج از **BMP (Basic Multilingual Plane)**اند. این فصل ZWJ، Skin Tone، Variation Selector، پرچم‌ها و دام‌های پایگاه‌داده مثل `utf8` سه‌بایتی MySQL را جمع می‌کند.

**پیش‌نیاز فصل:** [فصل ۱۱ — Case و Collation](11-case-collation-and-locales.md) و به‌ویژه [فصل ۱۰ — Grapheme Cluster](10-grapheme-clusters-combining-marks-and-length.md) برای شمارش صحیح؛ آشنایی با Surrogate از [فصل ۴](04-utf-16-utf-32-and-bom.md) مفید است.

**خروجی پایان فصل:** یک توالی ZWJ و یک جفت Regional Indicator را می‌خوانید، VS15/VS16 را از هم جدا می‌کنید، و می‌دانید چرا به `utf8mb4` نیاز است.

---

**قبلی:** [حروف بزرگ/کوچک و Collation](11-case-collation-and-locales.md) | **بعدی:** [الگوریتم BiDi و نویسه‌های کنترلی](13-bidi-algorithm-and-control-characters.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Emoji فراتر از یک Code Point](#۲-emoji-فراتر-از-یک-code-point)
3. [خارج از BMP و UTF-16](#۳-خارج-از-bmp-و-utf-16)
4. [توالی ZWJ](#۴-توالی-zwj)
5. [Skin Tone Modifier](#۵-skin-tone-modifier)
6. [Variation Selector: VS15 و VS16](#۶-variation-selector-vs15-و-vs16)
7. [پرچم‌ها: Regional Indicator](#۷-پرچمها-regional-indicator)
8. [پایگاه‌داده، UCS-2 و `utf8mb4`](#۸-پایگاهداده-ucs-2-و-utf8mb4)
9. [JSON، Escape و شمارش](#۹-json-escape-و-شمارش)
10. [خطاهای رایج](#۱۰-خطاهای-رایج)
11. [تمرین](#۱۱-تمرین)
12. [جمع‌بندی](#۱۲-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- بگویید چرا یک Emoji دیده‌شده ممکن است چند Code Point باشد؛
- نقش ZWJ، Skin Tone و Variation Selector را نام ببرید؛
- علت شکست Emoji در MySQL قدیمی با Charset `utf8` را توضیح دهید و `utf8mb4` را پیشنهاد کنید؛
- شمارش Emoji را به Grapheme Cluster در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) پیوند دهید.

## ۲. Emoji فراتر از یک Code Point

برخی Emoji یک Code Point دارند (مثلاً بسیاری از صورت‌های ساده). بسیاری دیگر **Emoji Sequence**اند:

- پایه + Skin Tone Modifier؛
- چند نفر/شیء متصل با ZWJ؛
- حرف/نماد + Variation Selector برای حالت Emoji یا متن؛
- دو Regional Indicator برای پرچم.

فونت و سیستم‌عامل تصمیم می‌گیرند کدام توالی را یک Glyph رنگی نشان دهند. اگر فونت توالی را نشناسد، ممکن است چند تصویر جدا یا جعبهٔ خالی ببینید — داده لزوماً «خراب» نیست.

## ۳. خارج از BMP و UTF-16

بیشتر Emojiهای مدرن در Planeهای بالاتر از BMP هستند (مثلاً `U+1F600` 😀). در UTF-8 معمولاً **۴ بایت**؛ در UTF-16 یک **Surrogate Pair** (دو Code Unit).

```python
e = "😀"
print(ord(e))                          # 128512 = 0x1F600
print(e.encode("utf-8"))               # 4 bytes: f0 9f 98 80
print(len(e))                          # 1 Code Point در Python 3
```

```javascript
const e = "😀";
e.length;                 // 2 در UTF-16
[...e].length;            // 1 Code Point
e.codePointAt(0).toString(16); // 1f600
```

هر API که فرض کند «یک نویسه = یک واحد ۱۶بیتی» Emoji را نصف می‌کند. این همان کلاس باگ فصل‌های ۴ و ۱۰ است.

## ۴. توالی ZWJ

**ZWJ (Zero Width Joiner)** با `U+200D` اجزای یک Emoji ترکیبی را به هم می‌چسباند بدون اینکه خودش دیده شود.

نمونهٔ مفهومی خانواده:

```text
👨 + ZWJ + 👩 + ZWJ + 👧 + ZWJ + 👦
```

```python
family = "\U0001F468\u200D\U0001F469\u200D\U0001F467\u200D\U0001F466"
print(family)
print(len(family))  # تعداد Code Pointها > 1
# تعداد Grapheme غالباً 1 — با Segmenter فصل ۱۰ بسنجید
```

نکات عملی:

- حذف یا Escape کردن `U+200D` توالی را به چند Emoji جدا می‌شکند؛
- فیلتر «حذف نویسه‌های کنترلی» اگر ZWJ را ببلعد، معنای پیام عوض می‌شود؛
- نسخه‌های قدیمی OS ممکن است همان بایت‌ها را چند تصویر نشان دهند.

## ۵. Skin Tone Modifier

Unicode برای برخی Emojiهای انسانی، **Emoji Modifier**های رنگ پوست تعریف کرده (تقریباً در بازهٔ `U+1F3FB` … `U+1F3FF`). توالی معمولاً:

```text
👤_پایه + Modifier
```

```python
wave = "\U0001F44B"          # 👋
tone = "\U0001F3FD"          # tone medium
print(wave + tone)           # 👋🏽
print(len(wave + tone))      # 2 Code Points
```

برای UI و moderation:

- یک «Emoji» از دید کاربر است؛ دو Code Point از دید `len`؛
- مرتب‌سازی و جستجوی خام ممکن است پایه و نسخهٔ رنگ‌دار را جدا بشمارد مگر نرمال‌سازی محصول تعریف شود.

## ۶. Variation Selector: VS15 و VS16

**Variation Selector** نحوهٔ نمایش را انتخاب می‌کند:

| نماد | Code Point | نقش رایج |
|------|------------|----------|
| **VS15** | `U+FE0E` | Text Presentation (نمایش متنی/سیاه‌وسفید) |
| **VS16** | `U+FE0F` | Emoji Presentation (نمایش رنگی Emoji) |

مثال مفهومی: برخی نمادها هم به‌صورت متن و هم Emoji قابل‌نمایش‌اند؛ افزودن VS16 به موتور می‌گوید «لطفاً نسخهٔ Emoji».

```python
heart = "\u2764"           # ❤  heavy black heart
emoji_style = heart + "\uFE0F"
text_style = heart + "\uFE0E"
print(emoji_style, text_style)
```

پیامدها:

- کپی/پیست ممکن است VS را بیندازد یا اضافه کند → ظاهر عوض می‌شود ولی «حرف» پایه همان است؛
- مقایسهٔ باینری بدون آگاهی از VS دو رشتهٔ «یکسان‌نما» می‌سازد؛
- در فیلتر امنیتی، حذف کور VS می‌تواند UX را بشکند؛ سیاست صریح لازم است.

## ۷. پرچم‌ها: Regional Indicator

پرچم کشورهای رایج اغلب **یک تصویر**اند که از **دو Regional Indicator Symbol** ساخته می‌شوند (هر کدام یک Code Point در بازهٔ تقریباً `U+1F1E6`…`U+1F1FF`). جفت حروف لاتین منطقه (مثل IR) به دو Indicator نگاشت می‌شود.

```python
# مفهومی: پرچم به‌عنوان دو Code Point
flag = "\U0001F1EE\U0001F1F7"  # مثال آموزشی IR
print(flag)
print(len(flag))  # 2
```

پس:

- `len == 2` برای «یک پرچم» طبیعی است؛
- برش میان دو Indicator یک نیمه‌پرچم بی‌معنا می‌سازد؛
- طبق فصل ۱۰، این جفت اغلب یک Grapheme Cluster است.

## ۸. پایگاه‌داده، UCS-2 و `utf8mb4`

تاریخچهٔ دردناک رایج در MySQL:

- Charset قدیمی با نام گمراه‌کنندهٔ **`utf8`** در MySQL عملاً حداکثر **۳ بایت** به‌ازای Code Point ذخیره می‌کرد؛
- Emojiهای ۴بایتی UTF-8 در آن جا نمی‌شدند → خطا، برش، یا `?`؛
- راه‌حل استاندارد: **`utf8mb4`** (۴ بایت واقعی UTF-8).

سیستم‌ها یا ران‌تایم‌هایی که هنوز مدل **UCS-2** (فقط BMP، ۱۶ بیت ثابت) دارند، Surrogate Pair و Plane بالاتر را درست حمل نمی‌کنند. اگر لایه‌ای «UTF-16 بدون Surrogate» فرض کند، Emoji می‌شکند.

چک‌لیست عملی:

1. ستون‌ها و اتصال کلاینت: `utf8mb4` (یا معادل واقعی UTF-8 چهاربایتی در SGBD دیگر)؛
2. Collation ستون را جدا از Charset بفهمید؛
3. طول ستون را با «تعداد Code Point / Grapheme» اشتباه نگیرید — در MySQL `VARCHAR(n)` بر اساس قواعد نسخه/Charset تفسیر می‌شود؛ مستند نسخه را بخوانید؛
4. پیش از Production، Insert با 😀 و یک توالی ZWJ را تست کنید.

## ۹. JSON، Escape و شمارش

JSON رشته‌ها را به‌صورت Unicode Escape می‌تواند بنویسد. برای نویسه‌های خارج از BMP اغلب به‌صورت جفت Surrogate در Escape دیده می‌شوند:

```json
{"ok": true, "emoji": "😀"}
```

یا معادل Escape:

```json
{"emoji": "\ud83d\ude00"}
```

نکات:

- Parser استاندارد باید جفت Surrogate را به یک Code Point واقعی برگرداند؛
- دستکاری خام Escape بدون فهم Surrogate داده را خراب می‌کند؛
- در لاگ و Diff، Escape شدن Emoji طبیعی است و به معنی فساد نیست.

**شمارش صحیح Emoji** را با Grapheme Cluster انجام دهید، نه با `length` مبتنی بر Code Unit. جزئیات و ابزار Segmentation در [فصل ۱۰](10-grapheme-clusters-combining-marks-and-length.md) است. خلاصه:

| روش | برای «چند Emoji دیده‌شده؟» |
|-----|---------------------------|
| `len` در JS روی UTF-16 | نامناسب |
| شمارش Code Point | برای Sequenceهای ZWJ زیاد می‌شمارد |
| Grapheme / Emoji-aware Segmenter | نزدیک به انتظار کاربر |

## ۱۰. خطاهای رایج

1. ستون MySQL با `utf8` سه‌بایتی و تعجب از خطای Insert ایموجی.
2. `substring` روی Surrogate و تولید UTF-16 نامعتبر.
3. فیلتر «حذف کنترل‌کننده‌ها» که ZWJ و VS را هم پاک می‌کند.
4. فرض اینکه هر Emoji یک Code Point در BMP است.
5. محدودیت «حداکثر ۲۰ کاراکتر» بدون تعریف لایه — کاربران با یک خانوادهٔ ZWJ به سقف می‌خورند یا نمی‌خورند به‌اشتباه.
6. مقایسهٔ دو قلب ❤ با و بدون `U+FE0F` به‌عنوان دو موجودیت متفاوت بدون سیاست محصول.

## ۱۱. تمرین

1. در Python، `encode("utf-8")` برای 😀، برای `👋`+tone، و برای یک توالی ZWJ خانواده را چاپ کنید و تعداد بایت را مقایسه کنید.
2. در JavaScript، `length`، `[...str].length` و در صورت وجود `Intl.Segmenter` را برای همان رشته‌ها مقایسه کنید.
3. روی یک پایگاه آزمایشی، Insert ایموجی را یک‌بار با Charset سه‌بایتی (اگر محیط قدیمی دارید) و یک‌بار با `utf8mb4` تجربه یا مستند کنید.
4. رشته‌ای با ❤ و ❤︎ / ❤️ (با VS) بسازید و برابری خام را بسنجید.
5. Truncation فصل ۱۰ را با خانوادهٔ ZWJ و پرچم تست کنید.

## ۱۲. جمع‌بندی

- Emoji مدرن اغلب خارج از BMP، چند Code Point، و وابسته به ZWJ / Modifier / VS است.
- VS15 متنی و VS16 ایموجی‌نمایی را انتخاب می‌کنند؛ پرچم‌ها جفت Regional Indicatorاند.
- پایگاه‌داده باید UTF-8 چهاربایتی واقعی (`utf8mb4` در اکوسیستم MySQL) داشته باشد؛ UCS-2 کافی نیست.
- JSON Escape با Surrogate طبیعی است؛ شمارش را با Grapheme انجام دهید.
- فصل بعد نویسه‌های کنترلی و الگوریتم BiDi را باز می‌کند — لایهٔ دیگری که ظاهر متن را بدون عوض کردن «حروف» جابه‌جا می‌کند.
---
**قبلی:** [حروف بزرگ/کوچک و Collation](11-case-collation-and-locales.md) | **بعدی:** [الگوریتم BiDi و نویسه‌های کنترلی](13-bidi-algorithm-and-control-characters.md)
