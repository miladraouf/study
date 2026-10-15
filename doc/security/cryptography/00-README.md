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

# راهنمای رمزنگاری کاربردی؛ از صفر تا سطح Expert

این مجموعه برای کسی است که می‌داند «رمزنگاری مهم است»، اما وقتی باید بین AES-GCM و AES-CBC انتخاب کند، Password را Hash کند، Certificate را Validate کند، یا بفهمد چرا JWT با الگوریتم `none` خطرناک است، بین واژه‌های قشنگ و تصمیم مهندسی گیر می‌کند.

سؤال درست این نیست که «کدام الگوریتم قوی‌تر است». سؤال درست این است:

> چه **هدف امنیتی** دارید (محرمانگی، یکپارچگی، اصالت)، در برابر چه **تهدید**ی، و کدام **Primitive** (سازهٔ رمزنگاری) با کمترین پیچیدگی آن هدف را درست برآورده می‌کند؟

رمزنگاری جادو نیست. مجموعه‌ای از ابزارهای دقیق است که اگر اشتباه ترکیب شوند، حس امنیت می‌دهند ولی امنیت نمی‌دهند.

> Encryption (رمزگذاری) محرمانگی می‌دهد، نه لزوماً Integrity (یکپارچگی). Hash یک‌طرفه است، نه رمز قابل‌بازگشت. Base64 رمز نیست. و «الگوریتم خودم را نوشتم» تقریباً همیشه شکست است.

## ۱. موضوع در یک نگاه

سه سؤال قبل از هر تصمیم رمزنگاری:

1. **چه چیزی را از چه کسی مخفی یا محافظت می‌کنید؟** داده در Rest، داده در Transit، رمز عبور، Token، یا کلید خودش؟
2. **کدام خاصیت لازم است؟** Confidentiality (محرمانگی)، Integrity، Authenticity (اصالت)، Non-repudiation (عدم انکار)، یا ترکیبی؟
3. **کلید از کجا می‌آید و کجا می‌میرد؟** اگر Key Management (مدیریت کلید) ضعیف باشد، قوی‌ترین الگوریتم هم بی‌فایده است.

جریان ذهنی روزمره:

