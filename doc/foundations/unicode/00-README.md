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

# راهنمای جامع Unicode؛ از صفر تا سطح Expert

این مجموعه، **Unicode** را از پیش‌نیازهای Byte (بایت) و ASCII تا Code Point (نقطهٔ کد)، Encodingهایی مثل UTF-8 و UTF-16، متن فارسی و RTL، Normalization (نرمال‌سازی)، Emoji، امنیت Homoglyph، پروتکل‌ها و الگوریتم‌های داخلی آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> Unicode یک «فونت» یا «زبان» نیست. Unicode استانداردی است که به هر Character (نویسه) یک شمارهٔ یکتا می‌دهد. اینکه آن شماره چطور روی دیسک یا شبکه به‌صورت بایت ذخیره شود، کار Encodingهایی مثل UTF-8 است.

## ۱. Unicode در یک نگاه

در یک جریان معمولی:

1. انسان یک نویسه می‌بیند (مثلاً «س» یا `A` یا 😀).
2. Unicode به آن نویسه یک Code Point می‌دهد (مثلاً `U+0633` یا `U+0041` یا `U+1F600`).
3. یک Encoding مثل UTF-8 آن Code Point را به یک یا چند Byte تبدیل می‌کند.
4. برنامه، فایل، پایگاه‌داده یا پروتکل همان بایت‌ها را ذخیره یا منتقل می‌کند.
5. در نمایش، Font (قلم) و موتور Rendering (رندر) ممکن است چند Code Point را به یک Glyph (شکل دیده‌شده) تبدیل کنند.

سه پرسش اصلی در کار با Unicode:

- **کدام نویسه** منظور است: Character، یا چیزی که کاربر روی صفحه می‌بیند (Grapheme)؟
- **کدام Encoding** برای ذخیره/انتقال استفاده می‌شود: UTF-8، UTF-16، یا چیز دیگری؟
- **کدام لایه** مشکل دارد: فایل خراب، Charset اشتباه در HTTP، Normalization متفاوت، یا BiDi؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- تفاوت Character، Code Point، Glyph، Grapheme Cluster؛
- تاریخچهٔ کوتاه ASCII و Code Page و دلیل نیاز به Unicode؛
- UTF-8، UTF-16، UTF-32، Surrogate Pair، BOM؛
- متن فارسی/عربی: RTL، Shaping، Joining؛
- Mojibake، تشخیص Encoding اشتباه، تبدیل فایل؛
- رفتار رشته در Python، JavaScript، Java، C#؛
- Normalization Forms: NFC، NFD، NFKC، NFKD؛
- Case Folding، Collation و Locale؛
- Emoji، ZWJ، Variation Selector؛
- الگوریتم BiDi و نویسه‌های کنترلی؛
- امنیت: Homoglyph، IDN spoofing، Overlong UTF-8؛
- Unicode در HTTP، JSON، پایگاه‌داده و نام فایل؛
- ICU، کارایی و آزمایش‌های عملی.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- طراحی کامل موتور Font Rendering یا HarfBuzz از صفر؛
- تمام جداول Property یونیکد (هزاران صفحهٔ استاندارد)؛
- پیاده‌سازی کامل Unicode Collation Algorithm از روی کاغذ بدون کتابخانه؛
- تاریخچهٔ سیاسی و سازمانی کنسرسیوم فراتر از حد لازم برای فهم فنی.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: بایت، ASCII و Code Page](01-prerequisites-bytes-ascii-and-code-pages.md)
2. [Unicode چیست: Character، Code Point و Plane](02-what-is-unicode-characters-and-code-points.md)
3. [UTF-8: Encoding غالب دنیای امروز](03-utf-8-encoding.md)
4. [UTF-16، UTF-32 و BOM](04-utf-16-utf-32-and-bom.md)

خروجی این سطح: می‌توانید نویسه را از بایت جدا کنید، یک Code Point را بخوانید، و یک نویسهٔ ساده را روی کاغذ به UTF-8 تبدیل کنید.

### سطح دوم: Daily Use (کاربری روزمره)

5. [ابزارهای روزمره: ویرایشگر، CLI و مرورگر](05-everyday-tools-editors-cli-and-browsers.md)
6. [متن فارسی و عربی: RTL، Shaping و اتصال حروف](06-persian-arabic-rtl-shaping-and-joining.md)
7. [Mojibake، تشخیص Encoding اشتباه و تبدیل فایل](07-mojibake-detection-and-file-conversion.md)
8. [رشته در زبان‌های برنامه‌نویسی](08-strings-in-programming-languages.md)

خروجی این سطح: Encoding فایل را تشخیص می‌دهید، متن فارسی را درست ذخیره می‌کنید، و می‌دانید `len("سلام")` در هر زبان چه معنایی دارد.

### سطح سوم: Intermediate (میانی)

