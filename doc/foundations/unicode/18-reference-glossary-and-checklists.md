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

# مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

مرجع سریع برای عیب‌یابی و مرور. جای مطالعهٔ مفهومی فصل‌های ۱–۱۷ را نمی‌گیرد؛ برای تعریف عمیق به همان فصل برگردید.

**پیش‌نیاز:** مسیر مرتبط در [فهرست مجموعه](00-README.md).  
**خروجی:** در کمتر از چند دقیقه لایهٔ مشکل، Encoding، یا کنترل امنیتی را پیدا می‌کنید.

---

**قبلی:** [آزمایشگاه‌های عملی و پروژه‌های Expert](17-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

## فهرست مطالب

1. [واژه‌نامه](#۱-واژهنامه)
2. [جدول بیت UTF-8](#۲-جدول-بیت-utf-8)
3. [بازهٔ Code Point — مرجع سریع](#۳-بازهٔ-code-point--مرجع-سریع)
4. [درخت تصمیم Mojibake](#۴-درخت-تصمیم-mojibake)
5. [چک‌لیست انتشار ویژگی i18n](#۵-چکلیست-انتشار-ویژگی-i18n)
6. [چک‌لیست امنیت Unicode](#۶-چکلیست-امنیت-unicode)
7. [Cheat Sheet فرمان: Python و PowerShell](#۷-cheat-sheet-فرمان-python-و-powershell)
8. [پیوند به فصل‌ها](#۸-پیوند-به-فصلها)

## ۱. واژه‌نامه

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| ASCII | نویسه‌های ۰–۱۲۷؛ زیرمجموعهٔ سازگار UTF-8 | ۱ |
| BOM | Byte Order Mark؛ در UTF-8 بایت‌های `EF BB BF` | ۴، ۱۵ |
| BiDi | الگوریتم نمایش دوطرفه | ۶، ۱۳ |
| BMP | Basic Multilingual Plane؛ `U+0000`–`U+FFFF` | ۲، ۴ |
| Code Point | شمارهٔ اسکالر Unicode؛ مثلاً `U+0633` | ۲ |
| Code Unit | واحد Encoding؛ در UTF-16 غالباً ۱۶ بیت | ۴، ۸ |
| Collation | مرتب‌سازی/مقایسهٔ وابسته به Locale | ۱۱، ۱۶ |
| Combining Mark | نویسه‌ای که روی پایه سوار می‌شود | ۱۰ |
| Confusable / Homoglyph | نویسه‌های شبیه با Code Point متفاوت | ۱۴ |
| Encoding | نگاشت Code Point ↔ بایت | ۳، ۴ |
| Grapheme Cluster | واحد «نویسهٔ دیده‌شده» توسط کاربر | ۱۰، ۱۶، ۱۷ |
| ICU | کتابخانهٔ الگوریتم‌های Unicode | ۱۶ |
| IDN | دامنه با نویسه‌های غیر ASCII | ۱۴ |
| Isolate (BiDi) | جداسازی جهت قطعه؛ LRI/RLI/FSI/PDI | ۱۳ |
| Logical Order | ترتیب ذخیره‌سازی/تایپ | ۱۳ |
| Mojibake | متن خراب به‌خاطر Encoding غلط | ۷، ۱۵، ۱۸ |
| NFC / NFD / NFKC / NFKD | فرم‌های Normalization | ۹، ۱۴ |
| Overlong UTF-8 | Encode غیرکوتاه؛ باید Reject شود | ۳، ۱۴ |
| Plane | بلوک ۶۵۵۳۶تایی فضای Code Point | ۲ |
| Punycode | شکل `xn--` برای IDN | ۱۴ |
| RLM / LRM | Mark نامرئی جهت | ۱۳ |
| RLO (`U+202E`) | Override راست‌به‌چپ؛ ریسک فریب UI | ۱۳، ۱۴ |
| Segmentation | شکست Grapheme/واژه/خط | ۱۰، ۱۶ |
| Surrogate Pair | دو Code Unit برای یک Code Point خارج BMP در UTF-16 | ۴ |
| UTF-8 / UTF-16 / UTF-32 | Encodingهای استاندارد Unicode | ۳، ۴، ۱۶ |
| Visual Order | ترتیب دیده‌شده پس از BiDi | ۱۳ |
| ZWJ | Zero Width Joiner؛ اتصال Emoji و اشکال | ۱۲ |
| utf8mb4 | Charset واقعی ۴بایتی MySQL | ۱۵ |
| `dir` / `charset` | اعلام جهت و Encoding در وب | ۱۳، ۱۵ |

## ۲. جدول بیت UTF-8

| Code Point (hex) | بایت‌ها | الگوی بیت |
|------------------|---------|-----------|
| `0000`–`007F` | ۱ | `0xxxxxxx` |
| `0080`–`07FF` | ۲ | `110xxxxx` `10xxxxxx` |
| `0800`–`FFFF` | ۳ | `1110xxxx` `10xxxxxx` `10xxxxxx` |
| `10000`–`10FFFF` | ۴ | `11110xxx` `10xxxxxx` `10xxxxxx` `10xxxxxx` |

قواعد Reject سریع:

- ادامه‌بایت `10xxxxxx` بدون سر؛
- Overlong (کد با طول بیشتر از لازم)؛
- مقدار > `U+10FFFF`؛
- Surrogate `U+D800`–`U+DFFF` در UTF-8.

## ۳. بازهٔ Code Point — مرجع سریع

| بازه | محتوا |
|------|--------|
| `U+0000`–`U+007F` | ASCII |
| `U+0080`–`U+00FF` | Latin-1 Supplement |
| `U+0600`–`U+06FF` | Arabic (شامل بسیاری حروف فارسی) |
| `U+200E` / `U+200F` | LRM / RLM |
| `U+202A`–`U+202E` | Embedding / Overrideهای BiDi |
| `U+2066`–`U+2069` | Isolateهای BiDi |
| `U+FE00`–`U+FE0F` | Variation Selectors (بخشی) |
| `U+D800`–`U+DFFF` | Surrogates (غیرمجاز به‌تنهایی) |
| `U+1F300`–`U+1F9FF` | بخش بزرگی از Emoji (نمونه‌وار؛ کامل نیست) |

فارسی روزمره (نمونه):

| نویسه | Code Point |
|-------|------------|
| ی فارسی | `U+06CC` |
| ي عربی | `U+064A` |
| ک فارسی | `U+06A9` |
| ك عربی | `U+0643` |
| نیم‌فاصله ZWNJ | `U+200C` |

## ۴. درخت تصمیم Mojibake

```text
متن غلط دیده می‌شود؟
├─ بایت‌ها را دارید؟
│  ├─ UTF-8 strict Decode موفق است؟
│  │  ├─ بله → مشکل احتمالاً Font / BiDi / Normalization است نه Encoding
│  │  └─ خیر → فایل باینری یا Encoding دیگر است
│  └─ الگوی «Ø³Ù„Ø§Ù…» یا Latin-1 روی UTF-8؟
│     └─ مسیر تعمیر آموزشی: latin-1 encode → utf-8 decode (پس از Backup)
├─ فقط در مرورگر خراب است؟
│  └─ Content-Type / meta charset را چک کن (فصل ۱۵)
├─ فقط در DB خراب است؟
│  └─ Charset اتصال + ستون؛ MySQL utf8 در برابر utf8mb4
└─ ترتیب حروف غلط ولی نویسه درست؟
   └─ BiDi / dir (فصل ۱۳) نه تبدیل Encoding
```

اگر دو سیستم یکی درست و یکی غلط نشان می‌دهند: Metadata مرز را مقایسه کنید، نه فقط داده را.

## ۵. چک‌لیست انتشار ویژگی i18n

- [ ] قرارداد UTF-8 در API و مستند نوشته شده است.
- [ ] HTTP `Content-Type` با charset مناسب (برای متن) اعلام می‌شود.
- [ ] HTML دارای `<meta charset="utf-8">` و در صورت امکان Header هم‌خوان است.
- [ ] فایل‌های منبع بدون BOM ناخواسته ذخیره شده‌اند.
- [ ] DB: `utf8mb4` / `UTF8` و Collation آگاهانه انتخاب شده است.
- [ ] تست CI شامل فارسی + عدد + یک Emoji است.
- [ ] طول UI با Grapheme Truncate شده است نه بایت خام.
- [ ] `dir` صفحه برای زبان غالب درست است؛ قطعهٔ مختلط Isolate دارد.
- [ ] Username/Slug: NFC + سیاست نویسه مستند است.
- [ ] نام فایل آپلودی Sanitize می‌شود؛ نمایش جدا از نام داخلی است.
- [ ] نسخهٔ Unicode/ICU محیط Staging ≈ Production برای Emoji حساس.
- [ ] لاگ خطا بایت نامعتبر را به‌صورت امن (hex کوتاه) ثبت می‌کند.

## ۶. چک‌لیست امنیت Unicode

- [ ] Decode UTF-8 سخت‌گیر؛ Overlong و Surrogate رد می‌شوند.
- [ ] Identifierها NFC یکدست قبل از Store و Compare.
- [ ] Allowlist برای Username/Slug وقتی یونیکد آزاد لازم نیست.
- [ ] دامنه با کتابخانهٔ IDNA؛ نمایش `xn--` در هشدارهای امنیتی.
- [ ] نام فایل: حذف/خنثی‌سازی RLO و کنترل‌های فریب BiDi.
- [ ] اعتماد نکردن به پسوند Visual برای نوع فایل.
- [ ] یک Pipeline Validation در همهٔ سرویس‌ها.
- [ ] بدون فیلتر Slash فقط روی بایت ASCII پیش از Decode کامل.
- [ ] بازبینی Homoglyph برای Display Nameهای عمومی (سطح تهدید متناسب).
- [ ] تست رگرسیون دفاعی — نه ذخیرهٔ Payload حمله در Repo عمومی بدون نیاز.

جزئیات: [فصل ۱۴](14-security-homoglyphs-idn-and-overlong.md).

## ۷. Cheat Sheet فرمان: Python و PowerShell

### Python

```python
"سلام".encode("utf-8").hex()
list(map(hex, map(ord, "سلام")))
import unicodedata
unicodedata.normalize("NFC", s)
unicodedata.name("س")
len("😀")           # Code Points
"😀".encode("utf-8")  # 4 bytes
```

Mojibake آزمایشگاهی (ساختگی):

```python
broken = "سلام".encode("utf-8").decode("latin-1")
fixed = broken.encode("latin-1").decode("utf-8")
```

### PowerShell

```powershell
[System.Text.Encoding]::UTF8.GetBytes("سلام") |
  ForEach-Object { '{0:X2}' -f $_ }

$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText("$PWD\a.txt", "سلام", $utf8NoBom)
Format-Hex -Path .\a.txt
```

### بررسی سریع Header

```powershell
(Invoke-WebRequest -Uri "https://example.com" -Method Head).Headers["Content-Type"]
```

```bash
curl -sI https://example.com | grep -i content-type
```

## ۸. پیوند به فصل‌ها

| فصل | موضوع |
|-----|--------|
| [۰۰](00-README.md) | فهرست و نقشهٔ مجموعه |
| [۰۱](01-prerequisites-bytes-ascii-and-code-pages.md) | بایت، ASCII، Code Page |
| [۰۲](02-what-is-unicode-characters-and-code-points.md) | Character و Code Point |
| [۰۳](03-utf-8-encoding.md) | UTF-8 |
| [۰۴](04-utf-16-utf-32-and-bom.md) | UTF-16، UTF-32، BOM |
| [۰۵](05-everyday-tools-editors-cli-and-browsers.md) | ابزار روزمره |
| [۰۶](06-persian-arabic-rtl-shaping-and-joining.md) | فارسی، RTL، Shaping |
| [۰۷](07-mojibake-detection-and-file-conversion.md) | Mojibake و تبدیل |
| [۰۸](08-strings-in-programming-languages.md) | رشته در زبان‌ها |
| [۰۹](09-normalization-nfc-nfd-nfkc-nfkd.md) | Normalization |
| [۱۰](10-grapheme-clusters-combining-marks-and-length.md) | Grapheme و طول |
| [۱۱](11-case-collation-and-locales.md) | Case، Collation، Locale |
| [۱۲](12-emoji-zwj-and-variation-selectors.md) | Emoji و ZWJ |
| [۱۳](13-bidi-algorithm-and-control-characters.md) | BiDi و کنترل‌ها |
| [۱۴](14-security-homoglyphs-idn-and-overlong.md) | امنیت Unicode |
| [۱۵](15-unicode-in-protocols-http-json-db-filenames.md) | HTTP، JSON، DB، فایل |
| [۱۶](16-icu-algorithms-internals-and-performance.md) | ICU و کارایی |
| [۱۷](17-hands-on-labs-and-expert-projects.md) | آزمایشگاه و پروژه |

پایان سطح Expert این مجموعه: لایه را نام ببرید، Encoding را اعلام کنید، Canonical را یکدست کنید، و قبل از حدس زدن اندازه بگیرید.
