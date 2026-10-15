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

# ۲۶. HSM، TPM و ریشهٔ اعتماد سخت‌افزاری

**هدف یادگیری:** نقش HSM (Hardware Security Module)، TPM (Trusted Platform Module) و Secure Enclave / TEE را در نگه داشتن کلید تشخیص دهید؛ مفهوم Attestation (تأییدیه) را در حد مهندسی بفهمید؛ و بدانید چه وقت سخت‌افزار ضروری است و چه وقت KMS نرم‌افزاری یا سیستم‌عامل کافی است.

**پیش‌نیاز:** [فصل ۱۹ — Key Management](19-key-management-rotation-kms.md)، [فصل ۲۰ — Secretها](20-secrets-in-applications.md)، [فصل ۲۲ — Side Channel دفاعی](22-side-channels-and-constant-time-basics.md)، [فصل ۲۵ — مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md).

**خروجی پایان فصل:** برای سناریوهای CA داخلی، پرداخت، Signing Release، و لپ‌تاپ سازمانی انتخاب می‌کنید HSM / TPM / Enclave / فقط KMS — با دلیل Threat Model، نه مد روز.

**قبلی:** [فصل ۲۵ — سختی و مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md) | **بعدی:** [فصل ۲۷ — آزمایشگاه و پروژه‌ها](27-hands-on-labs-and-expert-projects.md)

---

## ۲۶.۱ مشکل: کلید در RAM برنامه‌نویس

قوی‌ترین AES هم اگر Private Key یا Master Key در فایل Config، Image داکر، یا Heap اپلیکیشن باشد، با یک Memory Dump، Backup اشتباه، یا RCE روی Host از بین می‌رود. Root of Trust سخت‌افزاری تلاش می‌کند:

```text
کلید خصوصی هرگز به‌صورت خام از مرز سخت‌افزار/ماژول خارج نشود
  → عملیات Sign / Decrypt / Unwrap داخل ماژول انجام شود
  → استخراج کلید نیازمند حمله فیزیکی یا شکست سخت‌افزار باشد، نه فقط خواندن دیسک
```

این جایگزین Threat Model نیست: Insider با حق استفاده از HSM هنوز می‌تواند عملیات مخرب Sign کند — ولی نمی‌تواند فایل `key.pem` را روی USB کپی کند.

## ۲۶.۲ HSM چیست و چه می‌کند؟

**HSM (ماژول امنیت سخت‌افزاری)** دستگاه یا خدمت اختصاصی برای تولید، ذخیره و استفاده از کلیدهای رمزنگاری است. معمولاً:

- کلید را Generate می‌کند با CSPRNG سخت‌افزاری؛
- سیاست Export: Non-Exportable برای کلیدهای Root؛
- API استاندارد مثل PKCS#11، یا Cloud API (مثلاً Cloud HSM)؛
- ممکن است Certificationهایی مثل FIPS 140 سطح مشخص داشته باشد (معنی Compliance، نه جادو).

کاربردهای کلاسیک سازمانی:

| سناریو | چرا HSM |
|--------|---------|
| Root CA / Issuing CA | Compromise کلید CA = اعتماد کل PKI می‌ریزد |
| امضای Transaction پرداخت / بانکی | الزام Regulatory و کنترل دو نفره (Dual Control) |
| Code Signing سطح بالا | جلوگیری از سرقت کلید امضای Release |
| Wrapping کلیدهای KMS در مقیاس بزرگ | Master Key خارج از دیسک عمومی |

الگوی Envelope Encryption با HSM:

```text
App → درخواست Data Key از KMS/HSM
KMS/HSM → Data Key را با Master Key داخل HSM Wrap می‌کند
App → داده را با Data Key و AEAD رمز می‌کند؛ Data Key خام را دور می‌ریزد
ذخیره → Ciphertext + Wrapped Key
```

اپلیکیشن Master Key را نمی‌بیند.

## ۲۶.۳ TPM چیست؟

**TPM (ماژول بستر قابل اعتماد)** معمولاً تراشه روی مادربرد (یا fTPM در CPU) برای PC/سرور است؛ تمرکزش بیشتر روی:

- ذخیرهٔ کلیدهای محدود به همان دستگاه؛
- اندازه‌گیری وضعیت Boot (PCR — Platform Configuration Registers)؛
- Disk Encryption (مثل قفل کلید BitLocker/LUKS وابسته به TPM)؛
- Device Identity برای اتصال به مدیریت سازمانی.

