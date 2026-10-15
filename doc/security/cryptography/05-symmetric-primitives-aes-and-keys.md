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

# ۵. رمز متقارن: AES، کلید و اندازه

**هدف یادگیری:** مدل ذهنی Symmetric Cryptography را بسازید؛ AES-128/256، محرمانگی کلید، و فرق Key با Password را در سطح کاربردی بفهمید.

**پیش‌نیاز:** [فصل ۴ — Entropy و CSPRNG](04-randomness-entropy-csprng.md)؛ اهداف محرمانگی از [فصل ۱](01-mental-model-crypto-goals.md).

**خروجی پایان فصل:** می‌توانید بگویید AES چه می‌کند و چه نمی‌کند، کلید را از کجا بیاورید (مفهومی)، و چرا رمز عبور کاربر مستقیماً کلید AES نیست.

**قبلی:** [فصل ۴ — تصادفی بودن، Entropy و CSPRNG](04-randomness-entropy-csprng.md) | **بعدی:** [فصل ۶ — Modeهای بلوکی: ECB، CBC، CTR، GCM](06-block-modes-ecb-cbc-ctr-gcm.md)

---

## ۵.۱ Symmetric Crypto: یک کلید مشترک

در **Symmetric Encryption** همان Secret Key هم برای Encrypt و هم برای Decrypt استفاده می‌شود.

```text
Plaintext + Key  --Encrypt-->  Ciphertext
Ciphertext + Key --Decrypt-->  Plaintext
```

مقایسهٔ سریع با Asymmetric (فصل‌های ۱۰+):

| | Symmetric | Asymmetric |
|---|-----------|------------|
| کلید | یک Secret مشترک | Public / Private |
| سرعت | معمولاً خیلی سریع‌تر | کندتر برای دادهٔ بزرگ |
| کاربرد اصلی | حجم داده، Disk، تونل بعد از Handshake | تبادل کلید، Signature، هویت |

در عمل، پروتکل‌هایی مثل TLS اغلب با Asymmetric شروع می‌کنند و ترافیک را با Symmetric ادامه می‌دهند. برای اپ شما: دادهٔ بزرگ → Symmetric؛ توزیع اعتماد و امضا → Asymmetric.

## ۵.۲ Block Cipher و جایگاه AES

**AES (Advanced Encryption Standard)** یک Block Cipher است: روی بلوک‌های ثابت (۱۲۸ بیت = ۱۶ بایت) کار می‌کند.

خود AES فقط «یک بلوک را با کلید عوض می‌کند». برای پیام بلند به **Mode of Operation** نیاز دارید ([فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md)). وقتی می‌گویید «AES»، در Production معمولاً منظورتان AES به‌همراه یک Mode استاندارد است (ترجیحاً AEAD مثل GCM).

چرا AES رایج است؟

- استاندارد بررسی‌شده و همه‌جا پشتیبانی می‌شود؛
- سخت‌افزار مدرن اغلب AES-NI دارد (سریع و کمتر مستعد پیاده‌سازی ناشیانهٔ نرم‌افزاری)؛
- جایگزین اختراع Cipher خودتان است.

Cipherهای متقارن تاریخی دیگر (DES، 3DES، RC4 در بسیاری زمینه‌ها) را برای طراحی جدید انتخاب نکنید مگر اجبار سازگاری شدید و Review امنیتی.

## ۵.۳ اندازهٔ کلید: AES-128 و AES-256

| گونه | طول کلید | طول بلوک |
|------|----------|----------|
| AES-128 | ۱۲۸ بیت (۱۶ بایت) | ۱۲۸ بیت |
| AES-192 | ۱۹۲ بیت | ۱۲۸ بیت |
| AES-256 | ۲۵۶ بیت (۳۲ بایت) | ۱۲۸ بیت |

نکات عملی:

- **امنیت در برابر جستجوی کلید خام** برای ۱۲۸ بیت در برابر دشمن کلاسیک واقع‌بینانه بسیار بالاست — به شرط تولید کلید با CSPRNG و نگهداری درست.
- **AES-256** حاشیهٔ بیشتر و گاهی الزام Policy/Compliance دارد؛ کمی کندتر است ولی معمولاً در سرویس‌ها قابل‌چشم‌پوشی است.
- بزرگ‌تر بودن عدد روی کاغذ، ضعف Key Management را جبران نمی‌کند. کلید ۲۵۶بیتی در Git همچنان فاجعه است.

انتخاب سرانگشتی امروز: AES-128-GCM یا AES-256-GCM از کتابخانهٔ استاندارد — مگر Policy چیز دیگری بگوید. بحث عمیق AEAD در [فصل ۱۷](17-aead-authenticated-encryption.md).

## ۵.۴ کلید باید Secret بماند — مدل تهدید کلید

قدرت AES روی این فرض است: دشمن کلید را ندارد.

اگر دشمن کلید را دارد:

- Confidentiality از بین می‌رود؛
- بسته به Mode، ممکن است بتواند پیام جعلی بسازد مگر Authenticity جدا باشد.

مسیرهای رایج نشت کلید (مفهومی، برای دفاع):

- Commit در Repository؛
- لاگ Debug و Crash Dump؛
- Image کانتینر با Env؛
- Backup بدون کنترل دسترسی؛
- Ticket پشتیبانی با Config؛
- هم Rememory Process روی Host مشترک.

Threat Model شما باید بگوید کلید کجا زنده است و چه کسانی به آن Process دسترسی دارند ([فصل ۲](02-cia-threat-model-and-adversary.md) و [فصل ۱۹](19-key-management-rotation-kms.md)).

## ۵.۵ Key در برابر Password

