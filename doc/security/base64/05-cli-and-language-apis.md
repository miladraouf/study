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

# ابزارهای CLI و API زبان‌ها

این فصل Encode و Decode را با ابزارهای واقعی روی Windows، Linux و macOS و در Python، PowerShell، JavaScript و OpenSSL انجام می‌دهد.

**پیش‌نیاز فصل:** [فصل ۴](04-hand-encoding-and-decoding.md) — بتوانید نتیجه را با `TWFu` و جدول RFC چک کنید.

**خروجی پایان فصل:** روی سیستم خود یک رشته و یک فایل را Encode/Decode می‌کنید و تفاوت GNU، BSD، `btoa` و `Convert` را می‌شناسید.

---

**قبلی:** [Encode دستی](04-hand-encoding-and-decoding.md) | **بعدی:** [فایل و Stream](06-files-streams-and-binary-safety.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [قاعدهٔ طلایی پیش از فرمان](#۲-قاعدهٔ-طلایی-پیش-از-فرمان)
3. [Python](#۳-python)
4. [PowerShell و .NET](#۴-powershell-و-net)
5. [فرمان `base64` در GNU و BSD](#۵-فرمان-base64-در-gnu-و-bsd)
6. [OpenSSL](#۶-openssl)
7. [certutil در Windows](#۷-certutil-در-windows)
8. [JavaScript در مرورگر و Node](#۸-javascript-در-مرورگر-و-node)
9. [مقایسهٔ رفتارها](#۹-مقایسهٔ-رفتارها)
10. [مثال‌های عملی](#۱۰-مثالهای-عملی)
11. [خطاهای رایج](#۱۱-خطاهای-رایج)
12. [تمرین](#۱۲-تمرین)
13. [جمع‌بندی](#۱۳-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- برای سیستم خود یک مسیر Encode/Decode قابل تکرار انتخاب کنید؛
- `echo` را از ورودی بایتی جدا کنید (newline پنهان)؛
- محدودیت `btoa`/`atob` با Unicode را توضیح دهید؛
- url-safe را در Python و معادل‌هایش پیدا کنید.

## ۲. قاعدهٔ طلایی پیش از فرمان

قبل از هر ابزار چهار چیز را بنویسید:

1. ورودی بایت است یا متن؟
2. اگر متن است، Charset چیست؟ (این مجموعه: UTF-8 مگر خلافش گفته شود)
3. Alphabet: standard یا url-safe؟
4. Padding و wrap (شکست خط) روشن یا خاموش؟

`echo` در Shell معمولاً newline اضافه می‌کند. برای رشتهٔ `foo` این یعنی چهار بایت، نه سه، و خروجی با `Zm9v` یکی نخواهد بود.

## ۳. Python

ماژول استاندارد `base64` مرجع خوب آموزشی است چون standard و url-safe را جدا دارد.

```python
import base64

raw = "Man".encode("utf-8")
encoded = base64.b64encode(raw)
print(encoded)                 # b'TWFu'
print(encoded.decode("ascii")) # TWFu

decoded = base64.b64decode(encoded)
print(decoded.decode("utf-8")) # Man
```

url-safe:

```python
url = base64.urlsafe_b64encode(raw)
print(url)  # هنوز ممکن است = داشته باشد
print(base64.urlsafe_b64decode(url))
```

بدون Padding (الگوی JWT؛ جزئیات فصل ۹):

```python
def b64url_nopad(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")
```

نکته‌ها:

- `b64encode` ورودی `bytes-like` می‌خواهد، نه `str`.
- `b64decode` به‌صورت پیش‌فرض نویسهٔ نامعتبر را نادیده می‌گیرد مگر `validate=True`. برای کار جدی `validate=True` بگذارید.
- `b64decode` Padding ناقص را در بسیاری نسخه‌ها می‌پذیرد؛ به این رفتار عادت نکنید.

```python
base64.b64decode("TWFu", validate=True)
```

## ۴. PowerShell و .NET

روی Windows این مسیر پایدار است:

```powershell
$text = "Man"
$bytes = [Text.Encoding]::UTF8.GetBytes($text)
$b64 = [Convert]::ToBase64String($bytes)
$b64
```

برگشت:

```powershell
$bytes2 = [Convert]::FromBase64String($b64)
[Text.Encoding]::UTF8.GetString($bytes2)
```

`FromBase64String` نسبتاً سخت‌گیر است: whitespace محدود، Padding معمولاً لازم. رشتهٔ url-safe با `-` و `_` را نمی‌پذیرد مگر خودتان جایگزین کنید:

```powershell
$std = $urlSafe.Replace("-", "+").Replace("_", "/")
switch ($std.Length % 4) {
  2 { $std += "==" }
  3 { $std += "=" }
}
[Convert]::FromBase64String($std)
```

PowerShell 7+ گاهی `base64` را از PATH لینوکس/Git Bash می‌بیند؛ فرمان را با `Get-Command base64` شناسایی کنید تا GNU و cmdlet قاطی نشوند.

## ۵. فرمان `base64` در GNU و BSD

### GNU (Linux، Git Bash تازه، WSL)

```bash
printf 'Man' | base64
printf 'TWFu' | base64 -d
printf 'Man' | base64 -w 0
```

- `-d` یا `--decode`
- `-w 0` شکست خط را خاموش می‌کند (پیش‌فرض GNU معمولاً ۷۶ نویسه است)
- `echo -n` در بعضی Shellها قابل اعتماد نیست؛ `printf` بهتر است

### BSD / macOS

```bash
printf 'Man' | base64
printf 'TWFu' | base64 -D
```

روی macOS Decode معمولاً `-D` است؛ `-d` ممکن است گزینهٔ دیگری باشد. `man base64` همان ماشین را بخوانید.

شکست خط در BSD با `-b` کنترل می‌شود، نه `-w`.

### قانون قابل حمل

اگر اسکریپت باید روی Linux و macOS یکی باشد، `openssl base64` یا Python را ترجیح دهید.

## ۶. OpenSSL

```bash
printf 'Man' | openssl base64
printf 'TWFu\n' | openssl base64 -d
```

`openssl enc -base64` معادل قدیمی‌تر است. OpenSSL به‌طور پیش‌فرض خطوط ۷۶ نویسه‌ای می‌سازد.

Decode فایل:

```bash
openssl base64 -d -in encoded.txt -out decoded.bin
```

Encode بدون wrap در نسخه‌های جدیدتر با `-A` (یک خط):

```bash
printf 'Man' | openssl base64 -A
```

رفتار `-A` را روی نسخهٔ خودتان آزمایش کنید؛ مستند OpenSSL بین شاخه‌ها فرق جزئی دارد.

## ۷. certutil در Windows

```bat
certutil -encode input.bin encoded.txt
certutil -decode encoded.txt output.bin
```

`certutil -encode` دور خروجی Header شبیه PEM می‌گذارد:

```text
-----BEGIN CERTIFICATE-----
...
-----END CERTIFICATE-----
```

حتی اگر ورودی گواهی نباشد. برای Encode تمیز آموزشی، PowerShell یا Python مناسب‌ترند. `certutil` وقتی مفید است که روی ماشین فقط ابزارهای توکار Windows باشد.

## ۸. JavaScript در مرورگر و Node

### مرورگر: `btoa` و `atob`

این دو روی **Binary String** کار می‌کنند: هر «نویسه» یک بایت ۰–۲۵۵. ورودی UTF-16 واقعی فارسی را نمی‌پذیرند.

```javascript
btoa("Man");          // TWFu
atob("TWFu");         // Man
```

```javascript
btoa("سلام");         // خطا: InvalidCharacterError
```

الگوی درست در مرورگر مدرن:

```javascript
function utf8ToB64(str) {
  const bytes = new TextEncoder().encode(str);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin);
}

function b64ToUtf8(b64) {
  const bin = atob(b64);
  const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}
```

`TextEncoder` همیشه UTF-8 است.

### Node.js

```javascript
Buffer.from("Man", "utf8").toString("base64");
Buffer.from("TWFu", "base64").toString("utf8");
Buffer.from("Man", "utf8").toString("base64url"); // Node جدید
```

`base64url` در Buffer نسخه‌های اخیر Node هست؛ در نسخهٔ قدیمی باید `-`/`_` و حذف Padding را دستی انجام دهید.

## ۹. مقایسهٔ رفتارها

| ابزار | Unicode | Wrap پیش‌فرض | url-safe | Padding ناقص |
|---|---|---|---|---|
| Python `b64encode` | با `.encode` صریح | خیر | `urlsafe_*` | Decode اغلب نرم |
| .NET `Convert` | با `Encoding` صریح | خیر | خیر | معمولاً سخت |
| GNU `base64` | بایت فایل | اغلب ۷۶ | خیر | متفاوت |
| macOS `base64` | بایت فایل | متفاوت | خیر | متفاوت |
| `btoa` | فقط Latin-1 | خیر | خیر | سخت |
| Node `Buffer` | Encoding ورودی | خیر | `base64url` | نسبتاً نرم |

«نرم» یعنی ورودی بد ممکن است بدون خطا Decode شود. برای تبادل بین سیستم‌ها Encode سخت‌گیر و Decode با سیاست مشخص بهتر است.

## ۱۰. مثال‌های عملی

سنجش با Test Vector:

```python
import base64
assert base64.b64encode(b"foobar") == b"Zm9vYmFy"
```

دیدن newline مخفی `echo`:

```bash
echo 'foo' | od -An -tx1
printf 'foo' | od -An -tx1
```

در PowerShell معادل:

```powershell
[BitConverter]::ToString([Text.Encoding]::UTF8.GetBytes("foo`n"))
[BitConverter]::ToString([Text.Encoding]::UTF8.GetBytes("foo"))
```

Encode یک فایل کوچک در Python:

```python
import base64, pathlib
data = pathlib.Path("sample.bin").read_bytes()
pathlib.Path("sample.b64").write_text(
    base64.b64encode(data).decode("ascii"), encoding="ascii"
)
```

فایل کامل و Stream موضوع [فصل ۶](06-files-streams-and-binary-safety.md) است.

## ۱۱. خطاهای رایج

- **`echo Man | base64` و انتظار `TWFu`:** newline انتهایی ورودی را عوض می‌کند.
- **Decode کردن خروجی GNU با فرض تک‌خط:** newlineهای wrap باید توسط Decoder همان خانواده نادیده گرفته شوند یا با `-w 0` تولید شوند.
- **`atob` روی JWT:** JWT معمولاً url-safe و بدون Padding است.
- **`b64decode` بدون `validate=True`:** نویسه‌های اضافه ممکن است خاموش حذف شوند.
- **کپی از صفحه با فاصلهٔ نامرئی:** Decode خطا می‌دهد یا بدتر، نرم می‌پذیرد.

## ۱۲. تمرین

1. روی سیستم خود `Man` را Encode کنید تا دقیقاً `TWFu` شود. اگر نشد، newline را پیدا کنید.
2. همان کار را با Python و PowerShell (یا GNU) تکرار و مقایسه کنید.
3. `btoa("سلام")` را در کنسول مرورگر بزنید؛ خطا را با `TextEncoder` رفع کنید.
4. یک رشته با بایت `0xFB` بسازید (مثلاً `bytes([0xFB])`) و standard و url-safe را کنار هم ببینید: `+` در برابر `-`.
5. خروجی GNU با wrap را با `b64decode` پایتون Decode کنید؛ سپس همان را با سیاست `validate` سخت‌گیرتر آزمایش کنید.

## ۱۳. جمع‌بندی

ابزارها الگوریتم را عوض نمی‌کنند؛ قرارداد ورودی، Charset، wrap و سخت‌گیری Decode را عوض می‌کنند. Python برای یادگیری شفاف است، PowerShell روی Windows در دسترس است، `printf` از `echo` امن‌تر است، و `btoa` تا UTF-8 دستی نشود برای فارسی کافی نیست. از این فصل به بعد هر مثال باید نام ابزار و فرض‌هایش را داشته باشد.

**قبلی:** [Encode دستی](04-hand-encoding-and-decoding.md) | **بعدی:** [فایل و Stream](06-files-streams-and-binary-safety.md)