تفاوت ذهنی با HSM:

| | HSM | TPM |
|---|-----|-----|
| مقیاس | خدمت/دستگاه مشترک برای هزاران کلید و App | معمولاً per-device |
| هدف اصلی | محافظت کلیدهای سرویس و CA | اعتماد به دستگاه و Boot |
| دسترسی شبکه | اغلب Network HSM / Cloud HSM | محلی روی Host |
| هزینه/پیچیدگی | بالاتر برای سازمانی | روی بیشتر لپ‌تاپ‌های مدرن حاضر است |

TPM جایگزین HSM بانکی برای Root CA نیست؛ مکمل Endpoint Security است.

## ۲۶.۴ Secure Enclave، TEE و «محیط اجرای معتمد»

علاوه بر HSM/TPM، خانواده‌ای از فناوری‌ها کد را در ناحیهٔ ایزوله‌تر اجرا می‌کنند:

- **Secure Enclave** روی بعضی SoCهای موبایل/لپ‌تاپ — کلید بیومتریک و Device Key؛
- **TEE (Trusted Execution Environment)** مثل محیط‌های ایزوله داخل CPU؛
- سرویس‌های Cloud محرمانه (Confidential Computing) با Attestation.

شهود مهندسی: حتی اگر OS میزبان Compromise شود، استخراج کلید از Enclave سخت‌تر است — با فرضیات و محدودیت‌های هر نسل سخت‌افزار. برای اپلیکیشن تجاری، اغلب از API سیستم‌عامل (Keychain/Keystore) استفاده می‌کنید نه برنامه‌نویسی خام Enclave.

## ۲۶.۵ Attestation (تأییدیه) به زبان ساده

**Attestation** یعنی سخت‌افزار/ماژول یک ادعای امضاشده دربارهٔ هویت یا وضعیت تولید می‌کند که طرف مقابل می‌تواند Verify کند.

نمونه‌های مفهومی (بدون جزئیات حمله):

- «این کلید داخل TPM این دستگاه ساخته شده و Non-Exportable است»؛
- «این Enclave با Measurement کد نسخهٔ ۱.۲.۳ در حال اجراست»؛
- «این HSM با Partition و Policy مشخص به Cloud Account شما Bind است».

کاربرد دفاعی:

- قبل از تحویل Secret به دستگاه، Attestation را روی سرور Verify کنید؛
- فقط به Deviceهای ثبت‌شده در Inventory اجازهٔ Unwrap کلید بدهید؛
- برای Confidential Computing، به گزارش Attestation فروشنده/استاندارد تکیه کنید نه به ادعای نرم‌افزار میزبان alone.

اگر Verify سمت سرور نباشد، Attestation فقط تئاتر است.

## ۲۶.۶ کلیدهایی که «هرگز خارج نمی‌شوند»

سیاست‌های رایج:

1. **Generate inside** — کلید را بیرون نسازید و Import نکنید مگر مراسم امن (Key Ceremony)؛
2. **Non-exportable private key** — فقط Sign/Decrypt/Unwrap؛
3. **M-of-N / Dual Control** — دو نفر برای عملیات حساس؛
4. **Audit Log غیرقابل‌تغییر** روی عملیات کلید؛
5. **Separation of Duties** — کسی که App Deploy می‌کند، حق Export Master را ندارد.

برای برنامه‌نویس روزمره: به‌جای `private.pem` در Repo، از KMS API با IAM نقش محدود استفاده کنید؛ HSM پشت KMS باشد اگر سطح تهدید بطلبد.

## ۲۶.۷ چه وقت Overkill است؟ چه وقت ضروری؟

