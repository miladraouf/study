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

# Normalization: NFC، NFD، NFKC و NFKD

دو رشته ممکن است روی صفحه یکسان دیده شوند ولی توالی Code Point (نقطهٔ کد) متفاوتی داشته باشند. **Normalization (نرمال‌سازی)** آن‌ها را به یک شکل استاندارد تبدیل می‌کند تا مقایسه، جستجو و Index (شاخص) قابل‌اعتماد شود.

**پیش‌نیاز فصل:** [فصل ۸ — رشته در زبان‌های برنامه‌نویسی](08-strings-in-programming-languages.md) و آشنایی با Code Point از [فصل ۲](02-what-is-unicode-characters-and-code-points.md).

**خروجی پایان فصل:** برای `é` هر دو نمایش Composition و Decomposition را می‌نویسید، NFC را از NFKC جدا می‌کنید، و می‌دانید رمز عبور را معمولاً با NFKC نرمال نکنید.

---

**قبلی:** [رشته در زبان‌های برنامه‌نویسی](08-strings-in-programming-languages.md) | **بعدی:** [Grapheme Cluster و طول](10-grapheme-clusters-combining-marks-and-length.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [چرا یک نویسه دو نمایش دارد؟](#۲-چرا-یک-نویسه-دو-نمایش-دارد)
3. [Canonical در برابر Compatibility](#۳-canonical-در-برابر-compatibility)
4. [چهار فرم: NFC، NFD، NFKC، NFKD](#۴-چهار-فرم-nfc-nfd-nfkc-nfkd)
5. [چه زمانی نرمال کنیم؟](#۵-چه-زمانی-نرمال-کنیم)
6. [Python: `unicodedata.normalize`](#۶-python-unicodedatanormalize)
7. [برابری پس از Normalization](#۷-برابری-پس-از-normalization)
8. [دام‌های NFKC و تغییر معنا](#۸-دامهای-nfkc-و-تغییر-معنا)
9. [خطاهای رایج](#۹-خطاهای-رایج)
10. [تمرین](#۱۰-تمرین)
11. [جمع‌بندی](#۱۱-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- توضیح دهید چرا `é` می‌تواند `U+00E9` یا `e` + `U+0301` باشد؛
- تفاوت Canonical Equivalence (هم‌ارزی کانونی) و Compatibility Equivalence (هم‌ارزی سازگاری) را بگویید؛
- برای Identifier، جستجو و رمز عبور انتخاب فرم درست را توجیه کنید؛
- با `unicodedata.normalize` دو رشتهٔ ظاهراً یکسان را برابر کنید.

## ۲. چرا یک نویسه دو نمایش دارد؟

حرف لاتین **é** (e با آکسان حاد) حداقل دو نمایش رایج دارد:

| نام نمایش | توالی Code Point | توضیح |
|-----------|------------------|--------|
| Precomposed (پیش‌ترکیب‌شده) | `U+00E9` (LATIN SMALL LETTER E WITH ACUTE) | یک Code Point واحد |
| Decomposed (تجزیه‌شده) | `U+0065` + `U+0301` (e + COMBINING ACUTE ACCENT) | حرف پایه + Combining Mark (علامت ترکیبی) |

هر دو روی اکثر فونت‌ها و مرورگرها به‌صورت «é» دیده می‌شوند؛ اما در سطح بایت و مقایسهٔ باینری متفاوت‌اند:

```python
a = "\u00e9"          # NFC-style: یک Code Point
b = "e\u0301"         # NFD-style: دو Code Point
print(a == b)         # False
print(list(map(hex, map(ord, a))))  # ['0xe9']
print(list(map(hex, map(ord, b))))  # ['0x65', '0x301']
```

این دوگانگی تصادفی نیست. Unicode هم نویسه‌های پیش‌ترکیب‌شدهٔ قدیمی (سازگار با استانداردهای پیشین) را نگه داشته و هم مدل Combining Mark را برای ترکیب آزاد فراهم کرده است. بدون Normalization، جستجو، Unique Key و Hash روی متن کاربر شکننده می‌شود.

## ۳. Canonical در برابر Compatibility

Unicode دو سطح هم‌ارزی تعریف می‌کند:

**Canonical Equivalence:** دو توالی از نظر معنای نویسه‌ای «همان» هستند؛ فقط شکل ذخیره‌سازی فرق دارد (مثل دو نمایش `é` بالا). نرمال‌سازی Canonical این هم‌ارزی را حفظ می‌کند و معنا را عوض نمی‌کند.

**Compatibility Equivalence:** دو توالی از نظر معنایی نزدیک یا مرتبط‌اند ولی لزوماً «همان نویسه» نیستند؛ برای سازگاری با استانداردهای قدیمی یا نمایش‌های خاص معرفی شده‌اند. مثال‌ها:

- لیگاتور `ﬁ` (`U+FB01`) در برابر `f` + `i`؛
- رقم تمام‌عرض `１` در برابر رقم ASCII `1`؛
- Superscript `²` در برابر رقم `2`.

Normalization سازگاری (Compatibility) این تفاوت‌ها را عمداً از بین می‌برد. گاهی برای جستجو مفید است؛ گاهی معنا یا هویت متن را خراب می‌کند.

## ۴. چهار فرم: NFC، NFD، NFKC، NFKD

| فرم | نام کامل | رفتار خلاصه |
|-----|----------|-------------|
| **NFD** | Normalization Form Canonical Decomposition | تجزیهٔ Canonical؛ Combining Markها جدا می‌مانند |
| **NFC** | Normalization Form Canonical Composition | اول تجزیهٔ Canonical، سپس ترکیب مجدد به شکل پیش‌ترکیب ترجیحی |
| **NFKD** | Normalization Form Compatibility Decomposition | تجزیهٔ Compatibility (قوی‌تر از Canonical) |
| **NFKC** | Normalization Form Compatibility Composition | NFKD سپس Composition |

مدل ذهنی:

1. **D** = Decomposition (تجزیه)؛ **C** = Composition (ترکیب پس از تجزیه).
2. حرف **K** (از Compatibility) یعنی از جدول Compatibility هم استفاده می‌شود؛ بدون K فقط Canonical.
3. برای ذخیره و مقایسهٔ عمومی متن کاربر، **NFC** رایج‌ترین انتخاب است.
4. macOS در برخی مسیرهای فایل‌سیستم تاریخی به NFD نزدیک بوده است؛ فرض نکنید همهٔ سیستم‌ها NFC می‌دهند.

مثال روی همان `é`:

```python
import unicodedata as ud

s_nfc = "\u00e9"
s_nfd = "e\u0301"

print(ud.normalize("NFC", s_nfd) == s_nfc)   # True
print(ud.normalize("NFD", s_nfc) == s_nfd)   # True
```

مثال Compatibility روی لیگاتور:

```python
lig = "\ufb01"  # ﬁ
print(ud.normalize("NFC", lig))    # همچنان ﬁ (معمولاً)
print(ud.normalize("NFKC", lig))   # fi
print(list(ud.normalize("NFKC", lig)))  # ['f', 'i']
```

## ۵. چه زمانی نرمال کنیم؟

| سناریو | توصیهٔ رایج | دلیل |
|--------|-------------|------|
| Identifier (شناسه)، نام کاربری نمایشی، کلید جستجو | غالباً **NFC** | یک شکل پایدار بدون از دست دادن معنای زیاد |
| Index جستجوی متن آزاد | NFC؛ گاهی لایهٔ جدا با NFKC برای «جستجوی سهل‌گیر» | NFKC می‌تواند Recall را بالا و Precision را پایین بیاورد |
| URL / IRI پس از Decode | طبق مشخصات پروتکل؛ اغلب NFC | یکنواختی بین کلاینت‌ها |
| مقایسهٔ بصری / فازی | ممکن است NFKC + Case Folding | آگاهانه و جدا از هویت دقیق |
| **رمز عبور و Secret** | معمولاً **نرمال نکنید**؛ اگر نرمال می‌کنید، NFKC را برای Password پیش‌فرض نگیرید | کاربر ممکن است عمداً نویسهٔ خاصی بزند؛ تغییر فرم ورود را می‌شکند |

قاعدهٔ امنیتی عملی برای Password:

- در ثبت‌نام و ورود، همان بایت‌هایی را که کاربر فرستاده (پس از Decode UTF-8 معتبر) Hash کنید؛ مگر مشخصات محصول صریحاً Normalization تعریف کند.
- اگر مجبور به نرمال‌سازی هستید، آن را در مشخصات بنویسید، نسخه‌بندی کنید، و از NFKC برای Password پرهیز کنید مگر الزام استاندارد داشته باشید.
- «ظاهر یکسان روی صفحه» معیار برابری رمز نیست.

برای Identifier و Search Index، NFC پیش از ذخیره در پایگاه‌داده یا قبل از ساخت کلید Hash متنی، انتخاب محافظه‌کارانه و رایج است.

## ۶. Python: `unicodedata.normalize`

```python
import unicodedata as ud

def to_nfc(s: str) -> str:
    return ud.normalize("NFC", s)

def canonically_equal(a: str, b: str) -> bool:
    return ud.normalize("NFC", a) == ud.normalize("NFC", b)

print(canonically_equal("\u00e9", "e\u0301"))  # True
print(ud.normalize("NFKC", "ﬁ") == "fi")       # True
```

نکات:

- آرگومان اول باید یکی از `"NFC"`, `"NFD"`, `"NFKC"`, `"NFKD"` باشد.
- خروجی همیشه `str` است؛ Encoding UTF-8 جداگانه است.
- Normalization جایگزین Case Folding یا Collation نیست؛ آن‌ها فصل‌های بعد هستند.

در JavaScript نیز `String.prototype.normalize(form)` همین نقش را دارد: `"e\u0301".normalize("NFC") === "\u00e9"`.

## ۷. برابری پس از Normalization

الگوی درست برای «آیا این دو متن از نظر Canonical یکی‌اند؟»:

1. هر دو را به همان فرم (معمولاً NFC) ببرید.
2. سپس مقایسهٔ Code Point / برابری رشته انجام دهید.

```python
import unicodedata as ud
import hashlib

def nfc_key(s: str) -> bytes:
    return ud.normalize("NFC", s).encode("utf-8")

def same_text(a: str, b: str) -> bool:
    return nfc_key(a) == nfc_key(b)

# برای Index: کلید پایدار
def index_digest(s: str) -> str:
    return hashlib.sha256(nfc_key(s)).hexdigest()
```

بدون این گام:

- تست واحد روی یک OS ممکن است سبز و روی دیگری قرمز شود (اگر ورودی از فایل‌سیستم NFD بیاید)؛
- `dict` / `set` دو کلید «یکسان‌نما» می‌گیرد؛
- Unique Constraint در پایگاه‌داده دو ردیف تکراری ظاهری می‌پذیرد.

## ۸. دام‌های NFKC و تغییر معنا

NFKC/NFKD «قوی‌تر» نیستند؛ **تهاجمی‌تر**اند. نمونه‌های تغییر معنا یا هویت:

| ورودی | پس از NFKC (تقریبی) | مشکل |
|--------|---------------------|------|
| `ﬁ` (`U+FB01`) | `fi` | لیگاتور از بین می‌رود؛ طول و مرز کلمه عوض می‌شود |
| `①` | ممکن است به `1` نزدیک شود | نماد دایره‌ای با رقم یکی می‌شود |
| حروف تمام‌عرض ژاپنی/چینی | به نیم‌عرض ASCII نزدیک می‌شوند | برای UI و عرض ستون خطرناک است |
| برخی نویسههای ریاضی یا سبک | به حرف پایه تبدیل می‌شوند | تمایز سبکی از بین می‌رود |

بنابراین:

- برای **هویت دقیق** متن (سند قانونی، کد منبع، Password): NFKC را پیش‌فرض نکنید.
- برای **جستجوی کاربرپسند** («ﬁ» باید «fi» را پیدا کند): لایهٔ جداگانه با NFKC بسازید، نه اینکه دادهٔ اصلی را بازنویسی کنید.
- Compatibility Mapping ممکن است بین نسخه‌های Unicode اندکی فرق کند؛ نسخهٔ موتور را در محیط آزمایش ثابت نگه دارید.

## ۹. خطاهای رایج

1. مقایسهٔ خام `==` روی ورودی کاربر از منابع مختلف (وب، فایل macOS، کپی از PDF).
2. اعمال NFKC روی Password «برای امنیت بیشتر» — معمولاً برعکس است: فضای ورودی را عوض می‌کند.
3. نرمال‌کردن فقط یک سمت مقایسه (ذخیره NFC، ورودی خام).
4. فرض اینکه NFC همیشه کوتاه‌تر از NFD است؛ برای بسیاری از متن‌ها درست است ولی معیار طراحی سیستم نباشد.
5. یکی دانستن Normalization با «حذف اعراب فارسی»؛ حذف Tashkeel سیاست محصول است، نه NFC.
6. نرمال‌سازی بعد از Hash بدون مهاجرت دادهٔ قدیمی.

## ۱۰. تمرین

1. در Python دو رشته بسازید: `"\u00e9"` و `"e\u0301"`. نشان دهید `==` نادرست و پس از `normalize("NFC", ...)` درست است.
2. `unicodedata.normalize("NFKC", "\ufb01")` را اجرا کنید و خروجی و `len` را با فرم NFC مقایسه کنید.
3. یک تابع `assert_nfc(s)` بنویسید که اگر ورودی از قبل NFC نباشد، خطا بدهد (`s != normalize("NFC", s)`).
4. فکر کنید: اگر نام فایل روی یک سیستم NFD و روی دیگری NFC باشد، Git چه نوع Conflict یا Diff کاذب می‌تواند نشان دهد؟
5. برای یک Search Index متنی، دو فیلد طراحی کنید: یکی NFC برای نمایش/هویت، یکی اختیاری NFKC برای جستجوی سهل‌گیر — مزایا و ریسک را در دو جمله بنویسید.

## ۱۱. جمع‌بندی

- یک Glyph دیده‌شده می‌تواند چند توالی Code Point داشته باشد؛ `é` نمونهٔ کلاسیک است.
- NFC/NFD هم‌ارزی Canonical را یکدست می‌کنند؛ NFKC/NFKD لایهٔ Compatibility را هم باز می‌کنند و ممکن است معنا را عوض کنند.
- برای Identifier و Index معمولاً NFC؛ برای Password اغلب بدون Normalization تهاجمی (و تقریباً هرگز NFKC به‌عنوان پیش‌فرض).
- همیشه **هر دو سمت** مقایسه را به یک فرم ببرید؛ سپس برابر کنید یا Hash بگیرید.
- فصل بعد مرز «آنچه کاربر یک نویسه می‌پندارد» را با Grapheme Cluster دقیق می‌کند — جایی که Normalization به‌تنهایی کافی نیست.

---

**قبلی:** [رشته در زبان‌های برنامه‌نویسی](08-strings-in-programming-languages.md) | **بعدی:** [Grapheme Cluster و طول](10-grapheme-clusters-combining-marks-and-length.md)
