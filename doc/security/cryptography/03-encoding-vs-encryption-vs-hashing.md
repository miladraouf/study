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

# ۳. Encoding در برابر Encryption در برابر Hashing

**هدف یادگیری:** Encoding، Encryption، Hashing و Password Hashing را از هم جدا کنید و دیگر Base64 یا Hex را «رمز» ننامید.

**پیش‌نیاز:** [فصل ۱](01-mental-model-crypto-goals.md) و ایدهٔ Threat Model از [فصل ۲](02-cia-threat-model-and-adversary.md).

**خروجی پایان فصل:** با یک جدول تصمیم می‌گویید برای هر نیاز کدام ابزار است، و حداقل چهار دام رایج اشتباه‌گرفتن را تشخیص می‌دهید.

**قبلی:** [فصل ۲ — CIA، Threat Model و دشمن](02-cia-threat-model-and-adversary.md) | **بعدی:** [فصل ۴ — تصادفی بودن، Entropy و CSPRNG](04-randomness-entropy-csprng.md)

---

## ۳.۱ چهار کار متفاوت، چهار ابزار

برنامه‌نویس‌ها این واژه‌ها را قاطی می‌کنند چون همه «رشته را عوض می‌کنند». از نظر امنیتی کاملاً جدایند:

| ابزار | برگشت‌پذیر؟ | نیاز به Secret؟ | هدف اصلی |
|-------|-------------|-----------------|----------|
| **Encoding** (کدگذاری نمایش) | بله، بدون کلید | خیر | انتقال/نمایش امن برای کانال (نه محرمانگی) |
| **Encryption** (رمزگذاری) | بله، با کلید | بله (Key) | Confidentiality |
| **Hashing** (چکیدهٔ یک‌طرفه) | خیر (از نظر عملی) | خیر* | Integrity / اثر انگشت ثابت |
| **Password Hashing** (هش ویژهٔ رمز عبور) | خیر | دارد Salt و پارامتر هزینه | ذخیرهٔ Credential به‌صورت غیرقابل‌بازیابی آسان |

\* MAC و HMAC هش «با کلید»اند و در [فصل ۸](08-mac-hmac-and-integrity-with-key.md) می‌آیند — با Hash خام فرق دارند.

## ۳.۲ Encoding: Base64، Hex، URL Encoding

Encoding قالب بایت‌ها را عوض می‌کند تا در متن، JSON، URL یا ایمیل جا شوند. **هیچ محرمانگی‌ای اضافه نمی‌کند.**

- **Base64:** بایت‌های دودویی → حروف ASCII امن برای متن. هر کسی Decode می‌کند.
- **Hex:** هر بایت دو رقم شانزده‌شانزدهی؛ برای Debug و کلید خام رایج است.
- **URL Encoding / Percent-encoding:** کاراکترهای خاص URL را escape می‌کند.

مثال ذهنی:

```text
Plaintext:  "hello"
Base64:     aGVsbG8=
```

دیدن `aGVsbG8=` حس «رمز» می‌دهد چون ناخواناست. برای انسان ناخواناست؛ برای برنامه یک Decode است. اگر Token یا «Secret» فقط Base64 است، در Threat Model شما Confidentiality وجود ندارد.

کاربرد درست Encoding:

- گذاشتن Ciphertext یا کلید خام داخل JSON/XML؛
- نمایش Digest در لاگ؛
- انتقال بایت در پروتکل متنی.

Encoding اغلب **بعد از** Encryption یا Hash می‌آید، نه به‌جای آن‌ها.

## ۳.۳ Encryption: برگشت با کلید

Encryption الگوریتم + کلید است. بدون کلید (یا با کلید اشتباه)، نباید بتوان محتوا را خواند.

خواص کلیدی:

- خروجی به کلید وابسته است؛
- Decrypt معکوس کنترل‌شده است؛
- هدف: Confidentiality (و با AEAD همراه Integrity).

دام: ذخیرهٔ کلید کنار Ciphertext در همان جدول بدون کنترل دسترسی، Encryption را به Encoding گران تبدیل می‌کند.

جزئیات AES و کلید در [فصل ۵](05-symmetric-primitives-aes-and-keys.md)؛ Modeها در [فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md).

## ۳.۴ Hashing: اثر انگشت ثابت

Cryptographic Hash Function ورودی با طول دلخواه را به Digest با طول ثابت می‌نگارد:

```text
SHA-256("report.pdf") → 32 بایت Digest
```

خواص مطلوب (جزئیات در [فصل ۷](07-hash-functions-sha-and-integrity.md)):

- Deterministic: همان ورودی → همان خروجی؛
- یک‌طرفه از نظر عملی (Preimage Resistance)؛
- تغییر کوچک ورودی → Digest کاملاً متفاوت (Avalanche).

کاربرد درست:

- Integrity Checksum وقتی Digest از کانال جدا و قابل‌اعتماد می‌رسد؛
- ساختارهای داده (Merkle Tree، Git)؛
- مشتق‌سازی در پروتکل‌ها (با احتیاط و ساختار استاندارد).

کاربرد نادرست:

- «رمز کردن» داده برای بعداً خواندن — Hash برگشت ندارد؛
- ذخیرهٔ رمز عبور فقط با SHA-256 سریع — در برابر حدس رمز عبور ضعیف است (به Password Hashing نیاز دارید).

## ۳.۵ Password Hashing جداست

Password Hashing (مثل bcrypt، Argon2، scrypt) عمداً:

- **کند و هزینه‌بر** است (Memory-hard / CPU-hard)؛
- **Salt** یکتا دارد تا دو کاربر با یک رمز، Digest یکسان نسازند؛
- برای Verify طراحی شده، نه Encrypt و Decrypt.

هرگز رمز عبور را با AES «برای بازیابی بعدی» ذخیره نکنید مگر محصول صریحاً Password Manager با کلید کاربر باشد. مدل عادی وب‌اپ: فقط Verify با Password Hash.

عمق در [فصل ۹](09-password-hashing-bcrypt-argon2.md).

## ۳.۶ جدول تصمیم سریع

| نیاز شما | انتخاب | انتخاب غلط رایج |
|----------|--------|-----------------|
| بایت را در JSON بگذارم | Base64 / Hex | «پس امن شد» |
| کسی نتواند محتوا را بخواند | Encryption (+ کلید امن) | Base64، Hash |
| بفهمم فایل عوض شده | Hash یا بهتر MAC/Signature | Encoding |
| رمز عبور در DB | Argon2 / bcrypt | AES، SHA-256 Alone، Base64 |
| API بداند Request از شریک است | HMAC یا Signature | Hash بدون کلید |
| بعداً همان داده را بخوانم | Encryption | Hash |

## ۳.۷ زنجیرهٔ رایج درست

یک الگوی سالم برای فیلد حساس در API:

```text
Plaintext
  → Encrypt (AEAD) با کلید از KMS
  → Base64 برای JSON
  → ارسال روی HTTPS
```

و برای رمز عبور:

```text
Password (از کاربر)
  → Password Hash (Argon2id + Salt)
  → ذخیرهٔ Digest در DB
  → هرگز Plaintext را لاگ نکنید
```

توجه: HTTPS هم Encoding نیست؛ پروتکل امن با Encryption و Authenticity است ([فصل ۱۶](16-tls-how-https-actually-works.md)).

## ۳.۸ دام‌های مفهومی (بدون Exploit)

1. **JWT فقط Base64 است در ظاهر** — بخش Payload واقعاً Encoding است؛ امنیت از Signature/MAC می‌آید. الگوریتم `none` یعنی Authenticity حذف شده ([فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md)).
2. **«Hash کردم پس کسی نمی‌خواند»** — برای دادهٔ کوتاه و قابل‌حدس، Hash خام ممکن است با حدس آفلاین تطبیق داده شود؛ برای رمز عبور، الگوریتم ویژه لازم است. این فصل روش حمله نمی‌دهد؛ فقط می‌گوید مدل تهدید فرق دارد.
3. **دو بار Base64** — امنیت اضافه نمی‌کند؛ فقط باگ Decode می‌سازد.
4. **Encrypt با کلید hard-code در کلاینت موبایل** — کلید قابل استخراج است؛ Threat Model بشکند.
5. **مقایسهٔ Hash فایل از HTTP بدون کانال اعتماد** — مهاجم Active می‌تواند فایل و Hash را با هم عوض کند؛ به HTTPS یا Signature نیاز دارید.

## ۳.۹ آزمایش فکری

برای هر مورد بگویید Encoding / Encryption / Hash / Password Hash:

1. نمایش Thumbprint گواهی در UI ادمین؛
2. ذخیرهٔ Refresh Token در DB طوری که سرور بعداً آن را بخواند و مقایسه کند؛
3. ذخیرهٔ رمز ورود کاربر؛
4. چسباندن کلید AES خام داخل متغیر محیطی متنی.

(راهنما: ۱ Hash یا Fingerprint نمایشی؛ ۲ اگر خود Token Secret است، Hash کردن Token برای ذخیره رایج است یا Encryption بسته به نیاز خواندن؛ ۳ Password Hash؛ ۴ Encoding نمایش کلید نیست — مشکل Key Management است.)

## ۳.۱۰ مرز این فصل

الگوریتم‌ها را اینجا انتخاب نهایی نمی‌کنید. فقط برچسب اشتباه را برمی‌دارید. تصادفی بودن امن در [فصل ۴](04-randomness-entropy-csprng.md)؛ Hash عمیق در [فصل ۷](07-hash-functions-sha-and-integrity.md).

---

**جمع‌بندی:** Encoding برای قالب است. Encryption برای محرمانگی با کلید است. Hash برای اثر انگشت یک‌طرفه است. Password Hashing خانوادهٔ جدا با Salt و هزینه است. ناخوانا بودن ≠ امن بودن.

### خودآزمایی

1. چرا Base64 محرمانگی نمی‌دهد؟
2. یک سناریو بگویید که Hash درست است و Encryption غلط.
3. فرق Hash معمولی با Password Hashing در یک جمله؟

**قبلی:** [فصل ۲ — CIA، Threat Model و دشمن](02-cia-threat-model-and-adversary.md) | **بعدی:** [فصل ۴ — تصادفی بودن، Entropy و CSPRNG](04-randomness-entropy-csprng.md)