| سناریو | توصیهٔ معمول |
|--------|----------------|
| استارتاپ کوچک؛ API معمولی؛ Secret در Vault/KMS مدیریت‌شده Cloud | KMS نرم‌افزاری مدیریت‌شده اغلب کافی است |
| ذخیرهٔ Password Hash | HSM لازم نیست؛ Argon2 و DB سخت‌شده |
| TLS روی Load Balancer عمومی | Certificate از CA معتبر؛ کلید روی LB/KMS با دسترسی محدود — HSM اختصاصی اختیاری مگر Compliance |
| Internal CA برای هزاران سرویس | HSM یا Cloud HSM برای Root قویاً توصیه‌شده |
| پرداخت، امضای سند حقوقی، Code Signing محصول گسترده | HSM + Dual Control + Audit |
| لپ‌تاپ کارمند با Disk Encryption | TPM + PIN/Biometric؛ نه HSM رک |
| موبایل Banking | Platform Keystore/Enclave + Attestation سمت سرور |
| محیط Dev/Test | هرگز همان HSM Production؛ کلیدهای جدا و ضعیف‌تر از نظر ارزش |

قانون: **هزینه و پیچیدگی را با ارزش کلید و الزام قانونی بسنجید.** HSM بدپیکربندی‌شده (همه Eng دسترسی Sign دارند، Audit خاموش) از KMS خوب‌پیکربندی‌شده بدتر است.

## ۲۶.۸ دام‌های عملیاتی

1. **Backup کلید HSM را فراموش کردن** — بدون رویهٔ Disaster Recovery، از دست رفتن HSM = از دست رفتن دادهٔ رمزشده؛
2. **کلید Exportable «برای راحتی»** — کل فایده را می‌سوزاند؛
3. **یک Partition برای Dev و Prod** — آلودگی اعتماد؛
4. **فراموش کردن Rotation و Compromised Key Procedure**؛
5. **فرض اینکه FIPS sticker یعنی اپلیکیشن امن است** — App هنوز می‌تواند Plaintext را لاگ کند؛
6. **Attestation بدون Verify**؛
7. **گذاشتن همان PEM روی دیسک «به‌علاوه» HSM** — مسیر فرار مهاجم.

## ۲۶.۹ ارتباط با PQC و آینده

مهاجرت به ML-KEM/ML-DSA نیازمند این است که HSM/TPM/Enclave و KMS الگوریتم را پشتیبانی کنند ([فصل ۲۴](24-post-quantum-cryptography-intro.md)). قبل از وعدهٔ «سال آینده فقط PQC»، Roadmap فروشندهٔ HSM را در Inventory بگذارید. Crypto Agility روی فرمت Certificate و Wrapped Key همچنان الزامی است ([۲۳](23-protocol-design-principles.md)).

## ۲۶.۱۰ مدل تصمیم یک‌صفحه‌ای

```text
آیا Compromise کلید = فاجعهٔ سازمانی / الزام قانونی؟
  خیر → Vault/KMS خوب + IAM + Rotation
  بله → آیا کلید باید per-device باشد؟
            بله → TPM / Platform Keystore + Attestation
            خیر → HSM / Cloud HSM + Dual Control + Audit
آیا فقط می‌خواهید Disk لپ‌تاپ امن باشد؟
  → TPM کافی است؛ HSM نخرید
```

## ۲۶.۱۱ چک‌لیست انتخاب سخت‌افزار اعتماد

1. Threat Model کلید نوشته شده؟
2. Non-Exportable برای کلیدهای Root؟
3. مسیر Backup/DR کلید تست شده؟
4. IAM / Dual Control روی عملیات Sign؟
5. Audit روشن و مانیتور می‌شود؟
6. Dev از Prod جداست؟
7. اپلیکیشن Plaintext را در Log/Crash نمی‌ریزد؟
8. برای Device Trust، Attestation سمت سرور Verify می‌شود؟
9. Roadmap الگوریتم (PQC) با فروشنده چک شده؟

## ۲۶.۱۲ جمع‌بندی

HSM از کلیدهای سرویس و CA در برابر کپی فایل محافظت می‌کند؛ TPM به دستگاه و Boot ریشه می‌دهد؛ Enclave/TEE اجرای ایزوله‌تر و Attestation می‌سازند. هیچ‌کدام جایگزین AEAD، TLS و کد بدون Leak نیستند. انتخاب را با ارزش کلید و Compliance انجام دهید؛ سپس در آزمایشگاه ([۲۷](27-hands-on-labs-and-expert-projects.md)) مهارت استفادهٔ دفاعی از ابزارهای استاندارد را تمرین کنید.

---

**قبلی:** [فصل ۲۵ — سختی و مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md) | **بعدی:** [فصل ۲۷ — آزمایشگاه و پروژه‌ها](27-hands-on-labs-and-expert-projects.md)
