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

# ۱۴. اشتباهات روزمرهٔ رمزنگاری

**هدف یادگیری:** رایج‌ترین Anti-Patternهای رمزنگاری در کد و عملیات را تشخیص دهید و برای هرکدام جایگزین دفاعی مشخص داشته باشید — بدون راهنمای Exploit.

**پیش‌نیاز:** فصل‌های ۵–۱۳ به‌ویژه Modeها، Hash، MAC، Password Hashing، RSA/ECC و Signature. اگر عجله دارید، حداقل [فصل ۳](03-encoding-vs-encryption-vs-hashing.md)، [۶](06-block-modes-ecb-cbc-ctr-gcm.md)، [۹](09-password-hashing-bcrypt-argon2.md) و [۱۳](13-digital-signatures.md).

**خروجی پایان فصل:** حداقل ده دام را نام می‌برید، برای هرکدام «به‌جای آن چه کنید» می‌نویسید، و یک چک‌لیست Review قبل از Production دارید.

**قبلی:** [فصل ۱۳ — امضای دیجیتال](13-digital-signatures.md) | **بعدی:** [فصل ۱۵ — PKI و زنجیرهٔ اعتماد](15-pki-certificates-and-trust-chains.md)

---

## ۱۴.۱ اصل واحد

بیشتر شکست‌های واقعی از «الگوریتم ضعیف روی کاغذ» نیست؛ از **ترکیب غلط، کلید بی‌مدیریت، و خاموش کردن بررسی‌های امنیتی** است. این فصل فهرست تعمیر است.

## ۱۴.۲ جدول دام → اصلاح

| دام | چرا خطرناک است (مفهومی) | اصلاح دفاعی |
|-----|-------------------------|-------------|
| Roll-your-own Crypto | باگ ظریف، بدون Peer Review | فقط کتابخانه و پروتکل استاندارد (TLS، AEAD، Argon2) |
| ECB Mode | الگوی Plaintext در Ciphertext دیده می‌شود | AES-GCM یا Mode امن دیگر از [فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md) |
| Hard-coded Key/Secret | نشت از Git و Image | Secret Manager / KMS؛ [فصل ۲۰](20-secrets-in-applications.md) |
| MD5 / SHA-1 برای Password | سریع و برای این کاربرد نامناسب | Argon2id یا bcrypt؛ [فصل ۹](09-password-hashing-bcrypt-argon2.md) |
| IV / NonceReuse | شکستن معنایی Modeهای حساس (مثل CTR/GCM) | Nonce یکتا per کلید؛ ترجیحاً API که خودش مدیریت می‌کند |
| JWT `alg: none` یا پذیرش الگوریتم از Header | جعل Token بدون کلید | Whitelist الگوریتم؛ Ignore `none`؛ [فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md) |
| Disable TLS Verify | MITM روی HTTPS | Verify کامل زنجیره؛ فقط در Test ایزوله با جایگزین کنترل‌شده |
| Hash به‌جای MAC روی API | مهاجم پیام+Digest را عوض می‌کند | HMAC یا Signature؛ [فصل ۸](08-mac-hmac-and-integrity-with-key.md) |
| AES بدون Integrity | دستکاری Ciphertext | AEAD (GCM و مشابه) |
| کلید کوتاه / تکراری / از ساعت سیستم | Entropy ضعیف | CSPRNG؛ [فصل ۴](04-randomness-entropy-csprng.md) |

## ۱۴.۳ Roll-your-own و «از روی بلاگ پیاده کردم»

علائم:

- Cipher خود نوشته‌شده؛
- «XOR با کلید تکراری»؛
- پروتکل Handshake در چند صد خط بدون Formal Spec؛
- کپی snippte قدیمی با `PKCS1Padding` و ECB.

اصلاح: نیاز را به یکی از قالب‌های استاندارد نگاشت کنید (TLS برای کانال، AES-GCM برای داده در Rest با کلید از KMS، Argon2 برای Password). اگر پروتکل جدید لازم است، طراحی را با متخصص Review کنید ([فصل ۲۳](23-protocol-design-principles.md)) — در Production حدس نزنید.

## ۱۴.۴ ECB و Mode غلط

ECB هر بلوک را جدا رمز می‌کند؛ تصویر یا دادهٔ تکراری الگوی خود را لو می‌دهد. حتی اگر «فقط برای تست» باشد، به Production نرسید.

اصلاح پیش‌فرض: **AES-256-GCM** (یا ChaCha20-Poly1305 جایی که مناسب است). اگر مجبور به CBC هستید، Encrypt-then-MAC درست و IV تصادفی — ولی ترجیح با AEAD بماند.

## ۱۴.۵ کلید در کد، Config عمومی، لاگ

```text
بد:  const KEY = "SuperSecret123";
بد:  aws_secret در README
بد:  Private Key در Image لایهٔ Docker عمومی
```

اصلاح:

- Secret را Inject کنید (محیط، Vault، Cloud KMS)؛
- Git History را اگر Secret commit شده طبق سیاست سازمان پاکسازی/Rotate کنید (کلید لو‌رفته را سوزانده فرض کنید)؛
- لاگ درخواست/پاسخ را از فیلدهای حساس Sanitize کنید.

