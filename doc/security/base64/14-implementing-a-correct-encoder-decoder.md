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

# پیاده‌سازی Encoder/Decoder صحیح

این فصل یک Encoder و Decoder آموزشی مطابق RFC 4648 می‌سازد، Test Vector می‌زند، و مرز سخت‌گیری را مشخص می‌کند. هدف فهم است؛ در Production از Library زبان استفاده کنید مگر دلیل روشنی داشته باشید.

**پیش‌نیاز فصل:** [فصل ۱۲](12-algorithm-internals-streaming-and-performance.md).

**خروجی پایان فصل:** کدی دارید که جدول RFC را پاس می‌کند، ورودی نامعتبر را رد می‌کند، و می‌توانید url-safe را با همان هسته بسازید.

---

**قبلی:** [خانوادهٔ Encodingها](13-related-encodings-hex-base32-base58-base85.md) | **بعدی:** [آزمایشگاه‌ها](15-hands-on-labs-and-expert-projects.md)

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [مشخصات حداقلی](#۲-مشخصات-حداقلی)
3. [Encoder](#۳-encoder)
4. [Decoder سخت‌گیر](#۴-decoder-سختگیر)
5. [url-safe و حذف Padding](#۵-url-safe-و-حذف-padding)
6. [Test Vectorها](#۶-test-vectorها)
7. [آزمون‌های منفی](#۷-آزمونهای-منفی)
8. [مقایسه با Library استاندارد](#۸-مقایسه-با-library-استاندارد)
9. [چه چیزی را خودتان ننویسید](#۹-چه-چیزی-را-خودتان-ننویسید)
10. [خطاهای رایج](#۱۰-خطاهای-رایج)
11. [تمرین](#۱۱-تمرین)
12. [جمع‌بندی](#۱۲-جمعبندی)

## ۱. اهداف یادگیری

پس از این فصل می‌توانید:

- Encoder کانونی به Python (یا زبان خود) بنویسید؛
- Decoder را در برابر Padding بد، طول بد و نویسهٔ بد ایمن کنید؛
- مجموعهٔ تست مثبت و منفی بسازید؛
- تصمیم بگیرید کی Library بومی کافی است.

## ۲. مشخصات حداقلی

برای پروفایل `standard` این مجموعه:

1. ورودی Encoder: `bytes`.
2. خروجی: فقط Alphabet `A–Za–z0–9+/` و `=` انتهایی.
3. بدون wrap.
4. Padding بیتی صفر (Canonical).
5. Decoder: فقط همان Alphabet و `=`؛ طول مضرب ۴؛ بدون نویسهٔ دیگر.
6. بیت‌های غیر داده پس از Decode باید صفر باشند؛ وگرنه خطا.
7. ورودی خالی ↔ خروجی خالی.

پروفایل MIME wrap و whitespace جداست و در این کد پیش‌فرض نیست.

## ۳. Encoder

```python
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def b64encode(data: bytes) -> str:
    out = []
    n = len(data)
    i = 0
    while i + 2 < n:
        b0, b1, b2 = data[i], data[i + 1], data[i + 2]
        triple = (b0 << 16) | (b1 << 8) | b2
        out.append(ALPHABET[(triple >> 18) & 63])
        out.append(ALPHABET[(triple >> 12) & 63])
        out.append(ALPHABET[(triple >> 6) & 63])
        out.append(ALPHABET[triple & 63])
        i += 3
    rest = n - i
    if rest == 1:
        triple = data[i] << 16
        out.append(ALPHABET[(triple >> 18) & 63])
        out.append(ALPHABET[(triple >> 12) & 63])
        out.append("=")
        out.append("=")
    elif rest == 2:
        triple = (data[i] << 16) | (data[i + 1] << 8)
        out.append(ALPHABET[(triple >> 18) & 63])
        out.append(ALPHABET[(triple >> 12) & 63])
        out.append(ALPHABET[(triple >> 6) & 63])
        out.append("=")
    return "".join(out)
```

این تابع به‌خاطر صفر بودن بیت‌های جابه‌جا نشده کانونی است.

## ۴. Decoder سخت‌گیر

```python
DECODE = {c: i for i, c in enumerate(ALPHABET)}

class Base64Error(ValueError):
    pass

def b64decode(s: str) -> bytes:
    if s == "":
        return b""
    if len(s) % 4 != 0:
        raise Base64Error("length must be a multiple of 4")
    if "=" in s.rstrip("="):
        raise Base64Error("padding in the middle")
    if s.endswith("==="):
        raise Base64Error("too much padding")

    out = bytearray()
    chunks = [s[j:j + 4] for j in range(0, len(s), 4)]
    for k, ch in enumerate(chunks):
        last = k == len(chunks) - 1
        chars = list(ch)
        pad_here = chars.count("=")
        if pad_here and not last:
            raise Base64Error("padding before final quartet")
        if pad_here not in (0, 1, 2):
            raise Base64Error("bad padding count")
        if pad_here == 1 and chars[3] != "=":
            raise Base64Error("padding placement")
        if pad_here == 2 and chars[2:] != ["=", "="]:
            raise Base64Error("padding placement")
        idx = []
        for c in chars:
            if c == "=":
                idx.append(0)
            elif c not in DECODE:
                raise Base64Error("invalid character")
            else:
                idx.append(DECODE[c])
        triple = (idx[0] << 18) | (idx[1] << 12) | (idx[2] << 6) | idx[3]
        b0 = (triple >> 16) & 255
        b1 = (triple >> 8) & 255
        b2 = triple & 255
        if pad_here == 0:
            out.extend((b0, b1, b2))
        elif pad_here == 1:
            if b2 != 0:
                raise Base64Error("non-zero padding bits")
            out.extend((b0, b1))
        else:
            if b1 != 0 or b2 != 0:
                raise Base64Error("non-zero padding bits")
            out.append(b0)
    return bytes(out)
```

منطق Padding وسط و بیت غیرصفر همان سیاست سخت است. در آزمایشگاه می‌توانید این Decoder را با ورودی‌های بد واحد-آزمایش کنید.

نسخهٔ کوتاه‌تر آموزشی اگر خواندن نسخهٔ بالا سنگین است: ابتدا فقط Alphabet و طول مضرب ۴ را چک کنید؛ سپس بیت Padding را در تمرین اضافه کنید.

## ۵. url-safe و حذف Padding

```python
def b64url_encode(data: bytes, pad: bool = False) -> str:
    s = b64encode(data).translate(str.maketrans("+/", "-_"))
    return s if pad else s.rstrip("=")

def b64url_decode(s: str) -> bytes:
    t = s.translate(str.maketrans("-_", "+/"))
    t += "=" * ((4 - len(t) % 4) % 4)
    return b64decode(t)
```

توجه: پس از اضافه کردن `=`، Decoder سخت همان بررسی بیت را انجام می‌دهد.

## ۶. Test Vectorها

```python
VECTORS = {
    b"": "",
    b"f": "Zg==",
    b"fo": "Zm8=",
    b"foo": "Zm9v",
    b"foob": "Zm9vYg==",
    b"fooba": "Zm9vYmE=",
    b"foobar": "Zm9vYmFy",
    b"Man": "TWFu",
    b"Ma": "TWE=",
    b"M": "TQ==",
}

def test_vectors():
    for raw, encoded in VECTORS.items():
        assert b64encode(raw) == encoded, raw
        assert b64decode(encoded) == raw, encoded
```

اگر یکی شکست، اول Alphabet و سپس شاخهٔ `rest == 1/2` را ببینید.

## ۷. آزمون‌های منفی

باید خطا بدهند:

| ورودی | دلیل |
|---|---|
| `TWF` | طول ۳ |
| `TWFU` اگر Alphabet حساس به مورد باشد صبر — `TWFU` طول ۴ معتبر است اما Decode به بایت‌های دیگر |
| `TWFu!` | نویسهٔ نامعتبر و طول ۵ |
| `====` | Padding بدون دادهٔ کافی / نامعتبر |
| `T=Fu` | `=` وسط |
| رشته با فاصله | پروفایل سخت |

برای غیرکانونی: Encoder خودتان هرگز `TR==` برای `M` نمی‌سازد. ساخت دستی `TR==` باید در Decoder سخت خطا دهد اگر بیت‌های اضافه غیرصفر باشند.

```python
def test_negatives():
    for bad in ["TWF", "TWFu!", "T=Fu", "===="]:
        try:
            b64decode(bad)
        except Base64Error:
            continue
        raise AssertionError(bad)
```

## ۸. مقایسه با Library استاندارد

پس از سبز شدن تست‌ها:

```python
import base64, os

def test_random():
    for n in range(0, 64):
        raw = os.urandom(n)
        assert b64encode(raw) == base64.b64encode(raw).decode("ascii")
        assert b64decode(b64encode(raw)) == raw
```

اگر `os.urandom` با استاندارد فرق داشت، Canonical یا Alphabet ایراد دارد.

`base64.b64decode` پیش‌فرض نرم‌تر از Decoder شماست؛ تفاوت نشانهٔ باگ شما نیست.

## ۹. چه چیزی را خودتان ننویسید

در Production:

- از `base64` پایتون، `Convert` در .NET، `Buffer` در Node استفاده کنید؛
- SIMD و Streaming چندنخی را فقط با اندازه‌گیری بنویسید؛
- Decoder خود را «امن‌تر از استاندارد» تبلیغ نکنید مگر تست منفی قوی و Review داشته باشید.

دلیل نوشتن آموزشی: درک Interop و Canonical. دلیل ننوشتن عملیاتی: باگ Padding و جدول Decode سال‌ها CVE ساخته‌اند.

## ۱۰. خطاهای رایج

- **جدول Decode با ۰ برای نامعتبر.**
- **`str +=` در حلقهٔ Encoder برای فایل بزرگ** بدون `join` یا `bytearray`.
- **قبول کردن هر `len % 4 == 0` بدون بررسی `=`.**
- **url-safe با Alphabet جدا کپی‌شده و جا ماندن یک نویسه.**
- **تست فقط رشته‌های انگلیسی.**

## ۱۱. تمرین

1. کد Encoder را اجرا و `test_vectors` را سبز کنید.
2. Decoder سخت را روی JWT بدون Padding بدون تابع `b64url_decode` صدا بزنید؛ شکست را ببینید؛ سپس تابع url را وصل کنید.
3. سه آزمون منفی از جدول به Unit Test تبدیل کنید.
4. در زبان دوم (PowerShell یا JS) فقط Encoder را با همان Vectorها بنویسید.
5. بنویسید Library استاندارد زبان شما bitwise Padding غیرصفر را رد می‌کند یا نه؛ با یک آزمایش.

## ۱۲. جمع‌بندی

Encoder صحیح Shift کانونی و Alphabet ثابت است. Decoder صحیح بیشتر از «Lookup موفق» است: طول، محل `=`، نویسه، و بیت‌های غیر داده. Test Vector RFC کف است؛ آزمون منفی و مقایسه با Library سقف اطمینان آموزشی است. بعد از این فصل، آزمایشگاه‌ها همان کد و ابزارها را روی سناریوهای واقعی می‌نشانند.

**قبلی:** [خانوادهٔ Encodingها](13-related-encodings-hex-base32-base58-base85.md) | **بعدی:** [آزمایشگاه‌ها](15-hands-on-labs-and-expert-projects.md)
