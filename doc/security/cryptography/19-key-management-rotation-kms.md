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

# ۱۹. مدیریت کلید، Rotation و KMS

**هدف یادگیری:** چرخهٔ عمر کلید رمزنگاری را از تولید تا ابطال بشناسید؛ Envelope Encryption را توضیح دهید؛ نقش مفهومی Cloud KMS را بفهمید؛ و Least Privilege را روی استفاده از کلید اعمال کنید.

**پیش‌نیاز:** [فصل ۵ — کلید متقارن](05-symmetric-primitives-aes-and-keys.md)، [فصل ۱۰ — جفت‌کلید](10-asymmetric-rsa-and-key-pairs.md)، [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md).

**خروجی پایان فصل:** برای یک سرویس، مراحل Generate / Store / Use / Rotate / Revoke را می‌نویسید؛ می‌دانید DEK و KEK چه نقشی دارند؛ و دسترسی به KMS را با حداقل Privilege طراحی می‌کنید.

**قبلی:** [فصل ۱۸ — JWT](18-jwt-tokens-and-crypto-pitfalls.md) | **بعدی:** [فصل ۲۰ — Secretها در اپلیکیشن](20-secrets-in-applications.md)

---

## ۱۹.۱ چرا الگوریتم قوی با کلید بد می‌میرد

امنیت عملی = Primitive درست × Key Management درست. AES-GCM با کلیدی که در Git Commit مانده، در برابر مهاجم دارای خواندن Repo هیچ محرمانگی نمی‌دهد. مدیریت کلید اغلب جایی است که سیستم‌های واقعی می‌شکنند، نه انتخاب بین GCM و ChaCha.

## ۱۹.۲ چرخهٔ عمر کلید (Key Lifecycle)

| مرحله | کار دفاعی |
|-------|-----------|
| Generate | با CSPRNG یا داخل HSM/KMS؛ نه از Password انسانی برای کلید اصلی داده |
| Store | جدا از داده؛ دسترسی محدود؛ ترجیحاً هرگز Plaintext روی دیسک اپ |
| Distribute | کانال امن؛ نه Chat و نه Ticket عمومی |
| Use | فقط برای Purpose تعریف‌شده؛ Audit |
| Rotate | کلید جدید برای Encrypt؛ قدیم برای Decrypt تا پایان نیاز |
| Revoke / Destroy | وقتی لو رفت یا منقضی شد؛ اطمینان از عدم استفادهٔ Encrypt جدید |

برای هر کلید در Inventory بنویسید: Owner، Purpose، الگوریتم، محل ذخیره، تاریخ Rotation بعدی، و وابستگان (سرویس‌هایی که باید به‌روز شوند).

## ۱۹.۳ تفکیک Purpose

یک کلید برای «همه کار» ضدالگوی کلاسیک است. جدا کنید:

- کلید امضای JWT؛
- کلید رمز فیلدهای PII؛
- کلید Disk / Backup؛
- کلید Transport جدا (معمولاً داخل TLS و Certificate).

اگر یک Secret لو برود، شعاع آسیب باید محدود بماند. نام‌گذاری واضح (`jwt-access-signing-prod-2026q1`) از اشتباه انسانی کم می‌کند.

## ۱۹.۴ Envelope Encryption

الگوی استاندارد Cloud و اپ‌های جدی:

```text
1) برای هر شیء یا دسته: یک DEK (Data Encryption Key) تصادفی بساز
2) داده را با DEK و AEAD رمز کن
3) DEK را با KEK (Key Encryption Key) داخل KMS بپیچ (Wrap)
4) ذخیره کن: ciphertext داده + wrapped DEK + kid
```

مزایا:

- دادهٔ حجیم از KMS رد نمی‌شود؛ فقط DEKهای کوچک Wrap/Unwrap می‌شوند؛
- Rotation KEK می‌تواند به Re-wrap محدود شود نه لزوماً Re-encrypt همهٔ دادهٔ خام؛
- می‌توانید DEK per object داشته باشید تا Compromise محدودتر شود.

KEK معمولاً هرگز از مرز KMS/HSM به‌صورت Plaintext خارج نمی‌شود؛ اپ فقط Permissionِ Decrypt/Unwrap دارد.

## ۱۹.۵ Cloud KMS در سطح مفهومی

سرویس‌هایی مثل AWS KMS، GCP Cloud KMS، Azure Key Vault (در نقش مدیریت کلید) این ایده‌ها را می‌دهند:

- تولید و نگهداری کلید در محیط کنترل‌شده؛
- API برای Encrypt/Decrypt یا GenerateDataKey؛
- کنترل دسترسی با IAM؛
- Audit Log روی چه کسی چه عملیاتی کرد؛
- گاهی Automatic Rotation برای نسخه‌های کلید.

KMS جادو نیست:

- اگر IAM باز باشد (`*` روی Decrypt)، KMS فقط یک API راحت برای مهاجم است؛
- اگر نتیجهٔ Decrypt را در لاگ بنویسید، فایده از بین می‌رود؛
- اگر اپ بعد از Unwrap، DEK را در Image یا Ticket بریزد، Envelope دور زده شده است.

