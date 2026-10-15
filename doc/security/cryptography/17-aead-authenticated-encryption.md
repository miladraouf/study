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

# ۱۷. AEAD و Authenticated Encryption

**هدف یادگیری:** بفهمید چرا Encryption Alone کافی نیست؛ الگوی Encrypt-then-MAC و AEAD را از هم تفکیک کنید؛ AES-GCM و ChaCha20-Poly1305 را برای استفادهٔ درست بشناسید؛ قوانین Nonce و نقش AAD را رعایت کنید.

**پیش‌نیاز:** [فصل ۵ — AES و کلید](05-symmetric-primitives-aes-and-keys.md)، [فصل ۶ — Modeهای بلوکی](06-block-modes-ecb-cbc-ctr-gcm.md)، [فصل ۸ — MAC و HMAC](08-mac-hmac-and-integrity-with-key.md).

**خروجی پایان فصل:** برای داده در Rest یا پیام بین سرویس‌ها، یک AEAD استاندارد انتخاب می‌کنید؛ می‌دانید Nonce را چگونه Unique نگه دارید؛ و AAD را برای Metadataهای احراز هویت‌شده به کار می‌برید.

**قبلی:** [فصل ۱۶ — TLS و HTTPS](16-tls-how-https-actually-works.md) | **بعدی:** [فصل ۱۸ — JWT](18-jwt-tokens-and-crypto-pitfalls.md)

---

## ۱۷.۱ مشکل: رمز بدون اصالت

Confidentiality Alone به مهاجم فعال اجازه می‌دهد Ciphertext را ورق بزند، بیت‌ها را عوض کند، و گاهی Plaintext هدفمند بسازد (بسته به Mode). گیرنده اگر فقط Decrypt کند و Integrity چک نکند، دادهٔ دستکاری‌شده را «معتبر» می‌بیند.

پس برای تقریباً همهٔ داده‌های کاربردی نیاز دارید به:

- محرمانگی؛
- یکپارچگی و اصالت Ciphertext (و معمولاً بخشی از Header).

این ترکیب را Authenticated Encryption می‌نامند.

## ۱۷.۲ Encrypt-then-MAC در برابر میان‌برهای خطرناک

سه ترتیب کلاسیک برای ترکیب جداگانهٔ Cipher و MAC:

| الگو | قضاوت کلی |
|------|-----------|
| Encrypt-then-MAC | استاندارد توصیه‌شده وقتی AEAD آماده ندارید: اول رمز، بعد MAC روی Ciphertext |
| MAC-then-Encrypt | حساس به جزئیات پیاده‌سازی؛ تاریخچهٔ آسیب‌پذیری بیشتر |
| Encrypt-and-MAC | MAC روی Plaintext جدا؛ معمولاً توصیه نمی‌شود |

در Production مدرن تقریباً همیشه بهتر است به‌جای سرهم‌کردن دستی CBC+HMAC، از AEAD آمادهٔ کتابخانه استفاده کنید. اگر مجبور به ترکیب دستی شدید، Encrypt-then-MAC با کلیدهای جدا و API ثابت‌زمان برای مقایسهٔ MAC را جدی بگیرید (آگاهی Side Channel در [فصل ۲۲](22-side-channels-and-constant-time-basics.md)).

## ۱۷.۳ AEAD چیست؟

AEAD = Authenticated Encryption with Associated Data:

- ورودی: کلید، Nonce/IV، Plaintext، و اختیاری Associated Data (AAD)؛
- خروجی: Ciphertext + Authentication Tag (برچسب اصالت).

در Decrypt، اگر Tag درست نباشد، پیاده‌سازی درست نباید Plaintext بدهد (یا باید صریحاً Fail شود). این «همه یا هیچ» ویژگی دفاعی مهم است.

```text
Encrypt(key, nonce, plaintext, aad) → ciphertext, tag
Decrypt(key, nonce, ciphertext, tag, aad) → plaintext | FAIL
```

## ۱۷.۴ AES-GCM

AES-GCM ترکیب CTR-مانند برای رمز و GHASH برای Authentication است و در سخت‌افزارهای دارای AES-NI بسیار سریع است. در TLS 1.2/1.3 و بسیاری از APIهای Cloud پیش‌فرض رایج است.

قوانین استفاده:

- کلید ۱۲۸ یا ۲۵۶ بیت از CSPRNG یا KMS؛
- Nonce معمولاً ۹۶ بیت؛ **هرگز با همان کلید تکرار نشود**؛
- Tag را کامل نگه دارید (مثلاً ۱۲۸ بیت)؛ کوتاه کردنش امنیت را می‌خورد؛
- از پیاده‌سازی خودتان برای GCM پرهیز کنید؛ از کتابخانهٔ بررسی‌شده استفاده کنید.

تکرار Nonce در AES-GCM فاجعه‌بار است: محرمانگی و اصالت می‌توانند به‌شدت آسیب ببینند. اگر نمی‌توانید Unique بودن را تضمین کنید، طرح Nonce را عوض کنید (مثلاً Random ۹۶بیتی با محدودیت تعداد پیام، یا شمارندهٔ قوی تحت قفل، یا AEADهایی با Nonce-misuse resistance در سناریوهای خاص — با مشورت و کتابخانهٔ استاندارد).

## ۱۷.۵ ChaCha20-Poly1305

ChaCha20-Poly1305 یک AEAD مبتنی بر Stream Cipher و Poly1305 MAC است. روی CPUهای بدون شتاب AES اغلب سریع و ثابت‌تر رفتار می‌کند؛ در موبایل و برخی مسیرهای TLS محبوب است.

قوانین مشابه:

- Nonce یکتا با همان کلید؛
- کلید ۲۵۶ بیت؛
- همان الگوی Fail روی Tag نامعتبر.

