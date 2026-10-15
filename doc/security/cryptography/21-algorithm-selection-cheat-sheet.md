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

# ۲۱. برگهٔ انتخاب الگوریتم

**هدف یادگیری:** برای نیازهای رایج (Rest، Transit، Password، Token، Integrity فایل، امضای Release) یک انتخاب استاندارد آماده داشته باشید و به فصل عمیق درست ارجاع دهید — بدون اختراع پروتکل.

**پیش‌نیاز:** مرور سریع سطح Foundations و Daily Use؛ برای جزئیات هر خانهٔ جدول به فصل ارجاع‌شده بروید. مخصوصاً [۱۷](17-aead-authenticated-encryption.md)، [۹](09-password-hashing-bcrypt-argon2.md)، [۱۶](16-tls-how-https-actually-works.md)، [۱۸](18-jwt-tokens-and-crypto-pitfalls.md)، [۱۹](19-key-management-rotation-kms.md).

**خروجی پایان فصل:** با یک جدول تصمیم، برای شش سناریوی پرتکرار ابزار و ضدالگو را می‌گویید؛ قبل از Production چک‌لیست کوتاه را رد می‌کنید.

**قبلی:** [فصل ۲۰ — Secretها در اپلیکیشن](20-secrets-in-applications.md) | **بعدی:** [فصل ۲۲ — Side Channel](22-side-channels-and-constant-time-basics.md)

---

## ۲۱.۱ اول هدف، بعد الگوریتم

قبل از خواندن جدول‌ها سه سؤال [فصل ۱](01-mental-model-crypto-goals.md) و [فصل ۲](02-cia-threat-model-and-adversary.md) را جواب دهید:

1. Confidentiality، Integrity، Authenticity — کدام‌ها؟
2. دشمن چه قدرتی دارد (شبکه، خواندن دیسک، خواندن Repo)؟
3. کلید کجا زندگی می‌کند؟

اگر فقط «چیزی را Encrypt کن» شنیدید و هدف روشن نیست، اول Threat Model را بنویسید.

## ۲۱.۲ داده در Rest (ذخیره)

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| فیلد/فایل حساس در DB یا Object Storage | AEAD: AES-256-GCM یا ChaCha20-Poly1305؛ ترجیحاً Envelope + KMS | AES-ECB؛ CBC بدون MAC؛ XOR خودساخته |
| دیسک کل Volume | رمز سیستم‌عامل / Cloud Disk Encryption + همچنان کنترل IAM | فرض اینکه Disk Encryption جایگزین Encrypt سطح اپ برای PII چندمستأجری است |
| پشتیبان | Backup رمزشده با کلید جدا؛ تست Restore | همان کلید Prod روی نوار بدون Inventory |

جزئیات: [فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md)، [۱۷](17-aead-authenticated-encryption.md)، [۱۹](19-key-management-rotation-kms.md).

یادآوری: Encryption at Rest جلوی خواندن از API با Session دزدیده‌شده را نمی‌گیرد.

## ۲۱.۳ داده در Transit (انتقال)

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| مرورگر ↔ سرور عمومی | HTTPS با TLS 1.2+ (ترجیح ۱.۳)، Certificate معتبر، Verify روشن | HTTP Cleartext برای دادهٔ حساس؛ Skip Verify |
| سرویس ↔ سرویس داخل Cloud | TLS؛ در شبکهٔ حساس mTLS یا Mesh با Policy | اعتماد کور به «VPC یعنی کافی» بدون مدل تهدید |
| پیام‌رسانی Async | TLS تا Broker + در صورت نیاز Payload AEAD End-to-End | Secret در پیام Clear روی Queue مشترک |

جزئیات: [فصل ۱۵](15-pki-certificates-and-trust-chains.md)، [۱۶](16-tls-how-https-actually-works.md).

HSTS را برای وب عمومی به یاد بسپارید؛ جایگزین Cert درست نیست.

## ۲۱.۴ رمز عبور کاربران

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| ذخیرهٔ Password | Argon2id (ترجیح) یا bcrypt با Cost مناسب؛ Salt یکتا | SHA-256 Alone؛ MD5؛ AES روی Password؛ Salt ثابت سراسری |
| انتقال Password | فقط روی TLS؛ ترجیحاً POST Body نه Query | لاگ کردن Password |
| Reset | Token یک‌بارمصرف کوتاه‌عمر | JWT ابدی با Secret در Email بدون انقضا |

جزئیات: [فصل ۹](09-password-hashing-bcrypt-argon2.md). Password را AEAD نکنید تا «بعداً بخوانید» — شما نباید بتوانید Password را بازیابی کنید.

## ۲۱.۵ API Token و Secretهای ماشین

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| Access Token کوتاه‌عمر | JWT با RS256/ES256 یا Opaque Token + Lookup سروری؛ Verify کامل Claimها | `alg=none`؛ HS256 با Secret ضعیف؛ بدون `aud`/`exp` |
| API Key بلندمدت | تصادفی با CSPRNG؛ Hash برای ذخیره مثل Password اگر ممکن؛ نمایش یک‌باره | کلید قابل حدس؛ Commit در Repo |
| وب‌هوک | HMAC با Shared Secret روی Body خام؛ Compare ثابت‌زمان | فقط IP Allowlist بدون امضا در محیط خصمانه |

