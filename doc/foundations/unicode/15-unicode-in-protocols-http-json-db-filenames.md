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

# Unicode در پروتکل‌ها: HTTP، JSON، پایگاه‌داده و نام فایل

این فصل محل اعلام و تفسیر Encoding را در مرزهای واقعی سیستم دنبال می‌کند: HTTP Content-Type، meta در HTML، JSON و Escape، MySQL در برابر PostgreSQL، نام فایل در Windows و Linux، URL Encoding، و اشارهٔ کوتاه به Header ایمیل. قاعدهٔ ثابت: در APIها UTF-8 را صریح اعلام کنید.

**پیش‌نیاز فصل:** [فصل ۳](03-utf-8-encoding.md)، [فصل ۷](07-mojibake-detection-and-file-conversion.md)، و آگاهی امنیتی مرزی از [فصل ۱۴](14-security-homoglyphs-idn-and-overlong.md).

**خروجی پایان فصل:** برای یک سرویس فرضی می‌توانید Charset را در HTTP، ستون DB، و نام فایل مشخص کنید و نقطهٔ شکست Mojibake را نام ببرید.

---

**قبلی:** [امنیت: Homoglyph، IDN و Overlong](14-security-homoglyphs-idn-and-overlong.md) | **بعدی:** [ICU، الگوریتم‌های داخلی و کارایی](16-icu-algorithms-internals-and-performance.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [اصل مرز: چه کسی Encoding را اعلام می‌کند؟](#۲-اصل-مرز-چه-کسی-encoding-را-اعلام-میکند)
3. [HTTP: Content-Type و Charset](#۳-http-content-type-و-charset)
4. [HTML: meta و اولویت‌ها](#۴-html-meta-و-اولویتها)
5. [JSON: همیشه Unicode؛ عملاً UTF-8](#۵-json-همیشه-unicode-عملاً-utf-8)
6. [پایگاه‌داده: MySQL و PostgreSQL](#۶-پایگاهداده-mysql-و-postgresql)
7. [نام فایل: Windows در برابر Linux](#۷-نام-فایل-windows-در-برابر-linux)
8. [URL Encoding نویسه‌های غیر ASCII](#۸-url-encoding-نویسههای-غیر-ascii)
9. [ایمیل: RFC 2047 به‌اختصار](#۹-ایمیل-rfc-2047-بهاختصار)
10. [قرارداد API: UTF-8 صریح](#۱۰-قرارداد-api-utf-8-صریح)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- بگویید Charset در Header کجا اعلام می‌شود و اگر نباشد چه حدسی زده می‌شود؛
- Escape `\uXXXX` در JSON را از Encoding فایل جدا کنید؛
- تفاوت `utf8` و `utf8mb4` در MySQL را توضیح دهید؛
- ریسک نام فایل بین Windows و Linux را نام ببرید؛
- برای API یک جملهٔ قراردادی «همه چیز UTF-8» بنویسید و در Header پیاده کنید.

## ۲. اصل مرز: چه کسی Encoding را اعلام می‌کند؟

هر بار بایت از یک سیستم به سیستم دیگر می‌رود، یکی از این‌ها باید Encoding را بداند:

1. اعلام صریح در Metadata (مثل `charset=utf-8`)؛
2. قرارداد ثابت پروتکل (مثل JSON که متن Unicode است)؛
3. حدس (مثل بعضی مرورگرها یا ابزارهای CLI) — شکننده‌ترین حالت.

Mojibake وقتی رخ می‌دهد که نویسنده با Encoding A نوشته و خواننده با Encoding B تفسیر کرده است. در پروتکل‌ها، «اعلام نکردن» اغلب به معنی «حدس نادرست» است.

## ۳. HTTP: Content-Type و Charset

برای متن:

```http
Content-Type: text/html; charset=utf-8
Content-Type: application/json; charset=utf-8
Content-Type: text/plain; charset=utf-8
```

نکات عملی:

- برای `application/json` بسیاری از پیاده‌سازی‌ها UTF-8 را پیش‌فرض می‌گیرند؛ بااین‌حال اعلام صریح `charset=utf-8` ابهام عملیاتی را کم می‌کند (در استانداردهای جدید JSON، charset پارامتر رسمی محدود شده؛ در عمل تیم‌ها همچنان UTF-8 را قرارداد می‌کنند و Body را UTF-8 می‌فرستند).
- `Content-Type: text/html` بدون charset باعث حدس مرورگر می‌شود؛ فارسی به‌راحتی خراب می‌شود.
- `Accept-Charset` در درخواست‌های مدرن کمتر دیده می‌شود؛ سرور باید پاسخ را واضح اعلام کند.
- فایل استاتیک پشت CDN: مطمئن شوید لایهٔ وب‌سرور Charset را Strip یا Override نمی‌کند.

در DevTools زبانهٔ Network، Header پاسخ را قبل از قضاوت دربارهٔ «فونت» یا «دیتابیس» چک کنید.

## ۴. HTML: meta و اولویت‌ها

در HTML5:

```html
<meta charset="utf-8">
```

یا:

```html
<meta http-equiv="Content-Type" content="text/html; charset=utf-8">
```

اولویت تقریبی در مرورگرها: HTTP Header معمولاً بر meta می‌چربد (جزئیات به عامل کاربر بستگی دارد). بهترین حالت: **هر دو UTF-8 و یکسان**.

BOM در ابتدای HTML گاهی Charset را هل می‌دهد ولی برای وب مدرن توصیه نمی‌شود؛ UTF-8 بدون BOM + اعلام صریح ترجیح است.

## ۵. JSON: همیشه Unicode؛ عملاً UTF-8

JSON از نظر مدل داده، رشته را به‌صورت Unicode Code Point منطقی می‌بیند. روی سیم و دیسک، تبادل عملی تقریباً همیشه UTF-8 است.

Escape `\uXXXX` شکل نوشتاری در متن JSON است، نه Encoding جدا:

```json
{"name": "سلام", "escaped": "\u0633\u0644\u0627\u0645"}
```

هر دو پس از Parse می‌توانند به یک رشته برسند. نکات:

- `\uD83D\uDE00` برای نویسهٔ خارج از BMP به‌صورت Surrogate Pair در Escape کلاسیک؛ پارسر معتبر باید درست ترکیب کند.
- فایل JSON را با UTF-16 ذخیره نکنید مگر ابزار صریحاً بخواهد؛ اکوسیستم وب UTF-8 است.
- قبل از `JSON.parse` در مرز ورودی، بایت‌ها را به‌عنوان UTF-8 Decode کنید.
- لاگ کردن Body خام بدون Charset مشخص، عیب‌یابی را سخت می‌کند.

## ۶. پایگاه‌داده: MySQL و PostgreSQL

### MySQL: `utf8` در برابر `utf8mb4`

در MySQL تاریخی، نام `utf8` عملاً **تا سه بایت** بود و Supplementary (مثل بسیاری Emoji) را کامل پوشش نمی‌داد. `utf8mb4` چهار بایت را پشتیبانی می‌کند و انتخاب درست برای Unicode کامل است.

توصیه:

- Charset ستون/جدول/اتصال: `utf8mb4`؛
- Collation را آگاهانه انتخاب کنید (`utf8mb4_unicode_ci` یا معادل‌های جدیدتر بر اساس نسخه)؛
- اتصال Client را هم UTF-8 کامل تنظیم کنید تا تبدیل میانی خراب نکند.

### PostgreSQL: UTF8

PostgreSQL معمولاً با Encoding دیتابیس `UTF8` ساخته می‌شود. بررسی:

```sql
SHOW server_encoding;
```

Client Encoding باید با داده سازگار باشد؛ تبدیل خودکار اگر غلط پیکربندی شود Mojibake می‌سازد.

### قواعد مشترک

- طول ستون را با «تعداد نویسه» در برابر «بایت» اشتباه نگیرید؛ `VARCHAR(n)` بسته به موتور معنی متفاوت دارد.
- Backup و Restore را با همان Encoding انجام دهید.
- مقایسه و Index با Collation روی متن فارسی نتایج مرتب‌سازی را عوض می‌کند (فصل ۱۱).

## ۷. نام فایل: Windows در برابر Linux

| موضوع | Windows | Linux رایج |
|-------|---------|------------|
| API سنتی | اغلب UTF-16 در Win32 | بایت‌های خام؛ قرارداد معمول UTF-8 |
| حساسیت به بزرگی/کوچکی | معمولاً Case-insensitive | معمولاً Case-sensitive |
| نرمال‌سازی | رفتار وابسته به API | دو فایل NFC و NFD ممکن است هم‌زیستی کنند (به‌ویژه با تبادل از macOS) |

پیامدها:

- همان نام «ظاهری» ممکن است روی یک سیستمcollide کند و روی دیگری نه؛
- آرشیو Zip بین OSها نام فارسی را خراب کند اگر ابزار Encoding را اشتباه حدس بزند؛
- کنترل‌های BiDi در نام فایل ریسک فریب دارند (فصل ۱۴).

قرارداد عملی برای سرویس‌ها: نام ذخیره‌شدهٔ داخلی را Sanitize و در صورت نیاز به ASCII Slug تبدیل کنید؛ نام نمایشی را جدا نگه دارید.

## ۸. URL Encoding نویسه‌های غیر ASCII

در URL، نویسه‌های غیر ASCII معمولاً ابتدا به UTF-8 سپس به Percent-Encoding (`%XX`) تبدیل می‌شوند.

مثال مفهومی: نویسهٔ فارسی → چند بایت UTF-8 → چند `%D8%...`.

نکات:

- Encoding را قبل از Percent مشخص کنید؛ Percent روی Latin-1 اشتباه، Mojibake در Query می‌سازد.
- برای دامنه، IDN/Punycode جدا از Path و Query است.
- دوبار Encode کردن (`%25D8...`) باگ کلاسیک است.

## ۹. ایمیل: RFC 2047 به‌اختصار

Headerهای ایمیل سنتی برای متن غیر ASCII از Encoded-Word در RFC 2047 استفاده می‌کنند؛ شکل‌هایی شبیه `=?UTF-8?B?...?=` یا `=?UTF-8?Q?...?=`.

بدنه و پیوست‌ها Charset خود را در MIME اعلام می‌کنند. اگر Client با Header به‌صورت خام ASCII رفتار کند، موضوع فارسی خراب دیده می‌شود.

برای سیستم‌های جدید، کتابخانهٔ MIME معتبر به کار ببرید؛ Encoder خانگی برای Header ننویسید.

## ۱۰. قرارداد API: UTF-8 صریح

چک‌لیست حداقلی سرویس:

1. Request Body متنی را UTF-8 بخوانید؛ بایت نامعتبر را 400 کنید.
2. Response را UTF-8 بنویسید و در `Content-Type` اعلام کنید.
3. در مستند OpenAPI/README یک جمله بگذارید: «تمام متن‌ها UTF-8 هستند.»
4. فرم‌های HTML: `accept-charset` و صفحهٔ UTF-8.
5. صف پیام (Queue) و Log را با Encoding ثابت پیکربندی کنید.
6. تست یک رشتهٔ فارسی + یک Emoji در CI بگذارید تا `utf8` سه‌بایتی MySQL نشکند.

## ۱۱. خطاهای رایج

- صفحهٔ UTF-8 با Header معادل `Windows-1256` یا Latin-1.
- فرض اینکه JSON «خودش Encoding را درست می‌کند» وقتی فایل با Encoding غلط خوانده شده.
- ستون MySQL با `utf8` قدیمی و ذخیرهٔ Emoji.
- کپی فایل Zip فارسی از Windows به Linux بدون توجه به نام.
- Percent-Encoding با فرض Latin-1 برای Query فارسی.
- اعلام نکردن Charset در `text/plain` و باز شدن در ویرایشگر با حدس غلط.

## ۱۲. تمرین

1. با DevTools یک سایت فارسی باز کنید و `Content-Type` را یادداشت کنید؛ اگر charset نبود، meta را چک کنید.
2. یک JSON با کلید فارسی بسازید، یک‌بار با `\uXXXX` و یک‌بار با نویسهٔ خام؛ پس از Parse برابری را نشان دهید.
3. در مستند فرضی API، سه خط قرارداد Encoding بنویسید (Request، Response، Error Message).
4. تفاوت `utf8` و `utf8mb4` را برای یک همکار در چهار جمله توضیح دهید.
5. سناریویی بنویسید که نام فایل روی Linux دو موجودیت بسازد ولی روی Windows یکی دیده شود (Normalization یا Case).

## ۱۳. جمع‌بندی

پروتکل بدون اعلام Encoding به حدس متکی است و حدس برای فارسی گران تمام می‌شود. HTTP و HTML را UTF-8 صریح کنید؛ JSON را Unicode/UTF-8 نگه دارید؛ در MySQL به `utf8mb4` بروید؛ نام فایل را Sanitize و بین‌سیستمی تست کنید؛ URL را UTF-8 سپس Percent کنید؛ ایمیل را به کتابخانهٔ MIME بسپارید. برای موتورهای داخلی و هزینهٔ پردازش به [فصل ۱۶](16-icu-algorithms-internals-and-performance.md) بروید.
