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

# اشتباهات تعامل‌پذیری، Charset و Padding

این فصل علت‌های رایج «رشته Decode نمی‌شود» یا «خروجی به‌هم‌ریخته است» را به Charset، Padding، Alphabet، wrap و رفتار Library نسبت می‌دهد.

**پیش‌نیاز فصل:** [فصل ۵](05-cli-and-language-apis.md) تا [فصل ۹](09-jwt-pem-k8s-and-real-world-formats.md).

**خروجی پایان فصل:** با یک درخت تصمیم، خطای مشاهده‌شده را به یک علت ریشه‌ای می‌رسانید.

---

**قبلی:** [JWT، PEM و Kubernetes](09-jwt-pem-k8s-and-real-world-formats.md) | **بعدی:** [امنیت و مدل تهدید](11-security-threat-model-and-misconceptions.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [مدل عیب‌یابی](#۲-مدل-عیبیابی)
3. [Charset: متن قبل و بعد از Base64](#۳-charset-متن-قبل-و-بعد-از-base64)
4. [Padding](#۴-padding)
5. [گونهٔ Alphabet](#۵-گونهٔ-alphabet)
6. [Whitespace و wrap](#۶-whitespace-و-wrap)
7. [نویسهٔ نامعتبر و Decode نرم](#۷-نویسهٔ-نامعتبر-و-decode-نرم)
8. [طول و مضرب ۴](#۸-طول-و-مضرب-۴)
9. [JavaScript، .NET و Python کنار هم](#۹-javascript-net-و-python-کنار-هم)
10. [درخت تصمیم](#۱۰-درخت-تصمیم)
11. [مثال‌های عملی](#۱۱-مثالهای-عملی)
12. [خطاهای رایج](#۱۲-خطاهای-رایج)
13. [تمرین](#۱۳-تمرین)
14. [جمع‌بندی](#۱۴-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- به‌هم‌ریختگی فارسی را از خطای Base64 جدا کنید؛
- Padding و url-safe را بدون حدس اصلاح کنید؛
- Decode نرم را به‌عنوان منبع باگ پنهان بشناسید؛
- یک مورد Interop را با آزمایش کمینه بازتولید کنید.

## ۲. مدل عیب‌یابی

چهار لایه جداگانه خراب می‌شوند:

```text
1) متن ↔ بایت (Charset)
2) بایت ↔ Base64 (Alphabet, padding, wrap)
3) حمل رشته (URL, XML, ایمیل, کپی ادیتور)
4) تفسیر بایت خروجی (فایل، متن، JSON)
```

اگر فارسی «????» شد، اغلب لایهٔ ۱ یا ۴ است نه جدول Alphabet. اگر `Invalid character` آمد، لایهٔ ۲ یا ۳ است.

همیشه یک Test Vector کوچک (`Man` → `TWFu`) روی **همان دو Library** بزنید. اگر آن هم شکست، ابزار را اشتباه صدا می‌زنید. اگر آن درست بود و دادهٔ واقعی نه، داده یا پروفایل فرق دارد.

## ۳. Charset: متن قبل و بعد از Base64

الگوی غلط:

```text
رشتهٔ فارسی → (API با Latin-1) → Base64 → Decode → UTF-8 تفسیر
```

بایت‌ها «درست» برگشته‌اند اما با تفسیر غلط. نشانه‌ها: نویسه‌های `Ã` و `Â` در فارسی ( mojibake UTF-8 خوانده‌شده به‌عنوان Latin-1) یا علامت سؤال.

الگوی درست:

```text
encode: str --UTF-8--> bytes --b64--> ascii
decode: ascii --b64--> bytes --UTF-8--> str
```

در .NET اگر `Encoding.Default` (صفحه کد ویندوز) استفاده شود، روی دو ماشین خروجی فرق می‌کند. همیشه `UTF8` را نام ببرید.

BOM: اگر UTF-8 BOM به **ورودی Encoder** بچسبد، بایت‌های `EF BB BF` هم Encode می‌شوند و پس از Decode در ابتدای فایل می‌مانند. بعضی پارسرهای JSON از BOM می‌شکنند.

`btoa` بدون `TextEncoder` لایهٔ ۱ را برای فارسی حذف می‌کند و مستقیم خطا می‌دهد.

## ۴. Padding

علائم:

| مشاهده | علت محتمل |
|---|---|
| `Invalid length` / `Invalid length for a Base-64 char array` | طول نه مضرب ۴؛ Padding JWT حذف شده |
| خروجی یک بایت کوتاه | `=` خورده شده در URL (`foo?x=TWFu` برش می‌خورد) |
| کار در Python، خطا در .NET | Python Padding را می‌سازد؛ .NET نه |

در URL، `=` مقدار query را قطع می‌کند. رشته باید Percent-encode شود (`%3D`) یا از اول Base64url بدون Padding باشد.

هرگز Padding را با چشم «زیادی» حذف نکنید تا قشنگ شود.

## ۵. گونهٔ Alphabet

علائم:

- نویسهٔ `-` یا `_` در رشته → url-safe یا متن تصادفی؛ Decoder استاندارد رد می‌کند.
- `+` یا `/` در URL بدون Escape → فاصله یا مسیر عوض می‌شود؛ مقصد چیز دیگری Decode می‌کند.
- مخلوط `-` و `+` در یک رشته → دو سیستم روی هم Encode کرده‌اند یا خرابی کپی.

رفع: تعیین گونه از مستند پروتکل، نه از رأی اکثریت نویسه‌ها. JWT همیشه url-safe. Kubernetes `data` همیشه استاندارد.

## ۶. Whitespace و wrap

GNU `base64` و `encodebytes` خط جدید می‌گذارند. JSON با newline داخل رشته مجاز است اما زشت و شکننده است. YAML گاهی فاصلهٔ Indent را وارد مقدار می‌کند.

سیاست پیشنهادی:

- **Encode برای API:** بدون wrap، بدون فاصله؛
- **Decode ورودی خارجی:** اگر مشخصات MIME/PEM است، whitespace را حذف کنید؛ وگرنه رد کنید.

حذف کورکورانهٔ همهٔ فاصله‌ها در PEM لازم است؛ در JSON معمولاً مقدار نباید فاصلهٔ وسط داشته باشد مگر مشخصات بگوید.

## ۷. نویسهٔ نامعتبر و Decode نرم

Python:

```python
import base64
base64.b64decode("TWFu!!!!")           # ممکن است بدون استثنا بگذرد
base64.b64decode("TWFu!!!!", validate=True)  # خطا
```

Decode نرم نویسه‌های خارج Alphabet را نادیده می‌گیرد. نتیجه ممکن است «تقریباً درست» و در بایت آخر غلط باشد — بدترین حالت برای فایل باینری.

.NET معمولاً سخت‌گیرتر است. پس تست فقط با Python موفقیت‌آمیز، تضمین کلاینت C# نیست.

ورودی غیرکانونی (بیت‌های Padding غیرصفر) ممکن است در یک Library پذیرفته و در دیگری رد شود. برای تبادل، Encode کانونی تولید کنید.

## ۸. طول و مضرب ۴

پس از حذف whitespace:

```text
len % 4 == 1  → همیشه خراب (مگر داده ناقص)
len % 4 == 2  → دو = لازم دارد اگر استاندارد با Padding باشید
len % 4 == 3  → یک = لازم
```

اگر `len % 4 == 1` دیدید، داده بریده شده: کپی ناقص، محدودیت ستون، یا Truncate در دیتابیس `VARCHAR`.

ستون دیتابیس را برای Base64 با طول `4*ceil(n/3)` به‌علاوهٔ حاشیه بسازید، نه دقیقاً طول بایت خام.

## ۹. JavaScript، .NET و Python کنار هم

جدول تله‌های معروف:

| از | به | تله |
|---|---|---|
| مرورگر `btoa` | Python UTF-8 | فارسی در مبدأ خراب |
| Node `base64url` | `Convert.FromBase64String` | `-_` و نبود Padding |
| GNU wrap | JSON parser دست‌نویس | newline |
| PowerShell `Get-Content` | Encoder | CRLF اضافه |
| certutil PEM-like | Decoder خام | Header BEGIN |

آزمایش کمینهٔ Interop: همان بایت `[77,97,110]` را دو طرف Encode کنید؛ باید هر دو `TWFu` بسازند. اگر نه، Charset یا newline است نه الگوریتم.

## ۱۰. درخت تصمیم

1. آیا `Man` روی هر دو طرف `TWFu` می‌شود؟ اگر نه → ابزار/newline/Charset پیش‌فرض.
2. آیا خطا «invalid character» است؟
   - `-`/`_` دارد → url-safe؛
   - فاصله/`\n` دارد → wrap یا کپی؛
   - `-----BEGIN` دارد → PEM؛
   - فارسی/BOM در خود رشتهٔ Base64 → فایل متنی خراب.
3. آیا خطا «invalid length» است؟ → Padding یا بریدگی.
4. آیا Decode موفق است ولی متن به‌هم‌ریخته است؟ → UTF-8 در برابر Latin-1 یا Windows-1256.
5. آیا Decode موفق است ولی فایل باینری Hash ندارد؟ → حالت متنی، BOM، newline در مسیر فایل.
6. آیا فقط در URL خراب است؟ → `+` `/` `=` Escape نشده.

مرجع فشردهٔ همین درخت در [فصل ۱۶](16-reference-glossary-and-checklists.md) تکرار می‌شود.

## ۱۱. مثال‌های عملی

بازتولید mojibake:

```python
s = "سلام"
wrong = s.encode("utf-8").decode("latin-1")
print(wrong)
import base64
# اگر wrong را دوباره UTF-8 فرض کنید، لایهٔ تفسیر خراب است نه Base64
b64 = base64.b64encode(s.encode("utf-8")).decode("ascii")
print(base64.b64decode(b64).decode("utf-8"))
```

بازتولید Padding:

```python
import base64
raw = base64.urlsafe_b64encode(b"fo").decode().rstrip("=")  # Zm8
print(raw, len(raw) % 4)
# base64.b64decode(raw) ممکن است کار کند؛ FromBase64String نه
print(base64.b64decode(raw + "="))
```

بازتولید url-safe:

```python
import base64
s = base64.urlsafe_b64encode(bytes([0xFB])).decode()
try:
    base64.b64decode(s, validate=True)
    print("unexpected success")
except Exception as e:
    print(type(e), e)
print(base64.urlsafe_b64decode(s))
```

## ۱۲. خطاهای رایج

- **درمان همه چیز با «یک `=` اضافه کن».**
- **`encode('ascii', 'ignore')` روی متن فارسی قبل از Base64:** داده حذف می‌شود.
- **فرض اینکه دو طرف «Base64» یعنی یک پروفایل.**
- **تست فقط با رشتهٔ انگلیسی:** Interop فارسی و بایت `0xFF` را نمی‌بیند.
- **ذخیره در Excel:** ممکن است `=` را فرمول بفهمد.

## ۱۳. تمرین

1. یک رشتهٔ فارسی را عمداً با `latin-1` اشتباه Decode کنید؛ شکل mojibake را یادداشت کنید تا بعداً در لاگ تشخیص دهید.
2. JWT-مانند بدون Padding بسازید و در PowerShell مستقیم `FromBase64String` کنید؛ خطا را ثبت و سپس با pad رفع کنید.
3. خروجی `base64.encodebytes` را در JSON بگذارید؛ یک پارسر حساس به newline و یکی نرم را مقایسه کنید.
4. ستون `VARCHAR(10)` را برای `Hello` → `SGVsbG8=` شبیه‌سازی کنید (۸ نویسه جا می‌شود). برای ورودی کمی طولانی‌تر بریدگی بسازید و `len % 4` را ببینید.
5. درخت تصمیم را برای یک باگ واقعی (یا ساختگی) روی کاغذ اجرا کنید؛ لایهٔ ۱ تا ۴ را نام ببرید.

## ۱۴. جمع‌بندی

بیشتر باگ‌های Base64 باگ Alphabet نیستند؛ Charset، Padding، url-safe، wrap، Decode نرم و بریدگی حمل‌کننده هستند. با Test Vector `TWFu` ابزار را سالم کنید، بعد پروفایل دادهٔ واقعی را با درخت تصمیم پیدا کنید.

**قبلی:** [JWT، PEM و Kubernetes](09-jwt-pem-k8s-and-real-world-formats.md) | **بعدی:** [امنیت و مدل تهدید](11-security-threat-model-and-misconceptions.md)