جزئیات: [فصل ۴](04-randomness-entropy-csprng.md)، [۸](08-mac-hmac-and-integrity-with-key.md)، [۱۸](18-jwt-tokens-and-crypto-pitfalls.md)، [۲۰](20-secrets-in-applications.md).

## ۲۱.۶ یکپارچگی فایل و Artifact

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| تشخیص خرابی تصادفی | SHA-256 Checksum | MD5 برای امنیت (فقط گاهی برای خرابی غیرخصمانهٔ میراثی) |
| تشخیص دستکاری خصمانه با کلید مشترک | HMAC-SHA256 | Hash Alone وقتی مهاجم می‌تواند Hash را هم عوض کند |
| توزیع عمومی با اصالت ناشر | Digital Signature (Ed25519 یا RSA/ECDSA مدرن) | «Checksum روی همان سایت HTTP که فایل را می‌دهد» به‌عنوان تنها کنترل |

جزئیات: [فصل ۷](07-hash-functions-sha-and-integrity.md)، [۸](08-mac-hmac-and-integrity-with-key.md)، [۱۳](13-digital-signatures.md).

## ۲۱.۷ امضای Release و نرم‌افزار

| نیاز | انتخاب پیش‌فرض | اجتناب |
|------|----------------|--------|
| امضای Artifact / Container | Sign با کلید محافظت‌شده در KMS/HSM؛ Verify در Deploy | کلید امضا روی لپ‌تاپ مشترک تیم |
| شفافیت عرضه | Attestation / SBOM + Signature در Pipeline | اعتماد به Tag متحرک بدون Digest |
| به‌روزرسانی Client | زنجیرهٔ Trust و Pinning آگاهانه | غیرفعال کردن Verify «چون CI شکست خورد» |

به [فصل ۱۳](13-digital-signatures.md)، [۱۵](15-pki-certificates-and-trust-chains.md)، [۱۹](19-key-management-rotation-kms.md) برگردید.

## ۲۱.۸ انتخاب سریع AEAD و کلید نامتقارن

| زمینه | پیشنهاد |
|-------|---------|
| سرور با AES-NI | AES-256-GCM |
| موبایل / بدون AES سخت‌افزاری | ChaCha20-Poly1305 |
| امضای جدید سبز | Ed25519 در صورت پشتیبانی اکوسیستم؛ وگرنه ES256 یا RSA-2048+ با Padding استاندارد |
| تبادل کلید | روی TLS بگذارید؛ خودتان پروتکل DH ننویسید ([۱۱](11-key-exchange-diffie-hellman.md)، [۲۳](23-protocol-design-principles.md)) |

Encoding را با رمز اشتباه نگیرید: Base64 ≠ Encryption ([فصل ۳](03-encoding-vs-encryption-vs-hashing.md)).

## ۲۱.۹ ضدالگوهای سراسری

1. طراحی Cipher یا پروتکل خودتان برای Production.
2. کپی کردن snipping از Forum بدون فهم Nonce و Verify.
3. یک کلید برای همهٔ محیط‌ها و Purposeها.
4. خاموش کردن Certificate Verification.
5. ذخیرهٔ Password با Hash سریع عمومی.
6. اعتماد به Obfuscation یا «امن چون پیچیده است».

## ۲۱.۱۰ چک‌لیست پنج‌دقیقه‌ای قبل از Merge

- [ ] هدف امنیتی نوشته شده است.
- [ ] Primitive از جدول بالا می‌آید، نه از خلاقیت شبانه.
- [ ] کلید/Secret از Vault یا Env امن می‌آید؛ در Git نیست.
- [ ] برای AEAD: Nonce و AAD فکر شده است.
- [ ] برای JWT: الگوریتم Pin، Claimها Validate.
- [ ] برای TLS: Verify روشن، نسخه مدرن.
- [ ] مسیر Rotate/Revoke مشخص است.

## ۲۱.۱۱ نقشهٔ ارجاع سریع

| موضوع | فصل |
|-------|-----|
| اهداف و Threat Model | ۱، ۲ |
| Encoding در برابر Encryption | ۳ |
| تصادفی امن | ۴ |
| AES و Modeها | ۵، ۶ |
| Hash / MAC / Password | ۷، ۸، ۹ |
| RSA، DH، ECC، Signature | ۱۰–۱۳ |
| اشتباهات روزمره | ۱۴ |
| PKI، TLS | ۱۵، ۱۶ |
| AEAD | ۱۷ |
| JWT | ۱۸ |
| KMS و Secret | ۱۹، ۲۰ |
| محدودیت‌های بعدی | ۲۲–۲۶ |
| آزمایشگاه و واژه‌نامه | ۲۷، ۲۸ |

## ۲۱.۱۲ جمع‌بندی

این فصل منوی تصمیم است، نه جایگزین عمق فصل‌های قبل. وقتی شک دارید: AEAD برای داده، Argon2/bcrypt برای Password، TLS برای Transit، Signature برای اصالت ناشر، KMS/Vault برای کلید و Secret. فصل بعد وارد محدودیت‌هایی می‌شود که حتی با الگوریتم درست، پیاده‌سازی را می‌خورند: Side Channel و رفتار Constant-Time.

---

**قبلی:** [فصل ۲۰ — Secretها در اپلیکیشن](20-secrets-in-applications.md) | **بعدی:** [فصل ۲۲ — Side Channel](22-side-channels-and-constant-time-basics.md)
