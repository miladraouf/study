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

# فایل، Stream و ایمنی دادهٔ دودویی

این فصل Base64 را از رشتهٔ کوتاه به فایل، stdin/stdout، حافظه و خطر تبدیل newline/BOM می‌برد.

**پیش‌نیاز فصل:** [فصل ۵](05-cli-and-language-apis.md).

**خروجی پایان فصل:** یک فایل باینری را Encode و Decode می‌کنید و با Hash ثابت می‌کنید بایت‌به‌بایت یکسان برگشته است.

---

**قبلی:** [CLI و API زبان‌ها](05-cli-and-language-apis.md) | **بعدی:** [RFC و گونه‌ها](07-rfc4648-mime-pem-and-url-safe.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [چرا فایل با رشته فرق دارد](#۲-چرا-فایل-با-رشته-فرق-دارد)
3. [حالت متنی در برابر حالت دودویی](#۳-حالت-متنی-در-برابر-حالت-دودویی)
4. [BOM، newline و ادیتور](#۴-bom-newline-و-ادیتور)
5. [stdin، stdout و لوله](#۵-stdin-stdout-و-لوله)
6. [خواندن کامل در برابر Streaming](#۶-خواندن-کامل-در-برابر-streaming)
7. [اثبات صحت با Hash](#۷-اثبات-صحت-با-hash)
8. [فایل متنی حاوی Base64](#۸-فایل-متنی-حاوی-base64)
9. [مثال‌های عملی](#۹-مثالهای-عملی)
10. [خطاهای رایج](#۱۰-خطاهای-رایج)
11. [تمرین](#۱۱-تمرین)
12. [جمع‌بندی](#۱۲-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- فایل را به‌صورت بایت باز کنید، نه متن؛
- خطر `CRLF` و BOM را در رفت‌وبرگشت نشان دهید؛
- برای فایل بزرگ بگویید چرا بارگذاری کامل ممکن است مشکل شود؛
- برابری دو فایل را با Hash بسنجید، نه با چشم.

## ۲. چرا فایل با رشته فرق دارد

رشتهٔ `"Man"` سه بایت قابل پیش‌بینی است. فایل ممکن است:

- صفر بایت در وسط داشته باشد (`NUL`)؛
- بایت خارج از UTF-8 معتبر داشته باشد؛
- چند مگابایت یا چند گیگابایت باشد؛
- روی Windows با تبدیل خودکار newline ذخیره شود.

Encoder درست فقط بایت می‌خواند. اگر API فایل را «متن UTF-8» بخواند و فایل PNG باشد، یا خطا می‌گیرید یا داده را خراب می‌کنید.

## ۳. حالت متنی در برابر حالت دودویی

در C و بعضی runtimeهای قدیمی، فایل متنی `\n` را به `\r\n` تبدیل می‌کند. Python 3 این دام را با جدا کردن `str` و `bytes` کم کرده، اما هنوز می‌توان اشتباه کرد:

```python
# غلط برای PNG
open("a.png", "r", encoding="utf-8").read()

# درست
open("a.png", "rb").read()
```

در PowerShell:

```powershell
# خطرناک برای باینری: Get-Content پیش‌فرض متنی است
Get-Content -Path a.png -Raw

# درست‌تر
[IO.File]::ReadAllBytes("a.png")
```

`Set-Content` هم ممکن است Encoding و newline اضافه کند. برای باینری `[IO.File]::WriteAllBytes` مناسب‌تر است.

خروجی Base64 خودش متن ASCII است؛ آن را می‌توان در فایل `.b64` یا `.txt` متنی ذخیره کرد. ورودی Decode دوباره باید به فایل **باینری** نوشته شود اگر اصل باینری بوده.

```text
image.png  --b64encode-->  image.b64   (متن)
image.b64  --b64decode-->  image.png   (بایت)
```

## ۴. BOM، newline و ادیتور

اگر خروجی Base64 را در Notepad باز و ذخیره کنید، ممکن است:

- UTF-8 BOM (`EF BB BF`) به ابتدای فایل اضافه شود؛
- خطوط LF به CRLF تبدیل شوند؛
- فاصلهٔ انتهایی یا newline اضافه شود.

Decoderهای نرم newline را نادیده می‌گیرند؛ BOM را نه لزوماً. `EF BB BF` نویسهٔ Base64 معتبر نیست و Decode را می‌شکند.

ادیتور برای بررسی رشتهٔ کوتاه خوب است؛ برای فایل رفت‌وبرگشتی منبع حقیقت نیست.

## ۵. stdin، stdout و لوله

الگوی POSIX:

```bash
base64 -w 0 < image.png > image.b64
base64 -d < image.b64 > image-out.png
```

در PowerShell لوله گاهی خروجی را به رشتهٔ متنی تبدیل می‌کند و بایت `0x00–0xFF` را خراب می‌کند. برای باینری، از API فایل یا `Start-Process` با Redirect استاندارد با دقت استفاده کنید، یا کار را به Python بسپارید.

مثال ایمن‌تر در PowerShell برای Encode فایل:

```powershell
$bytes = [IO.File]::ReadAllBytes("image.png")
$b64 = [Convert]::ToBase64String($bytes)
[IO.File]::WriteAllText("image.b64", $b64, [Text.UTF8Encoding]::new($false))
```

`$false` یعنی بدون BOM.

برگشت:

```powershell
$b64 = [IO.File]::ReadAllText("image.b64")
$out = [Convert]::FromBase64String($b64)
[IO.File]::WriteAllBytes("image-out.png", $out)
```

## ۶. خواندن کامل در برابر Streaming

`ReadAllBytes` کل فایل را در RAM می‌آورد. خروجی Base64 حدود ۴/۳ همان است؛ پس دو بافر بزرگ دارید.

برای فایل چندگیگابایتی:

- Encoder باید بلوک‌های مضرب ۳ بایت بخواند (جز بلوک آخر)؛
- اگر بلوک ۱۰۰۰ بایتی بخوانید که `1000 mod 3 ≠ 0`، مرز بلوک‌ها نویسهٔ غلط می‌سازد مگر باقی‌مانده را نگه دارید.

جزئیات الگوریتم Streaming در [فصل ۱۲](12-algorithm-internals-streaming-and-performance.md) است. در سطح این فصل:

- فایل کوچک: خواندن کامل مجاز و ساده‌تر است؛
- فایل بزرگ یا Stream شبکه: Encoder جریانی با بافر باقی‌مانده لازم است؛
- Library آماده (`base64.encodebytes` حلقه‌ای، OpenSSL روی فایل) معمولاً این مرز را درست پیاده کرده است.

در Python برای فایل:

```python
import base64

with open("image.png", "rb") as f_in, open("image.b64", "wb") as f_out:
    base64.encode(f_in, f_out)
```

`base64.encode` جریانی است و طبق الگوی MIME خطوط ۷۶ نویسه‌ای می‌نویسد. برای یک خط:

```python
with open("image.png", "rb") as f:
    s = base64.standard_b64encode(f.read())
```

باز هم کل فایل در حافظه است.

## ۷. اثبات صحت با Hash

چشم برای PNG کافی نیست. پس از Decode، Hash را مقایسه کنید:

```python
import hashlib, pathlib

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

print(sha256("image.png") == sha256("image-out.png"))
```

در PowerShell:

```powershell
(Get-FileHash image.png -Algorithm SHA256).Hash
(Get-FileHash image-out.png -Algorithm SHA256).Hash
```

اگر Hash یکی نیست، مشکل در Base64 «تقریبی» نیست؛ یک بایت در مسیر خواندن، wrap، BOM یا حالت متنی عوض شده است.

## ۸. فایل متنی حاوی Base64

خروجی ممکن است:

- تک‌خط (JSON، JWT، Data URI)؛
- خطوط ۷۶تایی MIME؛
- خطوط ۶۴تایی PEM با Header.

هنگام Decode:

1. Headerهای `BEGIN`/`END` را جدا کنید اگر PEM است؛
2. newline را مطابق سیاست حذف یا به Decoder استاندارد بسپارید؛
3. نتیجه را باینری بنویسید.

مخلوط کردن بدنهٔ PEM با `Convert::FromBase64String` بدون حذف Header شکست می‌خورد. قالب PEM در [فصل ۷](07-rfc4648-mime-pem-and-url-safe.md) و [فصل ۹](09-jwt-pem-k8s-and-real-world-formats.md) است.

## ۹. مثال‌های عملی

ساخت فایل آزمایشی و رفت‌وبرگشت در Python:

```python
import base64, hashlib, os, tempfile, pathlib

raw = os.urandom(1025)  # 1025 mod 3 = 2 → یک =
src = pathlib.Path(tempfile.gettempdir()) / "b64-src.bin"
dst_b64 = pathlib.Path(tempfile.gettempdir()) / "b64-src.b64"
dst_bin = pathlib.Path(tempfile.gettempdir()) / "b64-round.bin"

src.write_bytes(raw)
dst_b64.write_bytes(base64.b64encode(raw))
dst_bin.write_bytes(base64.b64decode(dst_b64.read_bytes()))

assert hashlib.sha256(raw).digest() == hashlib.sha256(dst_bin.read_bytes()).digest()
print("ok", src)
```

GNU:

```bash
base64 -w 0 image.png > image.b64
base64 -d image.b64 > image-out.png
# سپس sha256sum روی هر دو
```

## ۱۰. خطاهای رایج

- **ذخیرهٔ Decode به‌صورت متن UTF-8:** بایت نامعتبر UTF-8 خطا یا Replacement Character می‌سازد.
- **کپی PNG Encodeشده در Word و برگشت:** نقل‌قول هوشمند و شکست خط نرم.
- **لولهٔ PowerShell برای بایت خام:** تبدیل ضمنی به رشته.
- **مقایسهٔ اندازهٔ فایل به‌جای Hash:** BOM یا newline انتهایی اندازه را عوض می‌کند و ممکن است هنوز «تقریباً درست» به نظر برسد.
- **Encode جریانی با بلوک غیرمضرب ۳ بدون باقی‌مانده:** خروجی نامعتبر یا غیرقابل Decode.

## ۱۱. تمرین

1. یک فایل ۱ بایتی، یکی ۲ بایتی و یکی ۳ بایتی بسازید؛ تعداد `=` خروجی را پیش‌بینی و آزمایش کنید.
2. یک PNG کوچک را Encode/Decode کنید و SHA-256 را مقایسه کنید.
3. همان `.b64` را در ادیتور ذخیره کنید؛ دوباره Decode کنید و ببینید BOM آمده یا نه.
4. عمداً فایل را با `Get-Content` متنی بخوانید و Encode کنید؛ نتیجه را با روش بایتی مقایسه کنید.
5. فایل حدود ۱۰۰۰ بایت را یک‌بار کامل و (اگر توانستید) با `base64.encode` جریانی Encode کنید؛ wrap را مشاهده کنید.

## ۱۲. جمع‌بندی

فایل را بایت بخوانید، Base64 را متن ASCII بنویسید، Decode را بایت برگردانید، و برابری را با Hash ثابت کنید. newline، BOM، حالت متنی و لولهٔ Shell دشمنان خاموش این مسیرند. Streaming وقتی لازم است که RAM یا منبع جریانی محدودیت دارد؛ مرز بلوک باید مضرب ۳ باشد.

**قبلی:** [CLI و API زبان‌ها](05-cli-and-language-apis.md) | **بعدی:** [RFC و گونه‌ها](07-rfc4648-mime-pem-and-url-safe.md)