```text
تهدید و هدف را بنویسید (Threat Model)
  → Encoding را با Encryption اشتباه نگیرید
  → برای داده: AEAD (مثل AES-GCM) یا کتابخانهٔ آماده
  → برای رمز عبور: Password Hashing (Argon2 / bcrypt)
  → برای هویت و اعتماد: Signature + Certificate / PKI
  → برای کانال: TLS درست‌پیکربندی‌شده
  → کلید را Rotate کنید؛ خودتان Cipher طراحی نکنید
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی اهداف رمزنگاری و Threat Model پایه؛
- تفاوت Encoding، Encryption، Hashing و Password Hashing؛
- Entropy، CSPRNG و تولید تصادفی امن؛
- Symmetric Crypto: AES، Modeها، AEAD؛
- Hash، MAC، HMAC؛
- Asymmetric Crypto: RSA، ECC، Diffie–Hellman، Digital Signature؛
- PKI، Certificate، Trust Chain؛
- TLS/HTTPS در حد فهم عملی برای برنامه‌نویس؛
- JWT و دام‌های رایج Token؛
- Key Management، KMS، Secret در اپلیکیشن؛
- Side Channel در حد آگاهی دفاعی؛
- مقدمهٔ Post-Quantum Cryptography؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست انتخاب الگوریتم.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- نوشتن Exploit، شکستن Cipher واقعی، یا دور زدن سیستم‌های محافظت‌شده؛
- CTFهای «کلید را پیدا کن» و Reverse Engineering برای استخراج Secret؛
- ریاضیات کامل نظریهٔ اعداد به‌عنوان دورهٔ مستقل (فقط به اندازهٔ فهم ابزارها)؛
- پیاده‌سازی Cipher از صفر برای Production؛
- قانون و مقررات کامل (GDPR و مشابه) به‌عنوان موضوع اصلی — فقط جایی که روی تصمیم فنی اثر دارد.

پیش‌فرض مخاطب: برنامه‌نویسی بلد هستید و با HTTP و مفهوم Client/Server آشنایید. فرض نمی‌کنیم ریاضیدان یا Cryptographer حرفه‌ای هستید. مثال‌ها زبان‌آگنوستیک‌اند؛ جایی که لازم باشد، OpenSSL، Java `javax.crypto`، یا کتابخانه‌های رایج اشاره می‌شود.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی: محرمانگی، یکپارچگی، اصالت](01-mental-model-crypto-goals.md)
2. [CIA، Threat Model و دشمن](02-cia-threat-model-and-adversary.md)
3. [Encoding در برابر Encryption در برابر Hashing](03-encoding-vs-encryption-vs-hashing.md)
4. [تصادفی بودن، Entropy و CSPRNG](04-randomness-entropy-csprng.md)
5. [رمز متقارن: AES، کلید و اندازه](05-symmetric-primitives-aes-and-keys.md)
6. [Modeهای بلوکی: ECB، CBC، CTR، GCM](06-block-modes-ecb-cbc-ctr-gcm.md)

خروجی این سطح: می‌توانید بگویید برای یک سناریو کدام هدف امنیتی لازم است، Base64 را با رمز اشتباه نگیرید، و بدانید چرا ECB خطرناک و AES-GCM معمولاً انتخاب درست است.

### سطح دوم: Daily Use (استفادهٔ روزمره)

7. [توابع Hash: SHA و Integrity](07-hash-functions-sha-and-integrity.md)
8. [MAC، HMAC و یکپارچگی با کلید](08-mac-hmac-and-integrity-with-key.md)
9. [Hash کردن رمز عبور: bcrypt و Argon2](09-password-hashing-bcrypt-argon2.md)
10. [رمز نامتقارن: RSA و جفت‌کلید](10-asymmetric-rsa-and-key-pairs.md)
11. [تبادل کلید: Diffie–Hellman](11-key-exchange-diffie-hellman.md)
12. [منحنی بیضوی: ECC کاربردی](12-elliptic-curves-ecc-practical.md)
13. [امضای دیجیتال](13-digital-signatures.md)
14. [اشتباهات روزمرهٔ رمزنگاری](14-everyday-crypto-mistakes.md)

خروجی این سطح: برای Password، فایل، API Token و امضا، ابزار درست را انتخاب می‌کنید و حداقل پنج دام رایج را تشخیص می‌دهید.

### سطح سوم: Intermediate (پیکربندی و پروتکل)

15. [PKI، Certificate و زنجیرهٔ اعتماد](15-pki-certificates-and-trust-chains.md)
16. [TLS: HTTPS واقعاً چگونه کار می‌کند](16-tls-how-https-actually-works.md)
17. [AEAD و Authenticated Encryption](17-aead-authenticated-encryption.md)
18. [JWT، Token و دام‌های رمزنگاری](18-jwt-tokens-and-crypto-pitfalls.md)
19. [مدیریت کلید، Rotation و KMS](19-key-management-rotation-kms.md)
20. [Secretها در اپلیکیشن](20-secrets-in-applications.md)
21. [برگهٔ انتخاب الگوریتم](21-algorithm-selection-cheat-sheet.md)

خروجی این سطح: Certificate را می‌خوانید، می‌دانید TLS چه چیزی را تضمین می‌کند، Secret را در کد hard-code نمی‌کنید، و برای هر نیاز یک ترکیب استاندارد دارید.

### سطح چهارم: Advanced (طراحی و محدودیت)

22. [Side Channel و Constant-Time در حد دفاعی](22-side-channels-and-constant-time-basics.md)
23. [اصول طراحی پروتکل رمزنگاری](23-protocol-design-principles.md)
24. [مقدمهٔ Post-Quantum Cryptography](24-post-quantum-cryptography-intro.md)
25. [سختی محاسباتی و مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md)
26. [HSM، TPM و ریشهٔ اعتماد سخت‌افزاری](26-hsm-tpm-and-hardware-roots-of-trust.md)

خروجی این سطح: محدودیت ابزارها را می‌شناسید، پروتکل خودساخته را مشکوک می‌دانید، و برای آیندهٔ PQC و سخت‌افزار امن تصمیم آگاهانه می‌گیرید.

### سطح پنجم: Expert (عملیات و مرجع)

27. [آزمایشگاه عملی و پروژه‌های Expert](27-hands-on-labs-and-expert-projects.md)
28. [واژه‌نامه، چک‌لیست و مرجع فشرده](28-reference-glossary-and-checklists.md)

خروجی این سطح: چند سناریوی واقعی را end-to-end طراحی و بررسی می‌کنید و با چک‌لیست، تصمیم رمزنگاری را قبل از Production بازبینی می‌کنید.

## ۴. مسیر پیشنهادی مطالعه

| اگر هستید… | از اینجا شروع کنید |
|------------|-------------------|
| تازه‌کار کامل | فصل ۱ تا ۶ به‌ترتیب |
| برنامه‌نویس بک‌اند که فقط «HTTPS دارم» | فصل ۳، ۹، ۱۴، ۱۶، ۱۸، ۲۰ |
| مسئول امنیت / DevSecOps | همه؛ تمرکز روی ۱۵–۲۳ و ۲۸ |
| می‌خواهید سریع تصمیم بگیرید | فصل ۲۱ و ۲۸، بعد ارجاع به فصل عمیق |

## ۵. قراردادهای این مجموعه

- اصطلاحات فنی به انگلیسی می‌مانند و معنی فارسی بلافاصله در پرانتز می‌آید: مثلاً `Nonce (عدد یک‌بارمصرف)`.
- فرمان‌ها و نام الگوریتم‌ها در بلوک کد LTR هستند.
- تمرکز روی **استفادهٔ درست** است، نه شکستن سیستم‌ها.
- وقتی می‌گوییم «هرگز خودتان Cipher ننویسید»، منظور Production است؛ آزمایش فکری آموزشی جداست.

**شروع:** [فصل ۱ — مدل ذهنی اهداف رمزنگاری](01-mental-model-crypto-goals.md)
