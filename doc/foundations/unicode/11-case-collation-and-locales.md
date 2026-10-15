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

# حروف بزرگ/کوچک، Collation و Locale

تبدیل Case (حالت حروف) و مرتب‌سازی متن، قوانین جهانی ثابت ندارند؛ به **Locale (محلی‌سازی زبانی/منطقه‌ای)** وابسته‌اند. این فصل تله‌های `toUpperCase`، نقش **Case Folding**، و نمای مفهومی **Unicode Collation Algorithm** را پوشش می‌دهد.

**پیش‌نیاز فصل:** [فصل ۱۰ — Grapheme و طول](10-grapheme-clusters-combining-marks-and-length.md)؛ آشنایی با Normalization از [فصل ۹](09-normalization-nfc-nfd-nfkc-nfkd.md) مفید است.

**خروجی پایان فصل:** تلهٔ ترکی I/ı را نشان می‌دهید، تفاوت Case Folding و Uppercase را می‌گویید، و می‌دانید چرا مرتب‌سازی باینری برای فهرست فارسی کاربرنهایی غلط است.

---

**قبلی:** [Grapheme Cluster و طول](10-grapheme-clusters-combining-marks-and-length.md) | **بعدی:** [Emoji، ZWJ و Variation Selector](12-emoji-zwj-and-variation-selectors.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Case وابسته به Locale است](#۲-case-وابسته-به-locale-است)
3. [تلهٔ کلاسیک: ترکی I و ı](#۳-تلهٔ-کلاسیک-ترکی-i-و-ı)
4. [Case Folding برای مقایسه](#۴-case-folding-برای-مقایسه)
5. [Collation یعنی چه؟](#۵-collation-یعنی-چه)
6. [نمای مفهومی UCA و Sort Key](#۶-نمای-مفهومی-uca-و-sort-key)
7. [مرتب‌سازی فارسی و خطر Binary Sort](#۷-مرتبسازی-فارسی-و-خطر-binary-sort)
8. [ابزارها در Python و پیرامون](#۸-ابزارها-در-python-و-پیرامون)
9. [خطاهای رایج](#۹-خطاهای-رایج)
10. [تمرین](#۱۰-تمرین)
11. [جمع‌بندی](#۱۱-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- بگویید چرا `toUpperCase()` بدون Locale برای محصول چندزبانه خطرناک است؛
- Case Folding را از تبدیل نمایشی Upper/Lower جدا کنید؛
- مفهوم Collation و Sort Key را در یک پاراگراف توضیح دهید؛
- برای فهرست نام‌های فارسی، Binary Sort را رد و جایگزین Locale-aware پیشنهاد دهید.

## ۲. Case وابسته به Locale است

در انگلیسی، نگاشت تقریبی ساده است: `i → I`، `I → i`. در بسیاری از زبان‌ها این نگاشت:

- یک‌به‌یک نیست؛
- به نقطهٔ بالای i وابسته است؛
- ممکن است یک حرف را به چند حرف ببرد (مثلاً `ß` در برخی قواعد آلمانی به `SS`)؛
- برای برخی نویسه‌ها اصلاً Case معنا ندارد (از جمله بخش بزرگی از حروف فارسی).

APIهای رایج:

| محیط | تبدیل نمایشی | نکته |
|------|--------------|------|
| JavaScript | `s.toUpperCase()` / `toLowerCase()` | پیش‌فرض Locale محیط؛ برای ترکی از `toLocaleUpperCase('tr')` استفاده کنید |
| Python | `s.upper()` / `s.lower()` | قواعد Unicode پیش‌فرض؛ برای Locale دقیق‌تر به کتابخانه/ICU نیاز است |
| Java / .NET | متدهای Case با Locale صریح | Locale را در API اجباری کنید |

قانون محصول: اگر متن چندزبانه است، **Locale را صریح کنید**؛ هرگز «قواعد خودتان» را برای همهٔ زبان‌ها Hard Code نکنید.

## ۳. تلهٔ کلاسیک: ترکی I و ı

در ترکی استانبولی:

- `i` (latin small letter i، با نقطه) ↔ `İ` (latin capital letter I with dot above، `U+0130`)؛
- `ı` (latin small letter dotless i، `U+0131`) ↔ `I` (latin capital letter I بدون نقطه، `U+0049`).

اگر رشتهٔ ترکی را با قواعد انگلیسی Upper کنید:

```javascript
const word = "istanbul";
// در بسیاری از موتورها با Locale پیش‌فرض انگلیسی‌مانند:
word.toUpperCase();
// "ISTANBUL" — حرف اول از نظر ترکی غلط است؛ باید "İSTANBUL" باشد

"istanbul".toLocaleUpperCase("tr");
// "İSTANBUL"
```

پیامدهای واقعی:

- جستجوی Case-insensitive نام شهر یا کاربر می‌شکند؛
- Unique کردن Identifier پس از Upper اشتباه، دو هویت می‌سازد یا یکی را حذف می‌کند؛
- تست واحد روی ماشین با Locale سیستم `en` سبز و روی سیستم `tr` قرمز می‌شود.

برای مقایسهٔ شناسه‌ها، اغلب بهتر از Upper/Lower خام، **Case Folding** با قواعد مشخص است.

## ۴. Case Folding برای مقایسه

**Case Folding (تا کردن حالت حروف)** نگاشتی است برای برابرسازی بدون حساسیت به Case؛ هدفش نمایش به کاربر نیست، بلکه مقایسه و Index است.

تفاوت‌ها:

| عمل | هدف | مناسب برای UI؟ |
|-----|-----|----------------|
| `toUpperCase` / `toLowerCase` | نمایش یا قالب‌بندی | بله، با Locale درست |
| Case Folding | مقایسه / کلید جستجو | معمولاً نه برای نمایش نهایی |

ویژگی‌ها:

- Folding گاهی برگشت‌پذیر نیست (اطلاعات Case از بین می‌رود)؛
- ممکن است طول رشته عوض شود؛
- باید نسخهٔ جدول Unicode و Normalization همراهش مشخص باشد؛
- برای Identifier اغلب: NFC + Case Fold (طبق مشخصات پروتکل، مثل برخی پروفایل‌های IDNA/Nickname).

الگوی مفهومی:

```python
import unicodedata as ud

def fold_for_compare(s: str) -> str:
    # casefold در Python قواعد Unicode Case Folding را نزدیک می‌کند
    return ud.normalize("NFC", s).casefold()

print(fold_for_compare("İstanbul") == fold_for_compare("istanbul"))
# نتیجه به داده و نسخه بستگی دارد؛ با تست روی نمونههای ترکی و آلمانی قفل کنید
```

`str.casefold()` در Python برای مقایسهٔ عمومی Unicode مناسب‌تر از `lower()` است؛ ولی جایگزین Collation کامل نیست و Locale-specific ترکی را به‌تنهایی حل نمی‌کند مگر با داده/کتابخانهٔ مناسب.

## ۵. Collation یعنی چه؟

**Collation (مرتب‌سازی و مقایسهٔ زبانی)** ترتیب «درست از دید کاربر یک زبان» را تعریف می‌کند: کجا `آ` نسبت به `ا` قرار می‌گیرد، آیا فاصله و اعراب در مقایسه اولیه نادیده گرفته می‌شوند، و حروف مشابه چگونه هم‌ارز می‌شوند.

Collation ≠ Encoding و ≠ Binary Order:

- **Binary / Code Point order:** مقایسه روی شمارهٔ Code Point یا بایت UTF-8؛ سریع و پایدار برای ماشین، اغلب غلط برای انسان.
- **Linguistic Collation:** طبق قرارداد زبان و Locale؛ برای UI و گزارش کاربرنهایی.

مثال ذهنی فارسی: ترتیب فرهنگ لغت با ترتیب خام Code Point یکی نیست. فهرست نام‌ها اگر با `ORDER BY name` باینری در پایگاه‌داده بدون Collation فارسی بیاید، برای کاربر «به‌هم‌ریخته» است حتی اگر از نظر بایت صحیح باشد.

## ۶. نمای مفهومی UCA و Sort Key

**Unicode Collation Algorithm (UCA)** چارچوب استاندارد مقایسه است. در سطح مفهومی:

1. هر رشته به یک **Sort Key (کلید مرتب‌سازی)** تبدیل می‌شود — دنباله‌ای از وزن‌ها، نه لزوماً خود نویسه‌ها.
2. وزن‌ها معمولاً چند سطح دارند (مثلاً حرف پایه، آکسان، Case، و غیره).
3. مقایسهٔ دو Sort Key تعیین می‌کند کدام رشته زودتر می‌آید.
4. **Tailoring (سفارشی‌سازی Locale)** ترتیب پیش‌فرض UCA را برای زبان خاص تنظیم می‌کند (مثلاً قوانین آلمانی یا فارسی).

چرا Sort Key؟

- مقایسهٔ تکراری روی لیست بزرگ ارزان‌تر می‌شود (کلید را یک‌بار بساز، بارها مقایسه کن)؛
- سطوح مقایسه قابل تنظیم‌اند: مثلاً نادیده گرفتن Case در سطح اول، حساس بودن در سطح بعد؛
- پیاده‌سازی دستی «جدول الفبا» برای چندزبانه‌ها عملاً شکست می‌خورد.

شما نباید UCA را از صفر در محصول پیاده کنید؛ از ICU، موتور پایگاه‌داده، یا Library معتبر استفاده کنید.

## ۷. مرتب‌سازی فارسی و خطر Binary Sort

سناریو: لیست مشتریان با نام فارسی در UI.

اگر فقط:

```python
names = ["یاسمن", "آرش", "بهرام", "ارغوان"]
print(sorted(names))  # ترتیب Code Point / lexicographic یونیکد خام
```

نتیجه ممکن است با انتظار کاربر فارسی‌زبان یکی نباشد. همچنین:

- تفاوت کاف عربی `ك` و کاف فارسی `ک` می‌تواند گروه را بشکند؛
- یای عربی `ي` و یای فارسی `ی` مشابه؛
- فاصله، نیم‌فاصله و اعراب در مقایسهٔ خام اختلال می‌سازند.

راهکار لایه‌ای:

1. داده را در ورودی تا حد سیاست محصول یکدست کنید (مثلاً نرمال‌سازی حروف عربی/فارسی — تصمیم محصول است).
2. برای نمایش مرتب به کاربر، Collation با Locale مناسب (`fa` یا Collation پایگاه‌دادهٔ فارسی) استفاده کنید.
3. برای کلید فنی یکتا، Binary/NFC جدا از ترتیب نمایش نگه دارید.

Binary Sort هنوز جا دارد: کلیدهای داخلی، IDهای فنی، و هر جا قرارداد «ترتیب پایدار ماشینی» صریح است — فقط برچسب UI فارسی روی آن نگذارید.

## ۸. ابزارها در Python و پیرامون

```python
# مرتب‌سازی ساده — Locale سیستم را فرض نکنید
names = ["آرش", "بهرام", "یاسمن"]
sorted(names)  # Binary/Unicode code point order

# casefold برای مقایسهٔ تقریبی بدون حساسیت به Case در متن لاتین
"File".casefold() == "file".casefold()  # True
```

برای Collation واقعی:

- **ICU** (از طریق PyICU یا سرویس‌های بومی)؛
- Collation در PostgreSQL / MySQL با Locale درست؛
- در مرورگر: `localeCompare` با گزینه‌ها:

```javascript
["ä", "z", "a"].sort((a, b) => a.localeCompare(b, "de"));
["آرش", "بهرام"].sort((a, b) => a.localeCompare(b, "fa"));
```

ماژول `locale` در پایتون به تنظیمات سیستم‌عامل وابسته است و روی همهٔ محیط‌های CI یکسان نیست؛ برای سرور قابل‌حمل، ICU یا Collation صریح پایگاه‌داده قابل اعتمادتر است.

## ۹. خطاهای رایج

1. ساخت جدول دستی «حروف بزرگ فارسی/عربی» برای همهٔ زبان‌ها.
2. استفاده از `toUpperCase` برای نرمال‌کردن Email/Username بدون مشخصات و بدون تست ترکی/آلمانی.
3. یکی دانستن `lower()` و `casefold()`.
4. `ORDER BY` باینری روی ستون نام نمایشی کاربر.
5. فرض اینکه مرتب‌سازی UTF-8 باینری «الفبایی بین‌المللی» است.
6. وابسته کردن تست‌ها به Locale سیستم توسعه‌دهنده بدون تثبیت در CI.

## ۱۰. تمرین

1. در JS یا محیطی با Locale، `"i".toLocaleUpperCase("tr")` و `"i".toLocaleUpperCase("en")` را مقایسه کنید.
2. سه رشته با `İ`، `I` و `i` بسازید و رفتار `casefold` / Folding را در Python ثبت کنید.
3. فهرستی از نام‌های فارسی مرتب‌شده با `sorted` را کنار خروجی `localeCompare(..., "fa")` بگذارید و تفاوت را بنویسید.
4. مشخصات کوتاه یک API بنویسید: «مقایسهٔ نام کاربری Case-insensitive» — کدام Normalization، کدام Folding، کدام Locale؟
5. توضیح دهید چرا اختراع الگوریتم Collation خودتان برای چهار زبان همزمان بدهی فنی می‌سازد.

## ۱۱. جمع‌بندی

- Case و Collation تابع Locale و دادهٔ استانداردند، نه ذوق برنامه‌نویس.
- تلهٔ ترکی I/ı نمونهٔ کلاسیک شکستن Upper/Lower بدون Locale است.
- برای مقایسه: Case Folding (+ غالباً NFC)؛ برای نمایش: Upper/Lower با Locale؛ برای فهرست کاربر: Collation زبانی.
- UCA با Sort Key و Tailoring، زیرساخت مفهومی مرتب‌سازی است — از Library استفاده کنید.
- فصل بعد سراغ Emoji، ZWJ و Variation Selector می‌رود؛ شمارش و ذخیرهٔ آن‌ها بدون درس این دو فصل ناقص می‌ماند.

---

**قبلی:** [Grapheme Cluster و طول](10-grapheme-clusters-combining-marks-and-length.md) | **بعدی:** [Emoji، ZWJ و Variation Selector](12-emoji-zwj-and-variation-selectors.md)
