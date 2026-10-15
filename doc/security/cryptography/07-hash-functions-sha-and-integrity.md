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

# ۷. توابع Hash: SHA و Integrity

**هدف یادگیری:** خواص امنیتی Hash (Preimage، Second-Preimage، Collision) را بشناسید؛ SHA-256/SHA-3 را در جای درست به‌کار ببرید؛ و بدانید Hash رمزگذاری نیست و برای Integrity با کلید اغلب به MAC نیاز دارید.

**پیش‌نیاز:** تفاوت Encoding/Encryption/Hash از [فصل ۳](03-encoding-vs-encryption-vs-hashing.md)؛ ایدهٔ Integrity از [فصل ۱](01-mental-model-crypto-goals.md). Modeها و AEAD در [فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md) مفیدند ولی اجباری نیستند.

**خروجی پایان فصل:** برای Checksum فایل، اثر انگشت گواهی، و «هش کنار داده بدون کلید» تصمیم درست می‌گیرید و دام Length-Extension را در حد آگاهی می‌شناسید.

**قبلی:** [فصل ۶ — Modeهای بلوکی](06-block-modes-ecb-cbc-ctr-gcm.md) | **بعدی:** [فصل ۸ — MAC، HMAC و یکپارچگی با کلید](08-mac-hmac-and-integrity-with-key.md)

---

## ۷.۱ Hash Function چیست؟

یک **Cryptographic Hash Function** پیام با طول دلخواه را به **Digest** با طول ثابت می‌نگارد:

```text
H: {0,1}*  →  {0,1}^n
مثال: SHA-256 → n = 256 بیت (۳۲ بایت)
```

خواص مهندسی روزمره:

- **Deterministic:** همان ورودی → همان Digest؛
- **ثابت‌طول:** مستقل از اندازهٔ فایل؛
- **Avalanche:** تغییر یک بیت ورودی → Digest به‌ظاهر تصادفی و متفاوت؛
- **سریع** نسبت به Password Hashing (و این سرعت برای رمز عبور نقطهٔ ضعف است).

Hash فشرده‌سازی با زیان اطلاعات است: از Digest نمی‌توانید به‌طور عملی پیام را بازسازی کنید — و اصلاً برای بازسازی طراحی نشده.

## ۷.۲ سه مقاومت کلاسیک

برای درک «قوی بودن» Hash، سه مفهوم را جدا کنید:

### Preimage Resistance (مقاومت پیش‌تصویر)

داده‌شده Digest `d`، یافتن هر پیام `m` با `H(m)=d` باید سخت باشد. این با «یک‌طرفه بودن» روزمره هم‌خوان است.

### Second-Preimage Resistance (مقاومت پیش‌تصویر دوم)

داده‌شده پیام `m1`، یافتن `m2 ≠ m1` با همان Digest باید سخت باشد. برای Integrity مهم است: دشمن نتواند سند دیگری با همان Hash سند شما بسازد وقتی سند اصلی را دارد.

### Collision Resistance (مقاومت برخورد)

یافتن هر جفت `m1 ≠ m2` با `H(m1)=H(m2)` باید سخت باشد — حتی اگر دشمن آزادی انتخاب هر دو را داشته باشد.

Collision معمولاً از Second-Preimage «آسان‌تر» در نظریهٔ Birthdays است؛ به همین دلیل طول Digest و بازنشستگی الگوریتم‌ها مهم‌اند. MD5 و SHA-1 از نظر Collision برای بسیاری کاربردهای امنیتی منسوخ‌اند.

| خاصیت | دشمن چه می‌خواهد؟ | کاربرد ذهنی |
|-------|-------------------|-------------|
| Preimage | از Digest به پیام برسد | ذخیرهٔ اثر انگشت Secret نیست، ولی حدس فضای کوچک جداست |
| Second-preimage | جایگزین برای پیام معلوم | دستکاری فایل با حفظ Digest |
| Collision | دو پیام با Digest یکسان | امضا روی Hash، برخی ساختارهای تعهد |

