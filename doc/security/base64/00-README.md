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

# راهنمای جامع Base64؛ از صفر تا سطح Expert

این مجموعه، **Base64** را از پیش‌نیازهای Bit (بیت) و Byte (بایت) تا الگوریتم داخلی، Variant (گونه)های RFC، کاربرد در Web، JWT، PEM و Kubernetes، مدل تهدید، پیاده‌سازی صحیح و آزمایش‌های عملی آموزش می‌دهد. هر فصل یک سند مستقل است؛ بااین‌حال، ترتیب پیشنهادی فصل‌ها یک مسیر یادگیری پیوسته می‌سازد.

> Base64 رمزنگاری نیست. Base64 یک Encoding (کدگذاری) برگشت‌پذیر است که دادهٔ دودویی را به نویسه‌های ASCII امن برای کانال‌های متنی تبدیل می‌کند. هر کسی که متن Base64 را ببیند، می‌تواند آن را Decode (کدگشایی) کند.

## ۱. Base64 در یک نگاه

در یک جریان معمولی:

1. ورودی، دنباله‌ای از Byte است؛ نه «متن فارسی» و نه «رمز».
2. هر ۳ بایت (۲۴ بیت) به ۴ گروه ۶بیتی شکسته می‌شود.
3. هر گروه ۶بیتی عددی بین `0` و `63` است و به یک نویسه از Alphabet (الفبا) نگاشت می‌شود.
4. اگر تعداد بایت‌ها مضرب ۳ نباشد، Padding (پَدگذاری) با نویسهٔ `=` اضافه می‌شود.
5. خروجی فقط از `A–Z`، `a–z`، `0–9`، `+`، `/` و در صورت نیاز `=` تشکیل شده است.

سه پرسش اصلی در کار با Base64:

- **چه چیزی** کد می‌شود: بایت خام، یا متن با Encoding مشخص مثل UTF-8؟
- **کدام گونه** استفاده می‌شود: استاندارد، URL-safe، MIME با شکست خط، یا PEM؟
- **چه هدفی** داریم: انتقال امن در کانال متنی، نه پنهان‌کردن راز.

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی Bit/Byte، Alphabet، Padding و نسبت ۴ به ۳؛
- Encode/Decode دستی، CLI و API زبان‌ها؛
- RFC 4648، MIME، PEM، Base64url؛
- Data URI، HTTP Basic Authentication، JSON، JWT، Kubernetes Secret؛
- اشتباهات Interoperability (تعامل‌پذیری)، Charset (مجموعه نویسه) و Padding؛
- امنیت: آنچه Base64 **نمی‌دهد**؛
- الگوریتم، Streaming (جریانی)، Performance (کارایی) و پیاده‌سازی صحیح؛
- مقایسه با Hex، Base32، Base58، Base85 و Percent-encoding.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- طراحی Cipher (رمز) و پروتکل‌های رمزنگاری؛
- شکستن JWT Signature (امضا) یا Padding Oracle در CBC؛
- پیاده‌سازی SIMD اختصاصی برای یک CPU خاص؛
- جزئیات کامل Unicode فراتر از UTF-8 در حد نیاز Encode.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [پیش‌نیازها: Bit، Byte، متن و دودویی](01-prerequisites-bits-bytes-and-text.md)
2. [Encoding در برابر Encryption و دلیل وجود Base64](02-encoding-vs-encryption-and-why-base64.md)
3. [Base64 چیست: Alphabet، گروه‌بندی ۶بیتی و Padding](03-what-is-base64-alphabet-and-padding.md)
4. [Encode و Decode دستی با مثال کامل](04-hand-encoding-and-decoding.md)

خروجی این سطح: می‌توانید بایت را از متن جدا کنید، Encoding را با Encryption اشتباه نگیرید، و یک رشتهٔ کوتاه را روی کاغذ به Base64 تبدیل و برگردانید.

### سطح دوم: Daily Use (کاربری روزمره)

5. [ابزارهای CLI و API زبان‌ها](05-cli-and-language-apis.md)
6. [فایل، Stream و ایمنی دادهٔ دودویی](06-files-streams-and-binary-safety.md)
7. [RFC 4648، MIME، PEM و URL-safe](07-rfc4648-mime-pem-and-url-safe.md)
8. [وب و HTTP: Data URI و Basic Authentication](08-web-http-data-uri-and-basic-auth.md)

خروجی این سطح: Encode/Decode را روی سیستم خود اجرا می‌کنید، گونهٔ درست را انتخاب می‌کنید، و می‌دانید شکست خط، Padding و Binary Mode کجا خطا می‌سازند.