HSM فیزیکی و ریشهٔ سخت‌افزاری در [فصل ۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md) عمیق‌تر می‌شود؛ اینجا کافی است بدانید KMS اغلب روی HSM پشت صحنه تکیه دارد.

## ۱۹.۶ Rotation عملی

Rotation یعنی کلید جدید وارد خدمت Encrypt شود، بدون شکستن خواندن دادهٔ قدیم.

الگوی رایج:

1. نسخهٔ جدید کلید (`v2`) را فعال کنید؛ `kid` را در Metadata بگذارید.
2. Encryptهای جدید فقط با `v2`.
3. Decrypt: بر اساس `kid` نسخهٔ درست را انتخاب کنید.
4. اختیاری: Re-encrypt تدریجی دادهٔ قدیم به `v2`.
5. پس از اتمام نیاز، `v1` را برای Encrypt غیرفعال و بعداً حذف کنید.

محرک‌های Rotation: زمان‌بندی سیاستی، ترک نیرو با دسترسی، Suspicion به نشت، تغییر الگوریتم، یا محدودیت تعداد پیام AEAD زیر یک کلید ([فصل ۱۷](17-aead-authenticated-encryption.md)).

برای Certificate و کلید امضای TLS، Rotation با Renewal Certificate گره می‌خورد ([فصل ۱۵](15-pki-certificates-and-trust-chains.md)).

## ۱۹.۷ Revocation وقتی کلید لو می‌رود

فرض کنید DEK یا Secret امضا در Log یافت شد:

1. فوراً Encrypt/Sign جدید با آن کلید را قطع کنید.
2. Tokenها یا دادهٔ وابسته را در صورت امکان Invalidate کنید (عمر کوتاه Access Token کمک می‌کند — [فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md)).
3. Re-encrypt یا Re-issue با کلید تازه.
4. علت نشت را ببندید (Repo، CI، Backup).
5. Audit: چه داده‌ای در پنجرهٔ خطر خواندنی بود.

«بعداً Rotate می‌کنیم» بدون قطع استفاده، پنجره را باز می‌گذارد.

## ۱۹.۸ Least Privilege روی کلید

دسترسی را روی عمل بشکنید:

| نقش | اجازهٔ نمونه |
|-----|----------------|
| سرویس پرداخت | Decrypt فقط کلیدهای Scope پرداخت |
| CI Build | گاهی Sign؛ معمولاً نه Decrypt دادهٔ Prod |
| انسان ادمین | Temporary، با MFA و دلیل؛ نه کلید دائم روی لپ‌تاپ |
| سرویس لاگ | هیچ Decryptی |

جداسازی محیط: کلید Dev نباید Prod را باز کند و برعکس. Policyهای KMS را مثل Firewall قواعد سرویس ببینید؛ سالی یک‌بار Review کنید.

## ۱۹.۹ تولید و واردات

- ترجیح: Generate داخل KMS تا کلید خام از ابتدا خارج نشود.
- Import فقط با فرآیند کنترل‌شده و حذف کپی‌های موقت.
- Backup کلیدهای حیاتی طبق تشریفات (Split Knowledge / Multi-party در سازمان‌های بالغ)، نه کپی روی USB بدون Inventory.

## ۱۹.۱۰ ارتباط با Secretهای اپلیکیشن

«کلید رمزنگاری» زیرمجموعهٔ Secretهاست، ولی هر Secret کلید AES نیست: رمز DB، Token وب‌هوک، و غیره. نگهداری روزمرهٔ آن‌ها در [فصل ۲۰](20-secrets-in-applications.md) است. اینجا تمرکز روی موادی است که مستقیماً Primitive را تغذیه می‌کنند.

## ۱۹.۱۱ چک‌لیست طراحی

1. Inventory کلیدها و Purpose.
2. Envelope برای داده در Rest در مقیاس جدی.
3. `kid` روی همهٔ Ciphertextها و Tokenها.
4. IAM حداقل برای Encrypt/Decrypt جدا.
5. Audit روشن.
6. Runbook برای نشت کلید.
7. ممنوعیت Commit کلید؛ Scan در CI.

## ۱۹.۱۲ جمع‌بندی

کلید را مثل مادهٔ رادیواکتیو با نیمه‌عمر مدیریت کنید: تولید تمیز، ذخیرهٔ محدود، استفادهٔ Purpose-bound، Rotation برنامه‌ریزی‌شده، Revocation سریع. Envelope Encryption و KMS ابزارند؛ Least Privilege و Inventory فرهنگ‌اند. فصل بعد Secret را در سطح اپ، Env و Vault جمع می‌کند.

---

**قبلی:** [فصل ۱۸ — JWT](18-jwt-tokens-and-crypto-pitfalls.md) | **بعدی:** [فصل ۲۰ — Secretها در اپلیکیشن](20-secrets-in-applications.md)