## ۷.۳ خانوادهٔ SHA: SHA-256 و SHA-3

### SHA-2 (رایج: SHA-256، SHA-512)

استاندارد پرکاربرد در TLS، Git (بسته به نسخه/تنظیم)، Certificate Fingerprint، و بی‌شمار پروتکل. SHA-256 انتخاب پیش‌فرض امن و همه‌جا موجود برای Hash عمومی است.

### SHA-3 (Keccak)

استاندارد جدیدتر با ساختار داخلی متفاوت (Sponge). وقتی می‌خواهید تنوع الگوریتمی یا الزام مشخصات دارید مفید است. برای اکثر اپ‌های جدید، SHA-256 همچنان پیش‌فرض معقول است مگر دلیل روشن.

### چه چیز را انتخاب نکنید برای امنیت تازه؟

- **MD5** — فقط Checksum غیر امنیتی یا سازگاری میراث؛
- **SHA-1** — برای امضا و Collision-sensitive منسوخ؛
- Hashهای غیررمزنگاری (CRC32، Adler) — برای خطای تصادفی کانال خوب‌اند، نه برای دشمن Active.

## ۷.۴ Integrity با Hash: چه وقت کافی است؟

سناریوی درست:

```text
فایل نصب‌کننده از سایت رسمی روی HTTPS
  + Digest منتشرشده روی همان کانال اعتماد (یا بهتر: Signature)
  → کاربر Digest را مقایسه می‌کند
```

اینجا Hash به شما می‌گوید فایل با آنچه منتشرکننده ادعا کرده یکی است — **به شرطی که خود Digest از جای قابل‌اعتماد آمده باشد**.

سناریوی ناکافی:

```text
فایل و فایل.sha256 هر دو روی HTTP بدون اعتماد
```

دشمن Active می‌تواند هر دو را با هم عوض کند. Hash Alone کانال را امن نمی‌کند؛ فقط فشرده می‌کند.

برای یکپارچگی وقتی دشمن می‌تواند داده را روی کانال/ذخیره عوض کند و شما Secret مشترک دارید → **MAC/HMAC** ([فصل ۸](08-mac-hmac-and-integrity-with-key.md)). وقتی کلید متقارن و محرمانگی با هم لازم است → **AEAD**. وقتی Third Party باید بدون Secret مشترک Verify کند → **Digital Signature** ([فصل ۱۳](13-digital-signatures.md)).

## ۷.۵ Hash رمزگذاری نیست

دام تکراری از [فصل ۳](03-encoding-vs-encryption-vs-hashing.md):

| نیاز | Hash؟ | به‌جای آن |
|------|-------|----------|
| بعداً بخوانم | خیر | Encryption |
| رمز عبور ذخیره کنم | نه Hash خام سریع | Password Hashing |
| کسی نخواند | خیر | Encryption |
| اثر انگشت ثابت | بله | — |
| یکپارچگی در برابر دشمن با دسترسی نوشتن بدون کلید | معمولاً خیر Alone | MAC / Signature / AEAD |

Hash کردن شمارهٔ کارت و ذخیرهٔ Digest، «توکنیزاسیون» واقعی نیست و برای دادهٔ قابل‌حدس یا فضای کوچک، مدل تهدید جدا می‌خواهد. طراحی Tokenization استاندارد و Encryption را با محصول/Compliance هماهنگ کنید.

## ۷.۶ Length-Extension: آگاهی سطح بالا

برخی Hashهای مبتنی بر Merkle–Damgård (مثل SHA-256) خاصیتی دارند به نام **Length-Extension**: اگر `H(message)` را بدانید و طول `message` را (با دانش Padding)، در برخی شرایط می‌توان بدون دانستن `message` مقدار `H(message || suffix)` را برای پسوندهایی ساخت.

چرا برای برنامه‌نویس مهم است؟