## ۱۴.۶ Password و Hash سریع

MD5/SHA1/SHA256 Alone برای Password یعنی Verifier سریع و بدون هزینهٔ عمدی. Salt ثابت یا بدون Salt هم جدول‌های پیش‌محاسبه را ممکن می‌کند.

اصلاح: Argon2id یا bcrypt با پارامتر بنچمارک‌شده؛ Lazy Rehash؛ هرگز Plaintext «برای پشتیبانی».

## ۱۴.۷ IV و Nonce

- IV تصادفی و غیرمخفی برای CBC؛ هرگز ثابت در کد.
- برای GCM: Nonce یکتا برای هر Encryption با همان کلید؛Reuse = شکست یکپارچگی/محرمانگی در مدل استاندارد.
- شمارنده را اگر دستی است با دقت طراحی کنید یا از کتابخانه‌ای استفاده کنید که Random Nonce با اندازهٔ کافی می‌دهد و محدودیت حجم per کلید را رعایت می‌کند.

## ۱۴.۸ JWT و Token

دام‌های پرتکرار:

- پذیرش `alg=none`؛
- اعتماد به `alg` ارسالی کلاینت برای انتخاب کلید (مثلاً حملهٔ الگوریتم‌مبادله در پیاده‌سازی‌های سهل‌انگار)؛
- Secret کوتاه برای HS256؛
- نگه‌داشتن Token در LocalStorage بدون ارزیابی XSS؛
- عمر خیلی بلند بدون Revocation.

اصلاح: کتابخانهٔ به‌روز، الگوریتم ثابت در سرور، کلید قوی، `exp`/`nbf`، و جزئیات در فصل ۱۸.

## ۱۴.۹ خاموش کردن بررسی TLS

`InsecureSkipVerify = true`، غیرفعال کردن اعتبار Certificate در موبایل، یا Proxy شرکتی بدون Pinning درست، کانال را به HTTP خوش‌بینانه نزدیک می‌کند.

اصلاح:

- در Production همیشه Verify؛
- برای Certificate داخلی، CA داخلی را به Trust Store اضافه کنید نه اینکه Verify را خاموش کنید؛
- برای تست، محیط Fake CA کنترل‌شده — نه کپی همان فلگ به Staging عمومی.

## ۱۴.۱۰ چند دام تکمیلی کوتاه

- **Base64 به‌عنوان رمز:** فقط Encoding؛ [فصل ۳](03-encoding-vs-encryption-vs-hashing.md).
- **رمز دوطرفه برای Password Login:** به‌جای آن Hash؛ Reset جدا.
- **MAC روی Plaintext سپس Encrypt بدون طرح استاندارد:** به AEAD کوچ کنید.
- **کلید RSA-1024 یا SHA-1 در Certificate جدید:** ارتقا دهید؛ [فصل ۱۵](15-pki-certificates-and-trust-chains.md).
- **مقایسهٔ Token با `==` غیر ثابت‌زمان در مسیر حساس:** از Compare امن کتابخانه استفاده کنید.
- **کپی کردن Ciphertext نمونه از Document در Production به‌عنوان کلید:** نمونه‌ها Secret نیستند.

## ۱۴.۱۱ چک‌لیست Review قبل از Merge

- [ ] هیچ Cipher یا پروتکل خودساخته در مسیر امنیتی نیست.
- [ ] برای داده: AEAD؛ برای Password: Argon2/bcrypt؛ برای کانال: TLS با Verify.
- [ ] Secret در کد یا Image نیست؛ Rotation مشخص است.
- [ ] IV/NonceReuse غیرممکن یا با سیاست کلید محدود شده است.
- [ ] JWT/API Auth الگوریتم را Whitelist می‌کند؛ `none` نیست.
- [ ] ECB و MD5/SHA1 برای Password در Diff دیده نمی‌شود.
- [ ] خطاهای Crypto بلعیده نمی‌شوند؛ Verify شکست = رد درخواست.
- [ ] وابستگی‌های Crypto به‌روز و بدون Advisory بحرانی‌اند.

## ۱۴.۱۲ آزمایش فکری — بازبینی یک PR فرضی

در یک Pull Request می‌بینید:

1. `AES/ECB/PKCS5Padding` برای کارت بانکی؛
2. `MessageDigest.getInstance("MD5")` برای ذخیرهٔ رمز؛
3. `verify = false` روی کلاینت HTTP به API پرداخت؛
4. کلید در ثابت کلاس `Utils`.

برای هر خط، یک جملهٔ رد Review و یک جایگزین بنویسید. اگر فقط یکی را درست کنید و بقیه بماند، آیا «رمزنگاری داریم» کافی است؟

---

**جمع‌بندی:** امنیت روزمره یعنی اجتناب از ECB، کلید سخت‌کد، Hash سریع برای Password، NonceReuse، JWT بدون الگوریتم ثابت، و TLS بدون Verify. با این فصل سطح Daily Use کامل می‌شود. ادامهٔ مسیر اعتماد و هویت روی وب: [فصل ۱۵ — PKI، Certificate و زنجیرهٔ اعتماد](15-pki-certificates-and-trust-chains.md).