### سطح سوم: Intermediate (میانی)

9. [JWT، گواهی PEM، Kubernetes و قالب‌های واقعی](09-jwt-pem-k8s-and-real-world-formats.md)
10. [اشتباهات تعامل‌پذیری، Charset و Padding](10-interop-mistakes-charset-and-padding.md)

خروجی این سطح: یک JWT را بدون ابزار جادویی می‌خوانید، Secret کوبرنتیز را رمز نمی‌پندارید، و خطاهای «رشته خراب شد» را به Charset، گونه یا Padding نسبت می‌دهید.

### سطح چهارم: Advanced (پیشرفته)

11. [امنیت، مدل تهدید و سوءتفاهم‌ها](11-security-threat-model-and-misconceptions.md)
12. [جزئیات داخلی الگوریتم، Streaming و کارایی](12-algorithm-internals-streaming-and-performance.md)

خروجی این سطح: Threat Model (مدل تهدید) برای «راز Base64شده» می‌نویسید، Canonical Encoding (کدگذاری کانونی) را می‌شناسید، و هزینهٔ حافظه و نسبت انبساط را محاسبه می‌کنید.

### سطح پنجم: Expert (تخصصی)

13. [خانوادهٔ Encodingها: Hex، Base32، Base58، Base85](13-related-encodings-hex-base32-base58-base85.md)
14. [پیاده‌سازی Encoder/Decoder صحیح](14-implementing-a-correct-encoder-decoder.md)
15. [آزمایشگاه‌های عملی و پروژه‌های سطح Expert](15-hands-on-labs-and-expert-projects.md)
16. [مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها](16-reference-glossary-and-checklists.md)

فصل ۱۵ مسیر اجرای آموخته‌ها با شواهد است. فصل ۱۶ برای مراجعهٔ سریع طراحی شده و جای مطالعهٔ مفهومی فصل‌های قبل را نمی‌گیرد.

## ۴. مسیرهای پیشنهادی مطالعه

### مسیر کامل از صفر

فصل‌های ۱ تا ۱۶ را به‌ترتیب بخوانید. پس از فصل ۴ یک Encode دستی انجام دهید؛ پس از فصل ۵ همان مثال را با ابزار سیستم تکرار کنید. فرمان‌ها را صرفاً Copy/Paste (کپی و اجرا) نکنید؛ پیش از اجرا بتوانید ورودی بایتی، گونهٔ Alphabet و وجود Padding را توضیح دهید.

### مسیر Developer (توسعه‌دهنده)

`01 → 03 → 04 → 05 → 07 → 08 → 09 → 10 → 15 → 16`

اگر با Bit/Byte راحت هستید از فصل ۳ شروع کنید؛ فصل ۲ را حذف نکنید اگر هنوز Encoding را با Encryption یکی می‌دانید.

### مسیر Web / API

`01 → 03 → 05 → 07 → 08 → 09 → 10 → 11 → 16`

تمرکز روی Data URI، Basic Auth، JSON و JWT.

### مسیر Security Engineer (مهندس امنیت)

`02 → 03 → 07 → 09 → 11 → 12 → 14 → 15 → 16`

Threat Model را پیش از قضاوت دربارهٔ «دادهٔ Base64شده در Log» بنویسید.

### مسیر عیب‌یابی سریع

ابتدا [فصل ۱۰](10-interop-mistakes-charset-and-padding.md) و Decision Tree (درخت تصمیم) [فصل ۱۶](16-reference-glossary-and-checklists.md) را ببینید؛ سپس بر اساس نشانه:

- خروجی با `+` یا `/` در URL خراب می‌شود: فصل ۷؛
- `atob` در مرورگر خطا می‌دهد: فصل‌های ۵ و ۱۰؛
- JWT Decode نمی‌شود: فصل‌های ۷ و ۹؛
- فایل باینری پس از رفت‌وبرگشت خراب است: فصل ۶؛
- کسی می‌گوید «با Base64 رمز شده»: فصل‌های ۲ و ۱۱؛
- PEM یا گواهی خوانده نمی‌شود: فصل‌های ۷ و ۹.

## ۵. روش استفاده از مثال‌ها

مثال‌ها باید با همان ابزار و نسخهٔ محلی تطبیق داده شوند:

```bash
python -c "import base64; print(base64.b64encode(b'foo'))"
```

در PowerShell:

```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("foo"))
```

قاعدهٔ ثابت مثال‌ها:

1. ابتدا مشخص کنید ورودی **بایت** است یا **متن**.
2. اگر متن است، Charset را نام ببرید؛ پیش‌فرض این مجموعه UTF-8 است.
3. گونهٔ Alphabet را نام ببرید: standard یا url-safe.
4. بگویید Padding هست یا عمداً حذف شده.
5. Decode را با همان فرض‌ها انجام دهید، نه با حدس.