- ساختن «MAC خانگی» به شکل `H(secret || message)` ایدهٔ خطرناکی است؛ Length-Extension یکی از دلایل مفهومی است که این ساخت رد می‌شود.
- **HMAC** دقیقاً برای MAC استاندارد با Hash طراحی شده و این کلاس اشتباه را دور می‌زند.

نیازی نیست حمله را پیاده کنید؛ فقط قاعده را به‌خاطر بسپارید:

```text
هرگز MAC خودتان را با Hash خام نسازید → از HMAC / KMAC / AEAD استفاده کنید
```

جزئیات HMAC در [فصل ۸](08-mac-hmac-and-integrity-with-key.md).

## ۷.۷ کاربردهای درست روزمره

1. **Fingerprint گواهی یا کلید عمومی** — نمایش کوتاه برای مقایسهٔ انسانی (همراه با کانال اعتماد).
2. **Deduplication و Cache Key** — با آگاهی که Collision عمدی برای مهاجم جداست.
3. **ساختارهای داده** — Merkle Tree، Content-Addressable Storage.
4. **Commit و یکپارچگی توزیع** — وقتی Signature یا کانال اعتماد بالای Digest باشد.
5. **ورودی KDF و پروتکل‌ها** — فقط طبق مشخصات استاندارد، نه اختراع.

## ۷.۸ مقایسهٔ سریع با همسایه‌ها

```text
Hash خام     → اثر انگشت؛ بدون کلید
HMAC         → Integrity/Authenticity با کلید مشترک
Password Hash→ Slow hash + Salt برای Credential
AES-GCM Tag  → یکپارچگی همراه محرمانگی
Signature    → Authenticity قابل Verify عمومی
```

## ۷.۹ اشتباهات رایج

1. ذخیرهٔ رمز عبور با SHA-256 Alone.
2. اعتماد به MD5/SHA-1 برای امنیت.
3. گذاشتن Digest کنار فایل روی کانال غیرقابل‌اعتماد و نامیدن آن «امن».
4. `H(secret||message)` به‌جای HMAC.
5. فرض اینکه «Hash برگشت‌ناپذیر است پس برای دادهٔ کوتاه محرمانه کافی است» — فضای حدس را فراموش نکنید؛ برای محرمانگی Encryption یا ساخت استاندارد دیگر لازم است.

## ۷.۱۰ مرز این فصل

این فصل Collision واقعی نمی‌سازد و روش Length-Extension عملی نمی‌دهد. فقط برای انتخاب ابزار و اجتناب از MAC خانگی است. قدم بعدی طبیعی: [فصل ۸ — MAC و HMAC](08-mac-hmac-and-integrity-with-key.md).

---

**جمع‌بندی:** Hash اثر انگشت یک‌طرفه با طول ثابت است. Preimage، Second-Preimage و Collision را قاطی نکنید. SHA-256 پیش‌فرض عمومی خوب است؛ MD5/SHA-1 را برای امنیت تازه کنار بگذارید. Hash ≠ Encryption. برای یکپارچگی با دشمن Active معمولاً به کلید (MAC) یا امضا یا AEAD نیاز دارید. از Length-Extension به‌عنوان دلیل اجتناب از MAC خانگی آگاه باشید.

### چک‌لیست خودآزمایی

- [ ] سه مقاومت Preimage / Second-Preimage / Collision را با یک جمله توضیح می‌دهید.
- [ ] یک سناریوی کافی و یک ناکافی برای Integrity فقط با Hash نوشته‌اید.
- [ ] می‌دانید چرا `H(secret||msg)` توصیه نمی‌شود.
- [ ] SHA-256 را از Password Hashing جدا می‌کنید.
- [ ] لینک بعدی (HMAC) را می‌دانید کجا به کارتان می‌آید.

**قبلی:** [فصل ۶ — Modeهای بلوکی](06-block-modes-ecb-cbc-ctr-gcm.md) | **بعدی:** [فصل ۸ — MAC، HMAC و یکپارچگی با کلید](08-mac-hmac-and-integrity-with-key.md)