انتخاب بین AES-GCM و ChaCha20-Poly1305 اغلب Performance و پلتفرم است، نه «یکی امن‌تر به‌شکل مطلق». هر دو در صورت استفادهٔ درست، انتخاب مدرن‌اند. جدول تصمیم در [فصل ۲۱](21-algorithm-selection-cheat-sheet.md).

## ۱۷.۶ قوانین Nonce / IV

Nonce (عدد یک‌بارمصرف) لازم نیست همیشه Secret باشد؛ باید در محدودهٔ تعریف‌شده برای آن AEAD **تکرار نشود** (با همان کلید). الگوهای رایج دفاعی:

1. **شمارندهٔ یکنواخت:** اگر یک Writer دارید و State پایدار؛ ساده و Unique.
2. **Random Nonce:** برای ۹۶ بیت، با محدودیت تعداد رمزگذاری‌ها زیر یک کلید (Birthday Bound را در طراحی لحاظ کنید).
3. **کلید جدا per دستگاه / per پیام از KDF:** وقتی توزیع Nonce سخت است.

Anti-patternها:

- Timestamp تنها به‌عنوان Nonce بدون تضمین یکتایی؛
- شروع از صفر روی چند سرور موازی با یک کلید مشترک؛
- ذخیره نکردن Nonce کنار Ciphertext (گیرنده معمولاً به Nonce نیاز دارد؛ محرمانه فرضش نکنید، Unique فرض کنید).

Nonce را کنار Ciphertext ذخیره یا ارسال کنید؛ کلید را نه.

## ۱۷.۷ Associated Data (AAD)

AAD داده‌ای است که **رمز نمی‌شود** ولی در Tag وارد می‌شود؛ یعنی اگر عوض شود Decrypt Fail می‌کند. کاربردها:

- Headerهای پروتکل: نسخه، `key_id`، شناسهٔ مستأجر (Tenant Id)؛
- Context: «این Ciphertext برای user_id=42 است» تا نتوان آن را به کاربر دیگر چسباند؛
- Metadata ذخیره‌سازی که باید Authenticate شود ولی لازم نیست محرمانه باشد.

مثال ذهنی:

```text
plaintext = کارت‌بانکی رمزشده
aad = "user:42|purpose:payment-method|v1"
```

اگر مهاجم Ciphertext کاربر ۴۲ را در رکورد کاربر ۹۹ کپی کند، AAD عوض‌شده Tag را می‌شکند — به‌شرطی که هنگام Decrypt همان AAD مورد انتظار را بسازید.

AAD را از منبع قابل اعتماد بسازید، نه از چیزی که مهاجم بدون کنترل شما عوض می‌کند مگر همان تغییر عمداً باید Fail شود.

## ۱۷.۸ طول پیام، Key Rotation و مرزها

- AEADها محدودیت طول و تعداد پیام زیر یک کلید دارند؛ برای حجم خیلی بالا، کلید را Rotate کنید ([فصل ۱۹](19-key-management-rotation-kms.md)).
- `key_id` را در AAD یا Header واضح بگذارید تا بعد از Rotation بتوانید Decrypt کنید.
- چند نسخه‌کلید هم‌زمان برای Decrypt، یک کلید برای Encrypt جدید: الگوی رایج.

## ۱۷.۹ کجا AEAD استفاده می‌شود؟

| جا | نقش AEAD |
|----|----------|
| TLS Record | رمز و اصالت کانال |
| دیسک / فیلد حساس در DB | Encrypt at Rest در سطح اپ یا KMS |
| پیام Queue بین سرویس‌ها | محافظت Payload اگر کانال کافی نیست |
| Envelope Encryption | DEK داده را با AEAD؛ DEK با KMS پیچیده می‌شود |

برای Password از AEAD استفاده نکنید؛ Password Hashing جداست ([فصل ۹](09-password-hashing-bcrypt-argon2.md)).

## ۱۷.۱۰ اشتباهات رایج

- CBC بدون MAC یا با MAC اشتباه‌ترتیب.
- GCM با Nonce تکراری روی کلید مشترک میکروسرویس‌ها.
- نادیده گرفتن نتیجهٔ Verify تگ و باز هم استفاده از خروجی.
- گذاشتن کلید در کد؛ AEAD قوی با کلید لو‌رفته بی‌فایده است.
- رمز کردن JSON کامل ولی اجازهٔ جابه‌جایی بین Contextها بدون AAD.

## ۱۷.۱۱ چک‌لیست پیاده‌سازی

1. کتابخانهٔ استاندارد، API سطح بالا (`seal`/`open` یا معادل).
2. کلید از KMS/Vault یا حداقل از Env امن ([فصل ۲۰](20-secrets-in-applications.md)).
3. سیاست Nonce مستند و تست‌شده برای Concurrent Writers.
4. AAD شامل Context لازم.
5. Fail سخت روی Tag بد؛ هیچ Plaintext جزئی لو ندهید.
6. Rotation و `kid` از روز اول.

## ۱۷.۱۲ جمع‌بندی

Authenticated Encryption باید پیش‌فرض شما برای دادهٔ متقارن باشد. AES-GCM و ChaCha20-Poly1305 هر دو مدرن‌اند اگر Nonce یکتا و Tag کامل رعایت شود. AAD Context را به اصالت می‌چسباند. در فصل بعد می‌بینید Tokenهای JWT چگونه با Signature (نه لزوماً AEAD) کار می‌کنند و کجا دام رمزنگاری کمین کرده است.

---

**قبلی:** [فصل ۱۶ — TLS و HTTPS](16-tls-how-https-actually-works.md) | **بعدی:** [فصل ۱۸ — JWT](18-jwt-tokens-and-crypto-pitfalls.md)
