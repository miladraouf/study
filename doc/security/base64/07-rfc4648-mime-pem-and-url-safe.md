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

# RFC 4648، MIME، PEM و URL-safe

این فصل گونه‌های واقعی Base64 را از هم جدا می‌کند: Alphabet، Padding، شکست خط و محل استفاده.

**پیش‌نیاز فصل:** [فصل ۳](03-what-is-base64-alphabet-and-padding.md) و [فصل ۵](05-cli-and-language-apis.md).

**خروجی پایان فصل:** برای هر سناریو می‌توانید بگویید standard است، url-safe، MIME wrap، یا PEM؛ و Decoder مناسب را انتخاب کنید.

---

**قبلی:** [فایل و Stream](06-files-streams-and-binary-safety.md) | **بعدی:** [وب و HTTP](08-web-http-data-uri-and-basic-auth.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [یک الگوریتم، چند پروفایل](#۲-یک-الگوریتم-چند-پروفایل)
3. [RFC 4648 استاندارد](#۳-rfc-4648-استاندارد)
4. [Base64url](#۴-base64url)
5. [MIME طبق RFC 2045](#۵-mime-طبق-rfc-2045)
6. [PEM و خطوط ۶۴تایی](#۶-pem-و-خطوط-۶۴تایی)
7. [Padding اختیاری](#۷-padding-اختیاری)
8. [جدول تصمیم](#۸-جدول-تصمیم)
9. [تبدیل بین گونه‌ها](#۹-تبدیل-بین-گونهها)
10. [مثال‌های عملی](#۱۰-مثالهای-عملی)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- Alphabet استاندارد را از url-safe تشخیص دهید؛
- ۷۶ نویسهٔ MIME را از ۶۴ نویسهٔ PEM جدا کنید؛
- Padding حذف‌شده را بازیابی کنید؛
- بگویید چرا یک Library یک رشته را می‌پذیرد و دیگری رد می‌کند.

## ۲. یک الگوریتم، چند پروفایل

گروه‌بندی ۶بیتی در همهٔ گونه‌ها یکی است. آنچه عوض می‌شود:

| محور | گزینه‌ها |
|---|---|
| Alphabet | `+/` یا `-_` |
| Padding | اجباری، اختیاری، حذف‌شده |
| Wrap | هیچ، ۷۶، ۶۴، یا عرض دیگر |
| Alphabet کمکی | Header PEM، پیشوند Data URI |
| سخت‌گیری Decode | رد نویسهٔ بد، نادیده‌گرفتن whitespace |

اگر دو سیستم «هر دو Base64» بگویند و داده خراب شود، معمولاً یکی از این محورها فرق دارد، نه اینکه ریاضی عوض شده باشد.

## ۳. RFC 4648 استاندارد

بخش ۴ RFC 4648:

- Alphabet: `A–Za–z0–9+/`
- Padding با `=` تا طول مضرب ۴
- بدون الزام شکست خط در خود Base64 خام
- خروجی Canonical توصیه می‌شود

این همان چیزی است که `base64.b64encode` در Python و `[Convert]::ToBase64String` تولید می‌کنند.

RFC 4648 همچنین Base32 و Base16 (Hex) را تعریف می‌کند؛ مقایسه در [فصل ۱۳](13-related-encodings-hex-base32-base58-base85.md).

## ۴. Base64url

بخش ۵ RFC 4648، نام رایج: **Base64url**.

جایگزینی:

```text
+   →   -
/   →   _
```

چرا:

- `+` در query string اغلب به فاصله تبدیل می‌شود؛
- `/` در مسیر URL و بعضی فایل‌سیستم‌ها جداکننده است؛
- `=` در query به‌معنی جداکنندهٔ جفت‌کلید است.

JWT، بعضی توکن‌های OAuth، و نام فایل‌های ابری از Base64url استفاده می‌کنند.

تولید در Python:

```python
import base64
print(base64.urlsafe_b64encode(bytes([0xFB])))      # +/ در استاندارد → -_ در url-safe
print(base64.standard_b64encode(bytes([0xFB])))
```

`0xFB` یک بایت با بیت‌هایی است که Index 62 و 63 را درگیر می‌کند؛ برای دیدن تفاوت Alphabet مناسب است.

## ۵. MIME طبق RFC 2045

پیوست ایمیل:

- همان Alphabet استاندارد `+/`؛
- خطوط حداکثر **۷۶** نویسه؛
- جداکنندهٔ خط CRLF در پروتکل ایمیل؛
- Headerهایی مثل `Content-Transfer-Encoding: base64`.

GNU `base64` بدون `-w 0` اغلب همین روح ۷۶ نویسه را دارد.

Decoder ایمیل باید newline را نادیده بگیرد. Decoder سخت‌گیر JSON نباید انتظار newline داشته باشد.

بدنهٔ MIME ممکن است علاوه بر Base64، Quoted-Printable باشد؛ آن Encoding دیگری است.

## ۶. PEM و خطوط ۶۴تایی

فایل گواهی و کلید:

```text
-----BEGIN CERTIFICATE-----
MIIDazCCAlOgAwIBAgIU...
...
-----END CERTIFICATE-----
```

ویژگی‌ها:

- Alphabet استاندارد؛
- خطوط **۶۴** نویسه (سنت PEM، نه ۷۶ MIME)؛
- یک یا چند بلوک BEGIN/END؛
- گاهی Label متفاوت: `CERTIFICATE`، `PRIVATE KEY`، `RSA PUBLIC KEY`.

برای Decode:

1. خطوط BEGIN/END را حذف کنید؛
2. newlineها را حذف کنید؛
3. باقی را Base64 استاندارد Decode کنید.

OpenSSL این کار را خودش می‌کند. کپی خام بدنه بدون حذف Header به `FromBase64String` خطا می‌دهد چون `-` در `-----BEGIN` نویسهٔ url-safe هم نیست؛ پنج خط تیره Alphabet استاندارد هم نیست.

## ۷. Padding اختیاری

طول Base64 استاندارد همیشه مضرب ۴ است:

```text
n_b64 % 4 == 0
```

اگر Padding حذف شود:

| `len % 4` | معنا |
|---|---|
| 0 | یا کامل است یا خالی؛ اگر داده بدون `=` هم می‌تواند معتبر باشد |
| 1 | نامعتبر (باقی‌ماندهٔ ۱ هیچ‌گاه از Encode سالم نمی‌آید) |
| 2 | دو نویسهٔ داده؛ `==` کم است |
| 3 | سه نویسهٔ داده؛ `=` کم است |

بازیابی:

```python
def add_pad(s: str) -> str:
    return s + ("=" * ((4 - len(s) % 4) % 4))
```

JWT Padding ندارد. اگر `atob` یا `FromBase64String` روی بخش JWT خطا داد، اول url-safe را به استاندارد برگردانید، بعد Padding اضافه کنید.

حذف Padding برای Encode فقط وقتی مجاز است که طرف مقابل همان قرارداد را دارد. در API عمومی، Padding را نگه دارید مگر مشخصات قالب خلافش را بگوید.

## ۸. جدول تصمیم

| سناریو | گونه | Wrap | Padding |
|---|---|---|---|
| JSON فیلد باینری | استاندارد | خیر | بله |
| Data URI تصویر | استاندارد | خیر | بله |
| HTTP Basic Auth | استاندارد | خیر | بله |
| JWT | url-safe | خیر | خیر |
| پیوست ایمیل | MIME | ۷۶ | بله |
| گواهی `.pem` / `.crt` | PEM | ۶۴ + Header | بله |
| نام فایل / URL path | url-safe | خیر | معمولاً خیر |
| Kubernetes Secret YAML | استاندارد | خیر | بله |

جزئیات JWT، PEM و Kubernetes در [فصل ۹](09-jwt-pem-k8s-and-real-world-formats.md). وب و Basic Auth در [فصل ۸](08-web-http-data-uri-and-basic-auth.md).

## ۹. تبدیل بین گونه‌ها

از url-safe به استاندارد:

```python
def url_to_std(s: str) -> str:
    t = s.replace("-", "+").replace("_", "/")
    return t + ("=" * ((4 - len(t) % 4) % 4))
```

از استاندارد به url-safe بدون Padding:

```python
def std_to_url_nopad(s: str) -> str:
    return s.rstrip("=").replace("+", "-").replace("/", "_")
```

از MIME/PEM به خام:

- Header را بردارید؛
- `\r` و `\n` و فاصله را حذف کنید؛
- سپس Decode استاندارد.

این تبدیل‌ها Alphabet را عوض می‌کنند نه بایت نهایی را — اگر از اول همان داده بوده باشند.

## ۱۰. مثال‌های عملی

شناسایی با چشم:

```text
SGVsbG8=                    استاندارد، تک‌خط
SGVsb-8                     نه استاندارد (اگر - از url-safe باشد)
eyJhbGciOiJIUzI1NiJ9        JWT-like، بدون =، url-safe محتمل
-----BEGIN                  PEM، هنوز Base64 خالص نیست
```

Python: Encode هر سه سبک برای یک بایت:

```python
import base64
b = bytes([255])
print("std ", base64.b64encode(b))
print("url ", base64.urlsafe_b64encode(b))
print("mime", base64.encodebytes(b))  # wrap MIMEگونه
```

`encodebytes` خط جدید انتهایی هم می‌گذارد.

## ۱۱. خطاهای رایج

- **Decode JWT با `b64decode` استاندارد:** `-` و `_` و نبود `=` خطا یا نتیجهٔ غلط می‌دهد.
- **فرض اینکه همهٔ ابزارها ۷۶تایی wrap می‌کنند:** .NET و Python `b64encode` معمولاً تک‌خط‌اند.
- **یکی‌دانستن PEM و MIME:** ۶۴ در برابر ۷۶، به‌علاوهٔ BEGIN/END.
- **جایگزین کردن فقط `+` و فراموش کردن `/`:** نیمی از Alphabet خراب می‌ماند.
- **اضافه کردن `===`:** حداکثر دو `=`؛ سه تا نامعتبر است.

## ۱۲. تمرین

1. بایت `[0xFB, 0xEF]` را standard و url-safe Encode کنید و دو خروجی را کنار هم بگذارید.
2. یک رشتهٔ url-safe بدون Padding بسازید؛ با `FromBase64String` مستقیم Decode کنید (شکست)، سپس با تبدیل فصل Decode کنید (موفقیت).
3. خروجی `base64.encodebytes` را با `b64encode` برای ورودی ۱۰۰ بایتی مقایسه کنید؛ newlineها را بشمارید.
4. یک گواهی PEM نمونه (خودامضا یا فایل آزمایشی) باز کنید؛ عرض خطوط بدنه را بشمارید.
5. برای هر ردیف جدول تصمیم، یک جمله بنویسید که اگر گونه اشتباه انتخاب شود چه خطای قابل مشاهده‌ای می‌آید.

## ۱۳. جمع‌بندی

الگوریتم ۶بیتی ثابت است؛ پروفایل عوض می‌شود. RFC 4648 استاندارد و Base64url را تعریف می‌کند. MIME روی ۷۶ نویسه و ایمیل است. PEM روی ۶۴ نویسه و Header کلید/گواهی است. JWT url-safe و بدون Padding است. عیب‌یابی یعنی تشخیص پروفایل، نه حدس Alphabet از روی شانس.

**قبلی:** [فایل و Stream](06-files-streams-and-binary-safety.md) | **بعدی:** [وب و HTTP](08-web-http-data-uri-and-basic-auth.md)
