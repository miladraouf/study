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

# آزمایشگاه‌های عملی و پروژه‌های سطح Expert

این فصل آموخته‌های مجموعه را با شواهد قابل‌سنجش اجرا می‌کند. دادهٔ واقعی Production، کلید خصوصی و Token زنده استفاده نکنید.

**پیش‌نیاز فصل:** تا [فصل ۱۴](14-implementing-a-correct-encoder-decoder.md) برای پروژه‌های Expert؛ آزمایشگاه‌های ۱–۴ پس از فصل ۵ قابل شروع‌اند.

**خروجی پایان فصل:** چند آزمایش با Hash یا Test Vector ثبت‌شده دارید، نه فقط «فرمان را زدم».

---

**قبلی:** [پیاده‌سازی صحیح](14-implementing-a-correct-encoder-decoder.md) | **بعدی:** [مرجع و واژه‌نامه](16-reference-glossary-and-checklists.md)

## فهرست مطالب

1. [قواعد آزمایشگاه](#۱-قواعد-آزمایشگاه)
2. [آزمایشگاه ۱: کاغذ و RFC](#۲-آزمایشگاه-۱-کاغذ-و-rfc)
3. [آزمایشگاه ۲: ابزار سیستم](#۳-آزمایشگاه-۲-ابزار-سیستم)
4. [آزمایشگاه ۳: فایل باینری و Hash](#۴-آزمایشگاه-۳-فایل-باینری-و-hash)
5. [آزمایشگاه ۴: Charset فارسی](#۵-آزمایشگاه-۴-charset-فارسی)
6. [آزمایشگاه ۵: گونه‌ها و JWT آموزشی](#۶-آزمایشگاه-۵-گونهها-و-jwt-آموزشی)
7. [آزمایشگاه ۶: Data URI](#۷-آزمایشگاه-۶-data-uri)
8. [آزمایشگاه ۷: Kubernetes YAML ساختگی](#۸-آزمایشگاه-۷-kubernetes-yaml-ساختگی)
9. [آزمایشگاه ۸: عیب‌یابی Interop](#۹-آزمایشگاه-۸-عیبیابی-interop)
10. [پروژهٔ Expert A: Encoder خودتان](#۱۰-پروژهٔ-expert-a-encoder-خودتان)
11. [پروژهٔ Expert B: تبدیل پروفایل](#۱۱-پروژهٔ-expert-b-تبدیل-پروفایل)
12. [پروژهٔ Expert C: بازبینی امنیتی](#۱۲-پروژهٔ-expert-c-بازبینی-امنیتی)
13. [معیار قبولی](#۱۳-معیار-قبولی)

## ۱. قواعد آزمایشگاه

- ورودی ساختگی: `demo`، `secret`، فایل تصادفی `os.urandom`.
- هر Encode را با Decode و در صورت فایل با SHA-256 ببندید.
- فرمان را قبل از اجرا توضیح دهید: ورودی بایت است یا متن، کدام Alphabet.
- نتیجه را در یادداشت کوتاه بنویسید: انتظار، مشاهده، علت اگر فرق داشت.

## ۲. آزمایشگاه ۱: کاغذ و RFC

هدف: اثبات فهم ۶ بیت بدون Library.

1. روی کاغذ `foo` را Encode کنید.
2. انتظار: `Zm9v`.
3. `f` و `fo` را هم Encode کنید.
4. انتظار: `Zg==` و `Zm8=`.
5. با Python فقط برای تأیید:

```python
import base64
print(base64.b64encode(b"foo"))
```

قبولی: هر سه Vector بدون نگاه به جواب اول نوشته شده باشند.

## ۳. آزمایشگاه ۲: ابزار سیستم

هدف: newline پنهان.

1. با `echo` رشتهٔ `Man` را Encode کنید.
2. با `printf` یا PowerShell بدون newline تکرار کنید.
3. فقط دومی باید `TWFu` باشد.

PowerShell:

```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("Man"))
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("Man`n"))
```

قبولی: علت اختلاف را در یک جمله بنویسید.

## ۴. آزمایشگاه ۳: فایل باینری و Hash

هدف: رفت‌وبرگشت بایت‌به‌بایت.

```python
import os, base64, hashlib, pathlib, tempfile

p = pathlib.Path(tempfile.gettempdir())
raw = os.urandom(4097)
src = p / "lab3.bin"
enc = p / "lab3.b64"
out = p / "lab3.out"
src.write_bytes(raw)
enc.write_text(base64.b64encode(raw).decode("ascii"), encoding="ascii")
out.write_bytes(base64.b64decode(enc.read_text(encoding="ascii")))
assert hashlib.sha256(src.read_bytes()).digest() == hashlib.sha256(out.read_bytes()).digest()
print("hash match", len(raw), "bytes ->", len(enc.read_text()), "chars")
```

پیش‌بینی کنید `4097 mod 3` چند `=` می‌سازد؛ با فایل تطبیق دهید.

قبولی: assert سبز و پیش‌بینی Padding درست.

## ۵. آزمایشگاه ۴: Charset فارسی

هدف: جدا کردن لایهٔ UTF-8 از Base64.

```python
import base64
s = "سلام"
a = base64.b64encode(s.encode("utf-8")).decode("ascii")
b = base64.b64decode(a).decode("utf-8")
assert b == s
print(a)
print(len(s), len(s.encode("utf-8")), len(a))
```

سپس عمداً:

```python
print(s.encode("utf-8").decode("latin-1"))
```

قبولی: توضیح دهید چرا `len(s)` با `len(encode)` یکی نیست و mojibake از کدام لایه است.

## ۶. آزمایشگاه ۵: گونه‌ها و JWT آموزشی

هدف: url-safe و Padding.

1. بایت `bytes([0xFB])` را standard و url-safe Encode کنید.
2. Header و Payload JSON ساختگی را Base64url بدون Padding کنید (الگوی فصل ۹).
3. بخش اول را با Decoder استاندارد **بدون** تبدیل رد کنید؛ با تبدیل بپذیرید.

قبولی: دو خروجی Alphabet متفاوت ثبت شود و JWT آموزشی سه بخشی با دو نقطه ساخته شود. بخش امضا را جعل نکنید و به سرویسی نفرستید.

## ۷. آزمایشگاه ۶: Data URI

هدف: تصویر داخل HTML بدون درخواست شبکه.

از نمونهٔ تک‌پیکسل [فصل ۸](08-web-http-data-uri-and-basic-auth.md) فایل HTML بسازید و در مرورگر باز کنید. در ابزار شبکه مطمئن شوید PNG جدا Fetch نشده است.

قبولی: فایل HTML و یک جمله از مشاهدهٔ Network.

## ۸. آزمایشگاه ۷: Kubernetes YAML ساختگی

هدف: رد ادعای Encryption.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: lab7
type: Opaque
data:
  username: ZGVtbw==
  password: c2VjcmV0
```

Decode کنید. متن `demo` / `secret` باید دربیاید.

قبولی: یک پاراگراف Threat Model: چه کسی YAML را ببیند دارایی را دارد؛ کنترل جبرانی چیست.

## ۹. آزمایشگاه ۸: عیب‌یابی Interop

هدف: درخت تصمیم فصل ۱۰.

سه باگ بسازید و دیگری (یا خودتان با فاصلهٔ زمانی) علت را پیدا کند:

1. JWT بدون Padding به `FromBase64String`.
2. خروجی GNU wrap داخل تابع `validate=True` اگر whitespace رد شود.
3. فایل `.b64` ذخیره‌شده با BOM.

برای هر کدام: نشانه، لایه (۱–۴)، اصلاح.

قبولی: سه ردیف جدول تکمیل‌شده.

## ۱۰. پروژهٔ Expert A: Encoder خودتان

کد [فصل ۱۴](14-implementing-a-correct-encoder-decoder.md) را کامل کنید:

- Test Vector RFC سبز؛
- `os.urandom` برای n=0..128 با `base64.b64encode` برابر؛
- حداقل پنج آزمون منفی.

تحویل: فایل کد + خروجی تست. در Production از این کد به‌جای Library استفاده نکنید مگر Review جدا.

## ۱۱. پروژهٔ Expert B: تبدیل پروفایل

ابزاری بنویسید که ورودی را می‌گیرد:

- `std` ↔ `url`
- حذف/اضافه Padding
- حذف wrap PEM/MIME (بدون دست زدن به BEGIN/END مگر فلگ صریح)

آزمون: یک PEM آزمایشی خودامضا یا گواهی عمومی نمونه؛ DER Decode شود و طول بایت پایدار بماند.

## ۱۲. پروژهٔ Expert C: بازبینی امنیتی

یک مخزن فرضی یا واقعی خودتان (غیرمحرمانه) را با این پرسش‌ها Scan کنید:

- آیا تابعی به نام encrypt فقط Encode می‌کند؟
- آیا Secret کوبرنتیز در Git است؟
- آیا JWT در query string است؟
- آیا `btoa` روی ورودی کاربر بدون UTF-8 است؟

تحویل: فهرست یافته‌ها با شدت (اطلاعاتی / متوسط / بالا) و پیشنهاد اصلاح **بدون** PoC نفوذ.

## ۱۳. معیار قبولی

سطح Daily: آزمایشگاه ۱–۴.

سطح Intermediate: ۱–۸.

سطح Expert: A و حداقل یکی از B یا C، به‌علاوهٔ اینکه بتوانید به همکار توضیح دهید Base64 چه نیست.

**قبلی:** [پیاده‌سازی صحیح](14-implementing-a-correct-encoder-decoder.md) | **بعدی:** [مرجع و واژه‌نامه](16-reference-glossary-and-checklists.md)
