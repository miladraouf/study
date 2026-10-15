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

# مرجع فرمان‌ها، واژه‌نامه و چک‌لیست‌ها

این فصل برای مراجعهٔ سریع است، نه جایگزینی فصل‌های مفهومی.

**پیش‌نیاز:** مطالعهٔ مسیر متناسب از [فهرست مجموعه](00-README.md).

**کاربرد:** عیب‌یابی، انتخاب پروفایل، یادآوری فرمول و واژگان.

---

**قبلی:** [آزمایشگاه‌ها](15-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

## فهرست مطالب

1. [فرمول‌ها](#۱-فرمولها)
2. [Alphabet](#۲-alphabet)
3. [Test Vectorهای RFC 4648](#۳-test-vectorهای-rfc-4648)
4. [فرمان‌ها و API](#۴-فرمانها-و-api)
5. [جدول پروفایل](#۵-جدول-پروفایل)
6. [درخت تصمیم عیب‌یابی](#۶-درخت-تصمیم-عیبیابی)
7. [چک‌لیست Encode](#۷-چکلیست-encode)
8. [چک‌لیست امنیت](#۸-چکلیست-امنیت)
9. [واژه‌نامه](#۹-واژهنامه)
10. [پیوند فصل‌ها](#۱۰-پیوند-فصلها)

## ۱. فرمول‌ها

```text
out_len = 4 * ceil(n / 3) = 4 * ((n + 2) // 3)   برای n>0؛ n=0 → 0

n mod 3 = 0 → بدون =
n mod 3 = 1 → ==
n mod 3 = 2 → =

انبساط ≈ 4/3 ≈ +33.3%

بازیابی Padding:
pad = (4 - len(s) % 4) % 4
```

۲۴ بیت = ۳ بایت = ۴ گروه ۶بیتی.

## ۲. Alphabet

استاندارد RFC 4648:

```text
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/
```

```text
Index 62 = +
Index 63 = /
Padding  = =
```

url-safe:

```text
+ → -
/ → _
```

## ۳. Test Vectorهای RFC 4648

| ورودی | خروجی |
|---|---|
| `""` | `""` |
| `f` | `Zg==` |
| `fo` | `Zm8=` |
| `foo` | `Zm9v` |
| `foob` | `Zm9vYg==` |
| `fooba` | `Zm9vYmE=` |
| `foobar` | `Zm9vYmFy` |

آموزشی این مجموعه: `Man` → `TWFu`، `Ma` → `TWE=`، `M` → `TQ==`، `Hello` → `SGVsbG8=`.

## ۴. فرمان‌ها و API

### Python

```python
import base64
base64.b64encode(b"Man")                          # b'TWFu'
base64.b64decode(b"TWFu", validate=True)
base64.urlsafe_b64encode(data)
base64.urlsafe_b64decode(data)
base64.encodebytes(data)                          # wrap MIMEگونه
```

متن:

```python
base64.b64encode(text.encode("utf-8")).decode("ascii")
base64.b64decode(s).decode("utf-8")
```

### PowerShell

```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("Man"))
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("TWFu"))
```

فایل بایت:

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("a.bin"))
[IO.File]::WriteAllBytes("b.bin", [Convert]::FromBase64String($s))
```

### GNU / WSL

```bash
printf 'Man' | base64 -w 0
printf 'TWFu' | base64 -d
base64 -w 0 < in.bin > out.b64
base64 -d < out.b64 > in.bin
```

### macOS

```bash
printf 'Man' | base64
printf 'TWFu' | base64 -D
```

### OpenSSL

```bash
printf 'Man' | openssl base64 -A
openssl base64 -d -in out.b64 -out in.bin
```

### Node

```javascript
Buffer.from("Man", "utf8").toString("base64");
Buffer.from("TWFu", "base64").toString("utf8");
Buffer.from("Man", "utf8").toString("base64url");
```

### مرورگر

```javascript
btoa("Man");
atob("TWFu");
// فارسی: TextEncoder + btoa؛ مستقیم btoa("سلام") خطا
```

### Windows certutil

```bat
certutil -encode in.bin out.txt
certutil -decode out.txt in.bin
```

خروجی encode ممکن است Header PEM-مانند داشته باشد.

## ۵. جدول پروفایل

| پروفایل | Alphabet | Padding | Wrap |
|---|---|---|---|
| RFC 4648 raw | `+/` | بله | خیر |
| Base64url | `-_` | اغلب خیر | خیر |
| MIME RFC 2045 | `+/` | بله | ۷۶ |
| PEM | `+/` | بله | ۶۴ + BEGIN/END |
| JWT parts | `-_` | خیر | خیر |
| Data URI | `+/` | بله | خیر |
| HTTP Basic | `+/` | بله | خیر |
| K8s Secret `data` | `+/` | بله | خیر |

## ۶. درخت تصمیم عیب‌یابی

1. `Man` → `TWFu` روی هر دو طرف؟ اگر نه: newline / ابزار / Charset پیش‌فرض. [فصل ۵](05-cli-and-language-apis.md)
2. invalid character: `-_` → url-safe؛ `\n` → wrap؛ `BEGIN` → PEM؛ BOM → ادیتور. [فصل ۷](07-rfc4648-mime-pem-and-url-safe.md) و [فصل ۱۰](10-interop-mistakes-charset-and-padding.md)
3. invalid length: Padding یا بریدگی URL/دیتابیس.
4. Decode موفق، متن خراب: UTF-8 در برابر Latin-1/Windows-1256.
5. فایل Hash ندارد: حالت متنی، CRLF، لولهٔ PowerShell. [فصل ۶](06-files-streams-and-binary-safety.md)
6. فقط در مرورگر: `btoa` و Unicode. [فصل ۵](05-cli-and-language-apis.md)

## ۷. چک‌لیست Encode

- [ ] ورودی `bytes` مشخص است
- [ ] Charset متن UTF-8 نام برده شده
- [ ] پروفایل Alphabet انتخاب شده
- [ ] Padding مطابق طرف مقابل
- [ ] wrap خاموش مگر MIME/PEM
- [ ] بدون BOM هنگام نوشتن فایل متنی
- [ ] پس از Decode، Hash یا برابری بایت

## ۸. چک‌لیست امنیت

- [ ] Encode را Encryption ننامیده‌ام
- [ ] رشته را عمومی پس از مشاهده فرض کرده‌ام
- [ ] JWT Payload را محرمانه فرض نکرده‌ام
- [ ] Basic Auth فقط با TLS
- [ ] Secret کوبرنتیز را در Git نگذاشته‌ام
- [ ] پس از Decode اعتبارسنجی ورودی دارم
- [ ] لاگ Header و Token را Redact می‌کنم
- [ ] سقف طول Decode دارم

جزئیات: [فصل ۱۱](11-security-threat-model-and-misconceptions.md)

## ۹. واژه‌نامه

| اصطلاح | معنی در این مجموعه |
|---|---|
| Alphabet | ۶۴ نویسهٔ نگاشت Index به متن |
| Base64 | Encoding ۶بیتی RFC 4648 با `+/` |
| Base64url | همان الگوریتم با `-_` |
| Binary | دنبالهٔ بایت بدون الزام متن بودن |
| Canonical | Encode یکتا؛ بیت Padding صفر |
| Charset | قرارداد نویسه ↔ بایت (مثلاً UTF-8) |
| Decode | نویسه‌ها → بایت |
| Encode | بایت → نویسه‌ها |
| Encryption | تبدیل نیازمند کلید برای محرمانگی |
| Hashing | اثر انگشت یک‌طرفه |
| MIME | قالب ایمیل؛ Base64 با خطوط ۷۶ |
| Padding | `=` برای رساندن طول به مضرب ۴ |
| PEM | متن BEGIN/END روی DER با خطوط ۶۴ |
| Quartet | چهار نویسهٔ خروجی معادل حداکثر ۳ بایت |
| Sextet | گروه ۶بیتی، مقدار ۰–۶۳ |
| Wrap | شکست خط دوره‌ای در خروجی |

## ۱۰. پیوند فصل‌ها

| موضوع | فصل |
|---|---|
| بیت و بایت | [۰۱](01-prerequisites-bits-bytes-and-text.md) |
| Encode ≠ Encrypt | [۰۲](02-encoding-vs-encryption-and-why-base64.md) |
| مدل ۶بیتی | [۰۳](03-what-is-base64-alphabet-and-padding.md) |
| کار روی کاغذ | [۰۴](04-hand-encoding-and-decoding.md) |
| ابزار | [۰۵](05-cli-and-language-apis.md) |
| فایل | [۰۶](06-files-streams-and-binary-safety.md) |
| گونه‌ها | [۰۷](07-rfc4648-mime-pem-and-url-safe.md) |
| وب | [۰۸](08-web-http-data-uri-and-basic-auth.md) |
| JWT / PEM / K8s | [۰۹](09-jwt-pem-k8s-and-real-world-formats.md) |
| Interop | [۱۰](10-interop-mistakes-charset-and-padding.md) |
| تهدید | [۱۱](11-security-threat-model-and-misconceptions.md) |
| داخلی | [۱۲](12-algorithm-internals-streaming-and-performance.md) |
| Encodingهای مجاور | [۱۳](13-related-encodings-hex-base32-base58-base85.md) |
| پیاده‌سازی | [۱۴](14-implementing-a-correct-encoder-decoder.md) |
| تمرین عملی | [۱۵](15-hands-on-labs-and-expert-projects.md) |

**قبلی:** [آزمایشگاه‌ها](15-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)