| | Cryptographic Key | Password (رمز عبور انسان) |
|---|-------------------|---------------------------|
| منبع | معمولاً CSPRNG یا KDF استاندارد | ذهن انسان / مدیر رمز |
| Entropy | بالا و یکنواخت در صورت تولید درست | اغلب پایین و قابل‌حدس |
| قالب | بایت‌های خام (بعداً Hex/Base64 برای نمایش) | رشتهٔ متنی |
| استفاده مستقیم به‌عنوان کلید AES؟ | بله اگر طول و کیفیت درست باشد | خیر — باید از KDF عبور کند |

اگر کاربر Passphrase می‌دهد تا فایلی رمز شود، مسیر درست مفهومی:

```text
Passphrase
  → KDF (مثلاً Argon2 / PBKDF2 با پارامتر مناسب و Salt)
  → Key بایت‌های AES
  → Encrypt با AEAD
```

گذاشتن رشتهٔ `"P@ssw0rd!"` مستقیماً به‌عنوان کلید ۱۶بایتی، هم از نظر Entropy و هم از نظر طول/کدگذاری، اشتباه است.

Password برای Login در DB هم معمولاً اصلاً کلید AES نمی‌شود — Password Hashing جداست ([فصل ۹](09-password-hashing-bcrypt-argon2.md)).

## ۵.۶ کلید کجا زندگی می‌کند؟ (نمای بالا)

لایه‌های رایج از ضعیف به قوی‌تر (ساده شده):

1. **Hard-coded در سورس** — غیرقابل‌قبول برای Production.
2. **فایل Config روی Disk سرور** — بهتر با دسترسی محدود OS؛ هنوز Backup و Insider را در نظر بگیرید.
3. **Environment Variable** — رایج در Twelve-Factor؛ مواظب لاگ و Orchestrator UI باشید.
4. **Secret Manager / Vault** — دسترسی ممیزی‌شده، Rotation آسان‌تر.
5. **KMS (Key Management Service)** — اغلب App کلید خام را نمی‌بیند؛ عملیات Encrypt/Decrypt یا Unwrap با API.
6. **HSM / TPM** — مرز سخت‌افزاری؛ در [فصل ۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md).

مدل ذهنی مفید: **Data Encryption Key (DEK)** برای داده، و **Key Encryption Key (KEK)** برای رمز کردن DEK. DEKها قابل Rotation و محدود به حوزه؛ KEK در KMS/HSM می‌ماند.

## ۵.۷ AES چه چیزی را تضمین نمی‌کند؟

حتی با کلید عالی:

- **Integrity Alone** را نمی‌دهد مگر Mode احراز هویت‌شده (GCM و مشابه) یا MAC جدا؛
- **Authenticity طرف مقابل** را نمی‌دهد (آن TLS/Signature است)؛
- **Authorization** را نمی‌دهد (کاربر A نباید رکورد B را بخواند — کنترل دسترسی)؛
- **Availability** را نمی‌دهد (گم شدن کلید = از دست رفتن داده).

AES ابزار محرمانگی متقارن است، نه کل امنیت اپ.

## ۵.۸ انتخاب کتابخانه، نه اختراع

قواعد دفاعی:

- از API سطح‌بالای زبان/فریم‌ورک استفاده کنید که Mode امن پیش‌فرض دارد؛
- پارامترها (IV، Tag، AAD) را طبق مستند همان API پر کنید؛
- Cipher و Mode خودساخته یا کپی از Blog قدیمی بدون AEAD را وارد Production نکنید؛
- «AES در ECB» را اگر جایی دیدید، زنگ خطر بدانید ([فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md)).

## ۵.۹ آزمایش فکری

سرویس شما شمارهٔ کارت را در DB نگه می‌دارد (فرض Compliance جدا).

1. کلید AES را در همان جدول کنار Ciphertext بگذارید — چه فرض Threat Model نقض شده؟
2. همان کلید را برای همهٔ مستأجران (Tenant) Multi-tenant استفاده کنید — ریسک عملیاتی چیست؟
3. برای Reverse Engineering کلاینت دسکتاپ، کلید را داخل باینری بگذارید تا «آفلاین Decrypt» شود — آیا Confidentiality در برابر کاربر دستگاه معنا دارد؟

## ۵.۱۰ مرز این فصل

ریاضیات داخلی S-Box و دورهای AES را پوشش نمی‌دهیم. Modeها، IV و AEAD در فصل بعد و ۱۷. مدیریت کلید عملیاتی در ۱۹ و ۲۰.

---

**جمع‌بندی:** Symmetric یعنی یک کلید مشترک. AES استاندارد بلوکی است؛ در عمل با Mode می‌آید. ۱۲۸ یا ۲۵۶ را با Key Management بسنجید نه با افسانه. Password ≠ Key. محل زندگی کلید، اندازهٔ بیت را بی‌اثر می‌کند اگر نشت کند.

### چک‌لیست خودآزمایی

- [ ] فرق Symmetric و Asymmetric را در یک جمله می‌گویید.
- [ ] می‌دانید AES Alone بدون Mode برای پیام بلند کافی نیست.
- [ ] مسیر Passphrase → KDF → Key را بلدید.
- [ ] حداقل سه جای ممنوع برای ذخیرهٔ کلید نام می‌برید.
- [ ] می‌دانید AES جایگزین Access Control نیست.

**قبلی:** [فصل ۴ — تصادفی بودن، Entropy و CSPRNG](04-randomness-entropy-csprng.md) | **بعدی:** [فصل ۶ — Modeهای بلوکی: ECB، CBC، CTR، GCM](06-block-modes-ecb-cbc-ctr-gcm.md)
