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

# خانوادهٔ Encodingها: Hex، Base32، Base58، Base85

این فصل Base64 را در کنار Encodingهای مجاور می‌گذارد تا انتخاب کانال آگاهانه باشد، نه عادت.

**پیش‌نیاز فصل:** [فصل ۲](02-encoding-vs-encryption-and-why-base64.md) و [فصل ۳](03-what-is-base64-alphabet-and-padding.md).

**خروجی پایان فصل:** برای یک محدودیت کانال (URL، انسان، ایمیل، فضای کم) Encoding مناسب را با دلیل انتخاب می‌کنید.

---

**قبلی:** [جزئیات داخلی الگوریتم](12-algorithm-internals-streaming-and-performance.md) | **بعدی:** [پیاده‌سازی صحیح](14-implementing-a-correct-encoder-decoder.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [محورهای مقایسه](#۲-محورهای-مقایسه)
3. [Hex / Base16](#۳-hex--base16)
4. [Base32](#۴-base32)
5. [Base58 و Base58Check](#۵-base58-و-base58check)
6. [Base85 / Ascii85](#۶-base85--ascii85)
7. [uuencode و Quoted-Printable](#۷-uuencode-و-quoted-printable)
8. [Percent-encoding](#۸-percent-encoding)
9. [جدول انتخاب](#۹-جدول-انتخاب)
10. [مثال‌های عملی](#۱۰-مثالهای-عملی)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- انبساط حجم هر طرح را تخمین بزنید؛
- بگویید چرا Bitcoin از Base58 استفاده کرد نه Base64؛
- Hex را برای Debug و Base64 را برای حمل Bulk جدا کنید؛
- Percent-encoding را با Base64url اشتباه نگیرید.

## ۲. محورهای مقایسه

| محور | سؤال |
|---|---|
| چگالی | چند بیت در هر نویسه؟ |
| Alphabet | آیا `+` `/` `0` `O` `l` `I` دارد؟ |
| انسان | آیا قرار است با صدا یا از روی کاغذ وارد شود؟ |
| کانال | URL، XML، ایمیل، QR، فایل‌سیستم؟ |
| پیچیدگی | آیا پیاده‌سازی در همهٔ زبان‌ها آماده است؟ |
| تمامیت | آیا Checksum توکار دارد؟ |

Base64 روی چگالی و فراگیری پیروز است، روی خواندن انسانی و بعضی URLها می‌بازد.

## ۳. Hex / Base16

هر بایت دو رقم `0-9A-F` (یا کوچک). انبساط **۲×**.

مزایا:

- با چشم بایت را می‌خوانید (`48` = `H`)؛
- Debug، Fingerprint، Dump؛
- Alphabet بی‌خطر برای تقریباً همهٔ کانال‌ها.

معایب:

- حجم دو برابر در برابر ۱٫۳۳ Base64؛
- برای فایل بزرگ اسراف است.

RFC 4648 Base16 را هم تعریف می‌کند. در Python: `b"Man".hex()` → `4d616e`.

وقتی انتخاب کنید که انسان یا لاگ باید بایت را بفهمد، نه وقتی باید ۱ مگابایت تصویر بفرستید.

## ۴. Base32

۵ بیت در هر نویسه، ۳۲ نماد. RFC 4648 Alphabet معمولاً `A–Z` و `2–7`. Padding با `=`.

انبساط ۸/۵ = **۱٫۶**؛ بدتر از Base64، بهتر از Hex.

مزایا:

- بدون حروف کوچک (یا بدون بزرگ، بسته به گونه) → مناسب کیس‌insensitive بودن؛
- بدون `0`/`O`/`I`/`l` در Alphabet استاندارد RFC → خطای شباهت ظاهری نویسه‌ها کمتر از Base64؛
- در OTP (RFC 4648 / کلیدهای TOTP) رایج است.

معایب:

- حجم بیشتر از Base64؛
- کمتر از Base64 همه‌جا آماده است.

گونهٔ Crockford Base32 برای انسان بهینه‌تر است (حذف نمادهای گیج‌کننده). اگر کاربر باید کد را تایپ کند، Base32 اغلب بهتر از Base64 است.

## ۵. Base58 و Base58Check

Bitcoin و برخی Walletها از Base58 استفاده می‌کنند. Alphabet اعداد و حروف را بدون `0`، `O`، `I`، `l` و بدون `+` `/` نگه می‌دارد.

این **بلوک ۶بیتی ثابت Base64 نیست**؛ کل بایت‌ها به‌صورت عدد بزرگ در مبنای ۵۸ نوشته می‌شوند. بنابراین:

- پیاده‌سازی سنگین‌تر است (عدد صحیح بزرگ)؛
- طول دقیقاً `4*ceil(n/3)` نیست؛
- صفرهای پیشوند بایت ورودی به‌صورت `1` تکرار می‌شوند (قرارداد Bitcoin).

**Base58Check** یک Checksum (چک‌سام) به داده اضافه می‌کند تا غلط تایپی تشخیص داده شود. Base64 استاندارد Checksum ندارد.

وقتی انتخاب کنید که انسان آدرس را کپی/تایپ می‌کند و `+` `/` `=` نامطلوب است. برای API معمولی سربار بی‌جاست.

## ۶. Base85 / Ascii85

۸۵ نماد، چگالی بالاتر: ۴ بایت → ۵ نویسه، نسبت **۱٫۲۵**.

Adobe Ascii85 در PDF؛ RFC 1924 برای IPv6 (کم‌کاربرد)؛ `b85encode` در Python.

مزایا: حجم کمتر از Base64.

معایب:

- Alphabet شامل نویسه‌هایی است که در XML/URL/Shell خطرناک‌اند؛
- پیاده‌سازی و Decoder کمتر فراگیر؛
- خواندن انسانی سخت.

برای بایگانی فشرده داخل کانال کنترل‌شده (مثلاً بعضی patchهای git `git binary`) مناسب است، برای JSON عمومی معمولاً نه.

## ۷. uuencode و Quoted-Printable

**uuencode:** جد قدیمی‌تر Base64 در یونیکس برای باینری در ایمیل/USENET. Alphabet و خط‌بندی متفاوت. هنوز در آرشیوها دیده می‌شود. برای کار جدید Base64/MIME.

**Quoted-Printable:** برای متن که اکثرش ASCII است و چند نویسهٔ ۸بیتی دارد. بایت غیرامن به‌صورت `=HH`. برای متن لاتین با اکسان کارآمدتر از Base64 است؛ برای PNG بدتر.

MIME بین Base64 و Quoted-Printable بر اساس نوع محتوا انتخاب می‌کند.

## ۸. Percent-encoding

در URL: بایت به `%HH`. انبساط تا **۳×** برای هر بایت غیرمجاز.

این Encoding **روی مجموعه نویسهٔ مجاز URL** است، نه جایگزینی کامل Base64 برای باینری بزرگ.

ترکیب رایج: داده را Base64url کنید، سپس اگر در query می‌گذارید در صورت نیاز Percent-encode هم بکنید. دو لایه نقش جدا دارند:

- Base64url: باینری → Alphabet URL-دوست؛
- Percent-encoding: نویسه‌های باقی‌ماندهٔ ویژهٔ URL (`&` `=` `%` ...).

`+` در application/x-www-form-urlencoded یعنی فاصله، نه بایت ۶۲ Base64. این تداخل همان دلیل تولد Base64url است.

## ۹. جدول انتخاب

| نیاز | انتخاب اول | چرا |
|---|---|---|
| JSON/XML باینری عمومی | Base64 استاندارد | فراگیری |
| JWT / URL path | Base64url | Alphabet |
| Debug بایت | Hex | خوانایی |
| کاربر تایپ می‌کند (OTP) | Base32 | تمایز نویسه‌ها و یکسان‌بودن بزرگ/کوچک |
| آدرس دارایی کریپتو | Base58Check | تمایز نویسه‌ها + checksum |
| حداکثر چگالی در کانال امن | Base85 یا باینری خام | حجم |
| متن تقریباً ASCII در ایمیل | Quoted-Printable | کارایی |
| باینری در ایمیل | MIME Base64 | استاندارد |
| پارامتر URL تک‌فیلد کوچک | Percent یا Base64url | بستگی به داده |

اگر می‌توانید باینری خام بفرستید (HTTP body با `Content-Type: application/octet-stream`)، اصلاً Encode نکنید؛ حجم و CPU ذخیره می‌شود.

## ۱۰. مثال‌های عملی

مقایسهٔ طول برای ۱۲ بایت تصادفی:

```python
import os, base64, binascii

raw = os.urandom(12)
print("raw ", len(raw))
print("hex ", len(raw.hex()))
print("b32 ", len(base64.b32encode(raw)))
print("b64 ", len(base64.b64encode(raw)))
print("b85 ", len(base64.b85encode(raw)))
```

ترتیب حجم معمولاً: Hex > Base32 > Base64 > Base85 > خام.

خوانایی Hex:

```python
print(b"Man".hex())       # 4d616e
print(base64.b64encode(b"Man"))  # TWFu
```

`4d616e` را می‌توان در جدول ASCII جست؛ `TWFu` را نه بدون Decode.

## ۱۱. خطاهای رایج

- **Hex را Base64 نامیدن** چون «متن است».
- **گذاشتن Base64 در URL بدون url-safe یا Percent.**
- **استفاده از Base58 در API داخلی بدون نیاز به تمایز ظاهری نویسه‌ها.**
- **فرض Checksum در Base64 مثل Base58Check.**
- **Percent-encoding کل PNG:** حجم انفجاری.

## ۱۲. تمرین

1. برای کلید TOTP که کاربر از روی کاغذ وارد می‌کند Encoding انتخاب کنید و دو جمله دلیل بنویسید.
2. برای فیلد JSON یک مگابایتی Encoding انتخاب کنید.
3. خروجی Hex و Base64 `Hello` را کنار هم بگذارید؛ کدام را در تیکت پشتیبانی می‌فرستید؟
4. توضیح دهید چرا Base58 با Shift شش‌بیتی پیاده نمی‌شود.
5. یک مورد پیدا کنید که **بهترین** انتخاب «هیچ Encoding متنی» باشد.

## ۱۳. جمع‌بندی

Base64 پیش‌فرض خوب برای حمل باینری در متن است، نه پیش‌فرض خوب برای هر چیزی. Hex برای انسان و Debug، Base32 برای تایپ، Base58 برای تمایز نویسه‌ها و checksum، Base85 برای چگالی، Percent برای URL، و باینری خام وقتی کانال اجازه دهد. انتخاب یعنی دانستن محدودیت کانال، نه وفاداری به یک جدول Alphabet.

**قبلی:** [جزئیات داخلی الگوریتم](12-algorithm-internals-streaming-and-performance.md) | **بعدی:** [پیاده‌سازی صحیح](14-implementing-a-correct-encoder-decoder.md)
