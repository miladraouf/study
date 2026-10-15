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

# امنیت، مدل تهدید و سوءتفاهم‌ها

این فصل Base64 را از دید Security Engineer بررسی می‌کند: چه حفاظتی می‌دهد، چه نمی‌دهد، و سوءتفاهم‌های رایج در کد و عملیات.

**پیش‌نیاز فصل:** [فصل ۲](02-encoding-vs-encryption-and-why-base64.md) و [فصل ۹](09-jwt-pem-k8s-and-real-world-formats.md).

**خروجی پایان فصل:** برای یک «راز Base64شده» Threat Model می‌نویسید و کنترل جایگزین پیشنهاد می‌کنید.

---

**قبلی:** [اشتباهات تعامل‌پذیری](10-interop-mistakes-charset-and-padding.md) | **بعدی:** [جزئیات داخلی الگوریتم](12-algorithm-internals-streaming-and-performance.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [دارایی و مهاجم](#۲-دارایی-و-مهاجم)
3. [آنچه Encoding تضمین نمی‌کند](#۳-آنچه-encoding-تضمین-نمیکند)
4. [Obfuscation در برابر کنترل امنیتی](#۴-obfuscation-در-برابر-کنترل-امنیتی)
5. [JWT، Basic Auth و Secretها](#۵-jwt-basic-auth-و-secretها)
6. [نشت از Log، URL و Image Layer](#۶-نشت-از-log-url-و-image-layer)
7. [Decode و تزریق](#۷-decode-و-تزریق)
8. [تمامیت، Canonical و Parser](#۸-تمامیت-canonical-و-parser)
9. [حجم به‌عنوان Side Channel ضعیف](#۹-حجم-بهاعنوان-side-channel-ضعیف)
10. [چک‌لیست تصمیم](#۱۰-چکلیست-تصمیم)
11. [مثال‌های عملی دفاعی](#۱۱-مثالهای-عملی-دفاعی)
12. [خطاهای رایج](#۱۲-خطاهای-رایج)
13. [تمرین](#۱۳-تمرین)
14. [جمع‌بندی](#۱۴-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- محرمانگی، تمامیت و اصالت را برای یک رشتهٔ Base64 جداگانه رد یا اثبات کنید؛
- Obfuscation (مبهم‌سازی) را از کنترل امنیتی تفکیک کنید؛
- محل نشت Token و PEM را در مسیر عملیاتی نام ببرید؛
- Decode را مثل هر ورودی خارجی اعتبارسنجی کنید.

## ۲. دارایی و مهاجم

پیش از قضاوت «امن است»، دو سؤال:

1. دارایی چیست؟ پسورد، کلید خصوصی، ادعای JWT، تصویر عمومی، پیوست ایمیل؟
2. مهاجم چه می‌بیند؟ پاسخ HTTP، مخزن Git، etcd، لاگ مرورگر، اسکرین‌شات؟

Base64 فقط شکل دارایی را عوض می‌کند. اگر مهاجم همان رشته را ببیند، دارایی Encodingشده را دیده است.

مدل حداقلی:

| دارایی | اگر فقط Base64 باشد | کنترل واقعی |
|---|---|---|
| رمز عبور | خواندنی پس از Decode | KDF + ذخیرهٔ Hash، یا Password Manager، TLS در حمل |
| کلید خصوصی | خواندنی | فایل محدود، HSM/KMS، Passphrase روی PEM |
| ادعای هویت | خواندنی در JWT | Signature و اعتبارسنجی سمت سرور |
| تصویر عمومی | مسئلهٔ امنیت نیست | Cache، حجم، حریم خصوصی جدا |

## ۳. آنچه Encoding تضمین نمی‌کند

از فصل ۲ به زبان تهدید:

- **Confidentiality:** Alphabet عمومی است. هیچ رازی در الگوریتم نیست.
- **Integrity:** تغییر یک نویسه بایت دیگری می‌سازد؛ Decoder «خراب‌کاری» را از «دادهٔ دیگر» تشخیص نمی‌دهد مگر لایهٔ MAC/امضا باشد.
- **Authenticity:** هر کسی می‌تواند `SGVsbG8=` بسازد و بگوید از شماست.
- **Non-repudiation:** وجود ندارد.
- **Authorization:** خواندن Payload JWT به معنی اجازه نیست.

TLS، Disk Encryption، KMS و Signature روی لایه‌های دیگر می‌نشینند. Base64 کنار آن‌ها برای حمل متنی است، جایگزین آن‌ها نیست.

## ۴. Obfuscation در برابر کنترل امنیتی

مبهم‌سازی هزینهٔ نگاه اول را کمی بالا می‌برد و هزینهٔ مهاجم جدی را تقریباً صفر می‌گذارد. Base64 حتی مبهم‌سازی ضعیفی است: ابزار Decode در هر سیستم‌عامل هست.

نشانهٔ Obfuscation در کد:

- نام تابع `encryptPassword` که داخلش فقط `b64encode` است؛
- کامنت «برای امنیت Base64 شد»؛
- ذخیرهٔ API Key فقط با Encode در کلاینت موبایل.

کنترل واقعی قابل اندازه‌گیری است: چه کلیدی لازم است، کجا نگه داشته می‌شود، Rotation چیست، اگر لاگ لو رفت چه می‌شود.

قاعدهٔ Review: اگر بدون کلید و بدون بررسی امضا بتوان اصل را برگرداند، آن خط را در مدل تهدید «عمومی پس از مشاهدهٔ رشته» ثبت کنید.

## ۵. JWT، Basic Auth و Secretها

**JWT:** Payload را محرمانه فرض نکنید. حتی `sub` و شماره تلفن داخل Token در هر Proxy لاگ‌کننده دیده می‌شود. برای دادهٔ حساس داخل Token از JWE یا ندادن آن داده به Token استفاده می‌شود.

**Basic Auth:** Decode همان رمز است. کنترل = TLS + محدودیت ارسال + عدم لاگ Header.

**Kubernetes Secret:** کنترل = RBAC + (در صورت پیکربندی) Encryption at Rest + عدم Commit مانیفست + محدودسازی `kubectl get`. خود فیلد `data` کنترل نیست.

**PEM بدون Passphrase:** فایل = کلید. مجوز فایل‌سیستم و عدم ورود به Image لایهٔ واقعی‌اند.

## ۶. نشت از Log، URL و Image Layer

رشتهٔ Base64 «بی‌خطر به نظر رسیدن» باعث می‌شود در جاهایی گذاشته شود که متن خام را نمی‌گذاشتند:

- Query string: در Access Log وب‌سرور می‌ماند؛
- Header Authorization: در Debug سطح بالا چاپ می‌شود؛
- متغیر محیط Encodeشده در `docker inspect` و CI log؛
- Screenshot داشبورد که JWT را نشان می‌دهد؛
- پیام خطا که ورودی Encodeشده را برمی‌گرداند.

دفاع:

- Redaction در لاگ برای الگوی JWT (`eyJ` در آغاز)، PEM (`BEGIN PRIVATE`) و `Basic `؛
- Token در URL نگذارید؛
- Secret را در Build-arg نپزید؛ از Mount زمان اجرا یا Secret manager استفاده کنید.

الگوی `eyJ` تضمین JWT نیست اما برای هشدار لاگ مفید است.

## ۷. Decode و تزریق

Base64 ورودی را «امن» نمی‌کند. پس از Decode، بایت‌ها همان ورودی مهاجم‌اند.

اگر برنامه:

- Decode کند و در SQL رشته بچسباند؛
- Decode کند و به Shell بدهد؛
- Decode کند و مسیر فایل بسازد؛
- Decode کند و HTML بدون Escape چاپ کند؛

همان کلاس آسیب‌پذیری‌های تزریق برقرار است. Encoding یک لایهٔ حمل است، نه Sanitization (پاک‌سازی).

دفاع: پس از Decode مثل هر ورودی خارجی رفتار کنید — Parameterized Query، عدم ارسال به Shell، Allowlist مسیر، Encode خروجی برای HTML.

Decoder باید طول و نویسه را محدود کند تا رشتهٔ غول‌پیکر حافظه را تمام نکند (۴/۳ انبساط را هم در سقف حساب کنید).

## ۸. تمامیت، Canonical و Parser

دو Parser متفاوت ممکن است یک رشتهٔ غیرکانونی را دو جور Decode کنند. این برای امضا خطرناک است: امضا روی بایت Decodeشده است یا روی رشتهٔ Encodeشده؟

در طراحی پروتکل:

- مشخص کنید چه چیزی امضا می‌شود: بایت خام، یا رشتهٔ Base64 کانونی؛
- Encoder باید کانونی تولید کند (بیت Padding صفر، Alphabet واحد، بدون whitespace اضافه)؛
- Decoder امضا باید سخت‌گیر باشد.

این همان کلاس مشکل «Parser mismatch» است که در قالب‌های پیچیده‌تر هم دیده می‌شود. جزئیات بیت در [فصل ۱۲](12-algorithm-internals-streaming-and-performance.md).

## ۹. حجم به‌عنوان Side Channel ضعیف

طول خروجی `4*ceil(n/3)` طول ورودی را با دقت حدود ۳ بایت فاش می‌کند. برای پسورد کوتاه، طول Encodeشده طول رمز را تقریباً لو می‌دهد.

این معمولاً تهدید اصلی نیست، اما:

- Padding رمزنگاری (در لایهٔ Cipher) برای پنهان کردن طول است؛ Padding Base64 آن کار را نمی‌کند؛
- مقایسهٔ طول پیام‌های Encodeشده در ترافیک می‌تواند در سناریوهای خاص اطلاعات بدهد.

اگر طول باید پنهان بماند، Encoding متنی راه‌حل نیست.

## ۱۰. چک‌لیست تصمیم

وقتی در طراحی «بگذار Base64 کنیم» می‌شنوید:

1. هدف سازگاری کانال است یا پنهان‌سازی؟
2. چه کسی رشته را می‌بیند؟
3. اگر فردا در GitHub Paste شد، چه باید Rotate شود؟
4. آیا TLS/KMS/MAC/امضا جدا وجود دارد؟
5. آیا پس از Decode ورودی اعتبارسنجی می‌شود؟
6. آیا لاگ و URL این رشته را تکثیر می‌کنند؟

اگر پاسخ ۱ «پنهان‌سازی» است، طرح را عوض کنید نه Alphabet را.

## ۱۱. مثال‌های عملی دفاعی

نام‌گذاری صادقانه:

```python
# غلط
def encrypt(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")

# درست
def to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")
```

سقف طول پیش از Decode:

```python
import base64

MAX_B64_CHARS = 1024 * 1024  # مثال

def decode_limited(s: str) -> bytes:
    if len(s) > MAX_B64_CHARS:
        raise ValueError("input too large")
    return base64.b64decode(s, validate=True)
```

تشخیص JWT در لاگ برای Redaction (تقریبی):

```python
def redact(s: str) -> str:
    if s.startswith("eyJ") and s.count(".") == 2:
        return "[jwt-redacted]"
    if s.startswith("-----BEGIN"):
        return "[pem-redacted]"
    return s
```

این توابع جایگزین SIEM نیستند؛ نمونهٔ سیاست‌اند.

## ۱۲. خطاهای رایج

- **Encrypt نامیدن Encode در API عمومی.**
- **اتکا به «کاربر عادی Decode بلد نیست».**
- **گذاشتن کلید در کلاینت با Encode.**
- **اعتماد به Payload JWT بدون Signature.**
- **فرض اینکه HTTPS دیگر لاگ سرور مهم نیست.**
- **Sanitizer پنداشتن Base64.**

## ۱۳. تمرین

1. یک PR فرضی با تابع `encrypt` که فقط Base64 می‌کند بنویسید؛ کامنت Review خود را ثبت کنید.
2. Threat Model سه خطی برای Secret کوبرنتیز بدون Encryption at Rest بنویسید: دارایی، مهاجم، اثر.
3. سه محل در pipeline خودتان (یا فرضی) نام ببرید که JWT ممکن است نشت کند.
4. توضیح دهید چرا Decode + چسباندن به SQL از نظر کلاس آسیب‌پذیری با ورودی متن خام یکی است.
5. برای ذخیرهٔ API Key در سرور، به‌جای Base64 سه کنترل واقعی فهرست کنید.

## ۱۴. جمع‌بندی

Base64 کنترل امنیتی نیست؛ قرارداد نمایش است. تهدید از جایی شروع می‌شود که رشته دیده شود. JWT خواناست، Basic Auth رمز را حمل می‌کند، Secret کوبرنتیز پیش‌فرض Encode است، و Decode ورودی را پاک نمی‌کند. نام‌گذاری صادقانه، TLS/KMS/امضا، محدودیت لاگ و اعتبارسنجی پس از Decode پاسخ‌های مهندسی‌اند.

**قبلی:** [اشتباهات تعامل‌پذیری](10-interop-mistakes-charset-and-padding.md) | **بعدی:** [جزئیات داخلی الگوریتم](12-algorithm-internals-streaming-and-performance.md)
