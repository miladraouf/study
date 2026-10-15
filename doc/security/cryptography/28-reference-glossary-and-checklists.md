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

# ۲۸. واژه‌نامه، چک‌لیست و مرجع فشرده

**هدف یادگیری:** هنگام طراحی، Code Review یا حادثه، بدون ورق زدن همهٔ فصل‌ها به تعریف کوتاه، چک‌لیست Production و درخت تصمیم برسید و به فصل عمیق لینک بگیرید.

**پیش‌نیاز:** هیچ برای مرور؛ برای فهم عمیق، لینک هر اصطلاح را دنبال کنید.

**خروجی پایان فصل:** یک برگهٔ مرجع کنار دست دارید که قبل از Production و بعد از Labهای [۲۷](27-hands-on-labs-and-expert-projects.md) قابل استفاده است.

**قبلی:** [فصل ۲۷ — آزمایشگاه و پروژه‌ها](27-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۱. درخت تصمیم سریع

```text
داده در Transit؟
  → TLS 1.2+ درست‌پیکربندی؛ Certificate Validate شود [۱۶][۱۵]

داده در Rest (فیلد/فایل)؟
  → AES-GCM یا ChaCha20-Poly1305 + کلید از KMS؛ version|key_id|nonce [۱۷][۱۹][۲۱]

رمز عبور کاربر؟
  → Argon2id (یا bcrypt)؛ نه SHA/MD5 alone [۰۹]

یکپارچگی با کلید مشترک (Webhook)؟
  → HMAC-SHA256 + compare_digest + Timestamp [۰۸][۲۲]

هویت/ادعا برای Client؟
  → JWT/JWS با RS256 یا ES256؛ Allow-list alg؛ Verify اجباری [۱۸]

نیاز به عدم انکار یا کلید عمومی گسترده؟
  → Digital Signature + مدیریت کلید خصوصی در KMS/HSM [۱۳][۲۶]

دادهٔ بلندعمر و نگرانی کوانتوم؟
  → Inventory + Hybrid/PQC Roadmap؛ Panic نکنید [۲۴]

کلید Root / CA / پرداخت؟
  → HSM یا Cloud HSM + Dual Control [۲۶]

وسوسهٔ پروتکل خودساخته؟
  → توقف؛ استاندارد را ترکیب کنید؛ Design Note بنویسید [۲۳]
```

---

## ۲. واژه‌نامهٔ کلیدواژه‌ها

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| Confidentiality | محرمانگی؛ فقط مجازها بخوانند | [۰۱](01-mental-model-crypto-goals.md) |
| Integrity | یکپارچگی؛ تغییر تشخیص داده شود | [۰۱](01-mental-model-crypto-goals.md)، [۰۷](07-hash-functions-sha-and-integrity.md) |
| Authenticity | اصالت فرستنده/منبع | [۰۱](01-mental-model-crypto-goals.md)، [۱۳](13-digital-signatures.md) |
| Threat Model | مدل تهدید و دشمن | [۰۲](02-cia-threat-model-and-adversary.md) |
| Encoding | بازنمایی (Base64…)؛ رمز نیست | [۰۳](03-encoding-vs-encryption-vs-hashing.md) |
| Encryption | رمزگذاری قابل‌بازگشت با کلید | [۰۳](03-encoding-vs-encryption-vs-hashing.md) |
| Hash | خلاصهٔ یک‌طرفه | [۰۳](03-encoding-vs-encryption-vs-hashing.md)، [۰۷](07-hash-functions-sha-and-integrity.md) |
| Entropy / CSPRNG | تصادفی امن برای کلید و Nonce | [۰۴](04-randomness-entropy-csprng.md) |
| AES | رمز متقارن بلوکی استاندارد | [۰۵](05-symmetric-primitives-aes-and-keys.md) |
| ECB / CBC / CTR / GCM | Modeهای بلوکی؛ ECB معمولاً مردود | [۰۶](06-block-modes-ecb-cbc-ctr-gcm.md) |
| Nonce / IV | مقدار یک‌بارمصرف/راه‌انداز | [۰۶](06-block-modes-ecb-cbc-ctr-gcm.md)، [۱۷](17-aead-authenticated-encryption.md) |
| MAC / HMAC | کد اصالت پیام با کلید | [۰۸](08-mac-hmac-and-integrity-with-key.md) |
| Password Hashing | Hash کند و Saltدار برای رمز عبور | [۰۹](09-password-hashing-bcrypt-argon2.md) |
| Argon2 / bcrypt | الگوریتم‌های پیشنهادی Password | [۰۹](09-password-hashing-bcrypt-argon2.md) |
| RSA | رمز/امضای نامتقارن کلاسیک | [۱۰](10-asymmetric-rsa-and-key-pairs.md) |
| Diffie–Hellman | توافق کلید | [۱۱](11-key-exchange-diffie-hellman.md) |
| ECC / ECDH / ECDSA | منحنی بیضوی کاربردی | [۱۲](12-elliptic-curves-ecc-practical.md) |
| Digital Signature | امضای دیجیتال | [۱۳](13-digital-signatures.md) |
| PKI / Certificate | زیرساخت کلید عمومی و گواهی | [۱۵](15-pki-certificates-and-trust-chains.md) |
| Trust Chain | زنجیره تا Root مورد اعتماد | [۱۵](15-pki-certificates-and-trust-chains.md) |
| TLS / HTTPS | امنیت کانال روی شبکه | [۱۶](16-tls-how-https-actually-works.md) |
| AEAD | رمز احراز هویت‌شده (مثلاً AES-GCM) | [۱۷](17-aead-authenticated-encryption.md) |
| AAD | دادهٔ مرتبط احراز‌شده؛ رمز نمی‌شود | [۱۷](17-aead-authenticated-encryption.md) |
| JWT / JWS | توکن ادعایی؛ باید Verify شود | [۱۸](18-jwt-tokens-and-crypto-pitfalls.md) |
| KMS / Rotation | مدیریت و چرخش کلید | [۱۹](19-key-management-rotation-kms.md) |
| Secret Management | نگهداری راز خارج از کد | [۲۰](20-secrets-in-applications.md) |
| Side Channel | نشت از زمان/Cache/خطا | [۲۲](22-side-channels-and-constant-time-basics.md) |
| Constant-Time Compare | مقایسه با زمان مستقل از Secret | [۲۲](22-side-channels-and-constant-time-basics.md) |
| Fail Closed | در شکست Crypto، رد کردن نه باز کردن | [۲۳](23-protocol-design-principles.md) |
| Downgrade Resistance | جلوگیری از تنزل به حالت ضعیف | [۲۳](23-protocol-design-principles.md) |
| Crypto Agility | توانایی تعویض الگوریتم/نسخه | [۲۳](23-protocol-design-principles.md)، [۲۴](24-post-quantum-cryptography-intro.md) |
| PQC | رمزنگاری پساکوانتومی | [۲۴](24-post-quantum-cryptography-intro.md) |
| ML-KEM (Kyber) | KEM استاندارد NIST | [۲۴](24-post-quantum-cryptography-intro.md) |
| ML-DSA (Dilithium) | امضای استاندارد NIST | [۲۴](24-post-quantum-cryptography-intro.md) |
| Hybrid TLS | ترکیب کلاسیک + PQC در توافق کلید | [۲۴](24-post-quantum-cryptography-intro.md) |
| IND-CPA / IND-CCA | مفاهیم محرمانگی در برابر دشمن | [۲۵](25-cryptographic-hardness-and-security-notions.md) |
| 128-bit Security | مرتبهٔ 2^128 کار برای حملهٔ عمومی | [۲۵](25-cryptographic-hardness-and-security-notions.md) |
| HSM | ماژول سخت‌افزاری کلید | [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) |
| TPM | ریشهٔ اعتماد دستگاه/Boot | [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) |
| Attestation | گزارش امضاشده از وضعیت/هویت سخت‌افزار | [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) |
| Secure Enclave / TEE | اجرای ایزوله‌تر با کلید محافظت‌شده | [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) |

---

## ۳. چک‌لیست قبل از Production (نسخهٔ استاد)

### ۳.۱ اهداف و تهدید

1. Confidentiality / Integrity / Authenticity جدا نوشته شده؟
2. دشمن Active روی شبکه در مدل هست؟
3. عمر حساسیت داده مشخص است؟

### ۳.۲ Transit و Rest

4. TLS حداقل ۱.۲ (ترجیح ۱.۳)؛ Validation کامل Certificate؟
5. دادهٔ حساس at Rest با AEAD و `key_id`؟
6. Nonce/IV یکتا برای هر Encrypt با همان کلید؟

### ۳.۳ هویت و رمز عبور

7. Password فقط با Argon2/bcrypt؟
8. JWT با Allow-list الگوریتم و Verify امضا؟
9. `alg=none` و خاموش کردن Verify در کد نیست؟

### ۳.۴ کلید و Secret

10. هیچ Secret در Git / Image عمومی؟
11. کلید از KMS/Vault؛ Rotation و مالک مشخص؟
12. کلیدهای Purpose جدا (Encrypt ≠ HMAC ≠ JWT)؟

### ۳.۵ پروتکل و پیاده‌سازی

13. هیچ Cipher/پروتکل خودساخته؟
14. MAC/Token با Constant-Time Compare؟
15. Fail Closed؛ پیام خطای Auth یکنواخت برای Client؟
16. Version روی Blob/پیام برای مهاجرت؟

### ۳.۶ سخت‌افزار و آینده

17. برای Root/CA/پرداخت، HSM در صورت نیاز؟
18. Inventory PQC برای دادهٔ بلندعمر شروع شده؟

اگر یکی از ۱–۱۶ قرمز است، Deploy را متوقف کنید و به فصل لینک‌شده برگردید.

---

## ۴. چک‌لیست Code Review رمزنگاری

- [ ] `SecureRandom` / CSPRNG درست؛ نه `java.util.Random` برای کلید
- [ ] AES-GCM یا معادل AEAD؛ نه ECB
- [ ] مقایسهٔ Secret با `compare_digest` / `isEqual` / معادل
- [ ] Decrypt بدون Verify نیست
- [ ] JWT: `algorithms=[...]` صریح
- [ ] Secret از env/KMS؛ نه Literal
- [ ] خطاها به Client عمومی؛ جزئیات فقط Log
- [ ] تست Tamper: تغییر Ciphertext باید Fail شود
- [ ] وابستگی Crypto به‌روز

ارجاع Lab: [۲۷](27-hands-on-labs-and-expert-projects.md). Side Channel: [۲۲](22-side-channels-and-constant-time-basics.md).

---

## ۵. چک‌لیست حادثهٔ «کلید لو رفت / Cert خراب»

1. Scope: کدام کلید/Cert؟ کدام محیط؟
2. Containment: Revoke، Disable Key، چرخش فوری.
3. دادهٔ رمزشده با کلید قدیمی: Re-encrypt یا پذیرفتن ریسک مستند؟
4. Tokenهای صادرشده: Invalidate / کوتاه کردن TTL.
5. Certificate: Replace + بررسی CAA/Monitoring انقضا.
6. علت ریشه‌ای: Git؟ Log؟ Backup؟ IAM بیش‌ازحد؟
7. Postmortem و اضافه کردن کنترل به چک‌لیست بالا.

مدیریت کلید: [۱۹](19-key-management-rotation-kms.md). PKI: [۱۵](15-pki-certificates-and-trust-chains.md).

---

## ۶. برگهٔ انتخاب الگوریتم (فشرده)

| نیاز | انتخاب پیش‌فرض | نکنید |
|------|----------------|--------|
| Encrypt داده | AES-256-GCM | ECB، XOR خودساخته |
| Hash فایل | SHA-256 | MD5 برای امنیت |
| Password | Argon2id | SHA1(password) |
| MAC | HMAC-SHA256 | Hash بدون کلید برای اصالت |
| توافق کلید کلاسیک | X25519 / ECDH P-256 در TLS | DH پارامتر ضعیف خودساخته |
| امضا | Ed25519 یا ES256/RS256 طبق اکوسیستم | RSA-1024 |
| کانال | TLS 1.3 | HTTP خام برای PII |
| آینده | Hybrid/ML-KEM وقتی Stack آماده است | PQC خانگی |

جزئیات: [۲۱](21-algorithm-selection-cheat-sheet.md).

---

## ۷. چه وقت کدام فصل؟

| سؤال | فصل |
|------|-----|
| Base64 رمز است؟ | [۰۳](03-encoding-vs-encryption-vs-hashing.md) |
| چرا ECB تصویر را لو می‌دهد؟ | [۰۶](06-block-modes-ecb-cbc-ctr-gcm.md) |
| رمز عبور را چطور ذخیره کنم؟ | [۰۹](09-password-hashing-bcrypt-argon2.md) |
| Certificate را چطور بخوانم؟ | [۱۵](15-pki-certificates-and-trust-chains.md)، Lab [۲۷](27-hands-on-labs-and-expert-projects.md) |
| JWT چرا خطرناک می‌شود؟ | [۱۸](18-jwt-tokens-and-crypto-pitfalls.md) |
| `==` روی API Key؟ | [۲۲](22-side-channels-and-constant-time-basics.md) |
| پروتکل خودمان بنویسیم؟ | [۲۳](23-protocol-design-principles.md) |
| Kyber/ML-KEM چیست؟ | [۲۴](24-post-quantum-cryptography-intro.md) |
| IND-CCA به چه درد می‌خورد؟ | [۲۵](25-cryptographic-hardness-and-security-notions.md) |
| HSM بخریم؟ | [۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) |
| تمرین عملی | [۲۷](27-hands-on-labs-and-expert-projects.md) |

---

## ۸. خروجی‌های هر سطح (یادآوری)

| سطح | پس از اتمام باید بتوانید… |
|-----|---------------------------|
| Foundations | هدف امنیتی و AES-GCM در برابر ECB را توضیح دهید |
| Daily Use | Password، HMAC، امضا و دام‌های روزمره را درست انتخاب کنید |
| Intermediate | Cert، TLS، JWT، KMS و Secret را پیکربندی دفاعی کنید |
| Advanced | Side Channel دفاعی، پروتکل بدون DIY، PQC، Hardness، HSM را در تصمیم بیاورید |
| Expert | Lab دفاعی را اجرا و طرح Crypto API را مستند کنید |

نقشهٔ کامل: [00-README.md](00-README.md).

---

## ۹. جمع‌بندی مسیر

رمزنگاری کاربردی یعنی Threat Model روشن، Primitive استاندارد، کلید مدیریت‌شده، Verify اجباری، Fail Closed، و آمادگی مهاجرت. وقتی شک دارید، به این فصل برگردید؛ وقتی نیاز به عمق دارید، لینک فصل را باز کنید؛ وقتی می‌خواهید مطمئن شوید دستتان کار می‌کند، [۲۷](27-hands-on-labs-and-expert-projects.md) را تکرار کنید.

---

**قبلی:** [فصل ۲۷ — آزمایشگاه و پروژه‌ها](27-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)