## ۶. اصولی که در تمام فصل‌ها ثابت‌اند

- Base64 محرمانگی، تمامیت و اصالت نمی‌دهد.
- Decode(Encode(x)) باید دقیقاً همان بایت‌های x را برگرداند؛ نه «تقریباً همان متن».
- متن فارسی را مستقیم به Base64 نسپارید مگر UTF-8 (یا Charset صریح دیگری) را مشخص کرده باشید.
- `+`، `/` و `=` در URL، نام فایل و بعضی قالب‌ها معنای ویژه دارند؛ Base64url برای همین ساخته شده است.
- شکست خط (۷۶ نویسه در MIME، ۶۴ در PEM) بخشی از بعضی پروفایل‌هاست، نه تزئین.
- Library (کتابخانه)های زبان در رفتار Whitespace (فضای خالی)، Padding ناقص و نویسهٔ نامعتبر یکسان نیستند.
- Kubernetes Secret در etcd به‌صورت پیش‌فرض فقط Base64 است، نه Encryption at Rest مگر تنظیم جداگانه.
- Payload در JWT برای هر دارنده‌ی Token خوانا است.

## ۷. معیار رسیدن به سطح Expert

پس از پایان این مجموعه، فرد باید بتواند:

- مسیر ۳ بایت → ۴ نویسه را بیت‌به‌بیت روی کاغذ نشان دهد؛
- Encoding، Encryption، Hashing و Compression را با یک مثال از هم جدا کند؛
- میان standard، url-safe، MIME wrap و PEM یکی را آگاهانه انتخاب کند؛
- JWT Header و Payload را Decode کند و توضیح دهد Signature چیز دیگری است؛
- علت خراب‌شدن یک رشته را به Charset، Padding، Alphabet یا Binary Mode نسبت دهد؛
- محاسبه کند خروجی چند بایت است: `4 * ceil(n / 3)`؛
- Canonical Encoding و بیت‌های اضافی در موقعیت Padding را توضیح دهد؛
- Encoder/Decoder را با Test Vectorهای RFC 4648 بیازماید؛
- برای «راز در Log به‌شکل Base64» یک حکم امنیتی قابل دفاع بدهد؛
- Hex، Base32، Base58 و Base85 را بر اساس محدودیت کانال انتخاب کند.

Expert بودن به معنی حفظ‌کردن جدول Alphabet نیست؛ یعنی توانایی جداکردن بایت از نویسه، انتخاب پروفایل درست، و ردکردن ادعای امنیتی بی‌اساس.

## ۸. محیط آزمایش پیشنهادی

حداقل یکی از این‌ها کافی است:

- Python 3 با ماژول استاندارد `base64`؛
- PowerShell با `[Convert]::ToBase64String`؛
- `openssl base64`؛
- مرورگر با DevTools برای `btoa` / `atob` و محدودیت‌هایشان.

دادهٔ آزمایش باید ساختگی باشد. Token واقعی، Private Key و رمز عبور Production را در مثال‌ها نگذارید.

برای شروع عملی به [فصل ۱۵](15-hands-on-labs-and-expert-projects.md) بروید. اگر هنوز Bit و Byte برایتان مبهم است، از [فصل ۱](01-prerequisites-bits-bytes-and-text.md) آغاز کنید.

## ۹. قرارداد نگارشی مجموعه

- اصطلاح انگلیسی در نخستین کاربرد مهم با توضیح فارسی آمده است.
- بلوک فرمان‌ها و کد چپ‌به‌راست است.
- مثال‌ها ممکن است نیازمند جایگزینی مسیر فایل، Charset و گونهٔ Alphabet باشند.
- «استاندارد» یعنی Alphabet RFC 4648 با `+` و `/` و Padding با `=`، مگر خلافش گفته شود.
- RFC رفتار را توصیف می‌کند؛ رفتار واقعی Library را باید با آزمایش روی همان نسخه سنجید.

## ۱۰. نقطهٔ شروع

اگر با بیت، بایت و تفاوت متن/دودویی آشنا نیستید، از [فصل ۱](01-prerequisites-bits-bytes-and-text.md) آغاز کنید.

اگر فقط می‌خواهید امروز یک رشته را Encode کنید، [فصل ۵](05-cli-and-language-apis.md) را بخوانید؛ اما پیش از استفادهٔ عملیاتی، فصل‌های ۲ و ۱۱ را کنار نگذارید: Base64 راز را پنهان نمی‌کند.