9. [Normalization: NFC، NFD، NFKC، NFKD](09-normalization-nfc-nfd-nfkc-nfkd.md)
10. [Grapheme Cluster، Combining Mark و طول رشته](10-grapheme-clusters-combining-marks-and-length.md)
11. [حروف بزرگ/کوچک، Collation و Locale](11-case-collation-and-locales.md)
12. [Emoji، ZWJ و Variation Selector](12-emoji-zwj-and-variation-selectors.md)

خروجی این سطح: دو رشتهٔ «ظاهر یکسان» را با Normalization و Grapheme درست مقایسه می‌کنید و می‌دانید چرا Emoji یک «کاراکتر» نیست.

### سطح چهارم: Advanced (پیشرفته)

13. [الگوریتم BiDi و نویسه‌های کنترلی](13-bidi-algorithm-and-control-characters.md)
14. [امنیت: Homoglyph، IDN و Overlong Encoding](14-security-homoglyphs-idn-and-overlong.md)
15. [Unicode در پروتکل‌ها: HTTP، JSON، DB و نام فایل](15-unicode-in-protocols-http-json-db-filenames.md)

خروجی این سطح: مشکل نمایش دوطرفه را عیب‌یابی می‌کنید، حملهٔ Homoglyph را می‌شناسید، و Charset را در Header و پایگاه‌داده درست تنظیم می‌کنید.

### سطح پنجم: Expert (تخصصی)

16. [ICU، الگوریتم‌های داخلی و کارایی](16-icu-algorithms-internals-and-performance.md)
17. [آزمایشگاه‌های عملی و پروژه‌های سطح Expert](17-hands-on-labs-and-expert-projects.md)
18. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](18-reference-glossary-and-checklists.md)

فصل ۱۷ مسیر اجرای آموخته‌ها با شواهد است. فصل ۱۸ برای مراجعهٔ سریع طراحی شده و جای مطالعهٔ مفهومی فصل‌های قبل را نمی‌گیرد.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۱۸ را به‌ترتیب بخوانید. پس از فصل ۳ یک Encode دستی UTF-8 انجام دهید؛ پس از فصل ۵ همان مثال را با ابزار سیستم تکرار کنید. فقط Copy/Paste نکنید؛ پیش از اجرا بتوانید Code Point، Encoding و لایهٔ مشکل را نام ببرید.

### مسیر Developer (توسعه‌دهنده)

`01 → 02 → 03 → 05 → 08 → 09 → 10 → 15 → 17 → 18`

اگر با بایت و ASCII راحت هستید از فصل ۲ شروع کنید.

### مسیر فارسی / RTL

`01 → 02 → 03 → 06 → 07 → 10 → 13 → 17 → 18`

تمرکز روی نمایش فارسی، اتصال حروف، Mojibake و BiDi.

### مسیر Security Engineer (مهندس امنیت)

`02 → 03 → 09 → 10 → 14 → 15 → 16 → 17 → 18`

Homoglyph، Overlong UTF-8 و Validation ورودی را پیش از قضاوت امنیتی بفهمید.

### مسیر عیب‌یابی سریع

ابتدا [فصل ۷](07-mojibake-detection-and-file-conversion.md) و Decision Tree (درخت تصمیم) [فصل ۱۸](18-reference-glossary-and-checklists.md) را ببینید؛ سپس بر اساس نشانه:

- متن فارسی به‌شکل `Ø³Ù„Ø§Ù…` دیده می‌شود: فصل‌های ۳ و ۷؛
- `len` یا `length` عدد عجیب می‌دهد: فصل‌های ۸ و ۱۰؛
- دو رشته ظاهر یکسان‌اند ولی برابر نیستند: فصل ۹؛
- ترتیب حروف فارسی در UI به‌هم می‌ریزد: فصل‌های ۶ و ۱۳؛
- Emoji نصف می‌شود یا به `?` تبدیل می‌شود: فصل‌های ۴، ۸ و ۱۲؛
- دامنه یا نام کاربری جعلی شبیه اصلی است: فصل ۱۴؛
- JSON یا DB نویسه را خراب می‌کند: فصل ۱۵.

## ۵. روش استفاده از مثال‌ها

مثال‌ها باید با همان ابزار و نسخهٔ محلی تطبیق داده شوند.

در Python:

```python
"سلام".encode("utf-8")
hex(ord("س"))
```

در PowerShell:

```powershell
[System.Text.Encoding]::UTF8.GetBytes("سلام") | ForEach-Object { '{0:X2}' -f $_ }
```

قاعدهٔ ثابت مثال‌ها:

1. ابتدا مشخص کنید دربارهٔ **نویسه** حرف می‌زنید یا **بایت**.
2. Encoding را نام ببرید؛ پیش‌فرض این مجموعه UTF-8 است.
3. اگر از «طول رشته» حرف می‌زنید، بگویید Code Point است، UTF-16 Code Unit، یا Grapheme.
4. برای مقایسهٔ متن کاربر، Normalization را مشخص کنید.
5. متن واقعی Production، رمز عبور و Token را در مثال‌ها نگذارید.

## ۶. اصولی که در تمام فصل‌ها ثابت‌اند

- Unicode ≠ UTF-8؛ یکی استاندارد نویسه‌هاست، دیگری یک Encoding.
- کامپیوتر بایت می‌بیند؛ «متن» تفسیری روی بایت‌هاست.
- آنچه کاربر می‌بیند (Glyph / Grapheme) لزوماً یک Code Point نیست.
- UTF-8 برای تبادل و ذخیرهٔ غالب بهترین انتخاب پیش‌فرض است.
- `len` بدون تعریف لایه، عدد بی‌معناست.
- دو رشتهٔ ظاهراً یکسان ممکن است Code Pointهای متفاوت داشته باشند (Normalization).
- فارسی و عربی فقط «چپ‌به‌راست با حروف دیگر» نیستند؛ Shaping و BiDi دارند.
- Encoding اشتباه داده را «رمز» نمی‌کند؛ معمولاً Mojibake می‌سازد.
- اعتبارسنجی ورودی باید روی Unicode معتبر و امن باشد، نه فقط روی بایت‌های «قابل چاپ ASCII».
- رفتار Library و نسخهٔ Unicode را با آزمایش روی همان محیط بسنجید؛ استاندارد ممکن است جلوتر از پیاده‌سازی باشد.

## ۷. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- مسیر نویسه → Code Point → بایت UTF-8 را روی کاغذ نشان دهد؛
- UTF-8، UTF-16 و UTF-32 را با مثال مقایسه کند و Surrogate را توضیح دهد؛
- علت Mojibake رایج UTF-8 خوانده‌شده به‌عنوان Latin-1 را تشخیص دهد؛
- NFC را از NFD جدا کند و بگوید کجا اجباری است؛
- طول یک رشتهٔ دارای Emoji و Combining Mark را در سه لایه بشمارد؛
- مشکل RTL را از مشکل Encoding جدا کند؛
- Homoglyph و IDN spoofing را در Threat Model بیاورد؛
- Charset را در HTTP، JSON و ستون پایگاه‌داده درست مشخص کند؛
- هزینهٔ حافظه و پیمایش UTF-8 در برابر UTF-16 را تخمین بزند؛
- با ابزار سیستم یک فایل خراب را تعمیر و تست Vector بنویسد.

Expert بودن به معنی حفظ‌کردن جدول Code Point نیست؛ یعنی توانایی جداکردن لایه‌ها، انتخاب Encoding درست، و عیب‌یابی متن خراب بدون حدس زدن.

## ۸. محیط آزمایش پیشنهادی

حداقل یکی از این‌ها کافی است:

- Python 3 با ماژول‌های `unicodedata` و `utf-8`؛
- PowerShell با `[System.Text.Encoding]`؛
- یک ویرایشگر مدرن (VS Code / Cursor) با نمایش Encoding؛
- مرورگر با DevTools برای بررسی `charset` و رشته‌های JS.

دادهٔ آزمایش باید ساختگی باشد. فایل‌های واقعی کاربر را قبل از تبدیل، Backup کنید.

برای شروع عملی به [فصل ۱۷](17-hands-on-labs-and-expert-projects.md) بروید. اگر هنوز بایت و ASCII برایتان مبهم است، از [فصل ۱](01-prerequisites-bytes-ascii-and-code-pages.md) آغاز کنید.

## ۹. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربرد مهم با توضیح فارسی آمده است.
- بلوک فرمان‌ها و کد چپ‌به‌راست است.
- مثال‌ها ممکن است نیازمند جایگزینی مسیر فایل و نسخهٔ ابزار باشند.
- نماد Code Point به‌صورت `U+XXXX` نوشته می‌شود.
- «استاندارد» یعنی رفتار تعریف‌شده در Unicode Standard و UTF مرتبط، مگر خلافش گفته شود.
- RFC و استاندارد رفتار را توصیف می‌کنند؛ رفتار واقعی Library را باید با آزمایش روی همان نسخه سنجید.

## ۱۰. نقطهٔ شروع

اگر با بایت، ASCII و Code Page آشنا نیستید، از [فصل ۱](01-prerequisites-bytes-ascii-and-code-pages.md) آغاز کنید.

اگر فقط می‌خواهید امروز بفهمید چرا فایل فارسی خراب است، [فصل ۷](07-mojibake-detection-and-file-conversion.md) را بخوانید؛ اما برای فهم پایدار، فصل‌های ۲ و ۳ را کنار نگذارید.
