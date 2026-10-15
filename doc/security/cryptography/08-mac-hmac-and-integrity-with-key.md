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

# ۸. MAC، HMAC و یکپارچگی با کلید

**هدف یادگیری:** تفاوت Hash (تابع درهم‌ساز) و MAC (کد اصالت پیام) را بفهمید، HMAC-SHA256 را به‌عنوان انتخاب روزمره بشناسید، و بدانید Authenticity (اصالت) پیام بدون کلید مشترک تضمین نمی‌شود.

**پیش‌نیاز:** [فصل ۷ — توابع Hash: SHA و Integrity](07-hash-functions-sha-and-integrity.md)؛ آشنایی با Confidentiality (محرمانگی) در برابر Integrity (یکپارچگی) از [فصل ۱](01-mental-model-crypto-goals.md).

**خروجی پایان فصل:** برای یک API Payload یا فایل تنظیمات می‌گویید آیا فقط Hash کافی است یا MAC لازم است؛ الگوی «ابتدا Verify کنید، بعد Decrypt کنید» را توضیح می‌دهید؛ و می‌دانید کجا AEAD جای MAC جدا را می‌گیرد.

**قبلی:** [فصل ۷ — توابع Hash](07-hash-functions-sha-and-integrity.md) | **بعدی:** [فصل ۹ — Hash کردن رمز عبور](09-password-hashing-bcrypt-argon2.md)

---

## ۸.۱ Hash Alone کافی نیست

Hash یک Digest (خلاصه) ثابت از داده می‌سازد. هر کسی می‌تواند همان الگوریتم را روی پیام عوض‌شده اجرا کند و Digest جدید بسازد. اگر مهاجم هم پیام و هم Digest را عوض کند، گیرنده فقط با Hash نمی‌فهمد که دستکاری رخ داده — چون Digest «درست» برای پیام جعلی است.

مدل ذهنی:

```text
Hash:  هر کسی Digest می‌سازد (بدون Secret)
MAC:   فقط دارندهٔ Key (کلید) می‌تواند Tag معتبر بسازد
```

پس Hash برای Integrity در برابر خطای تصادفی (مثل خرابی دیسک) مفید است؛ برای Integrity در برابر دشمن فعال، به چیزی با Key نیاز دارید: MAC یا Signature (امضای دیجیتال).

## ۸.۲ MAC چیست؟

MAC (Message Authentication Code / کد اصالت پیام) تابعی است که از `message` و `key` یک `tag` می‌سازد:

```text
tag = MAC(key, message)
```

گیرندهٔ هم‌کلید همان محاسبه را تکرار می‌کند و Tag را مقایسه می‌کند. اگر یکی باشد، با احتمال بسیار بالا:

1. پیام از زمان ساخت Tag عوض نشده (Integrity)؛
2. سازندهٔ Tag کلید را داشته (Authenticity در معنای «از طرف دارندهٔ کلید»).

MAC محرمانگی نمی‌دهد. پیام می‌تواند Plaintext باشد و فقط Tag کنارش برود. برای محرمانگی باید Encryption جدا یا AEAD داشته باشید.

### مقایسهٔ سریع

| ابزار | کلید؟ | چه کسی می‌سازد؟ | هدف اصلی |
|-------|--------|------------------|----------|
| Hash (مثل SHA-256) | خیر | همه | Integrity در برابر خطا / Fingerprint |
| MAC (مثل HMAC) | مشترک (Symmetric) | دارندهٔ کلید مشترک | Integrity + Authenticity متقارن |
| Digital Signature | جفت Public/Private | فقط Private Key | Authenticity + Non-repudiation نامتقارن |

جزئیات امضا در [فصل ۱۳](13-digital-signatures.md).

## ۸.۳ HMAC و HMAC-SHA256

HMAC (Hash-based MAC) ساخت استاندارد MAC روی یک Hash تابع است. در عمل امروز، **HMAC-SHA256** انتخاب پیش‌فرض امن و رایج است:

```text
tag = HMAC-SHA256(key, message)
```

نکات عملی:

- **طول کلید:** حداقل به‌اندازهٔ خروجی Hash (برای SHA-256 یعنی ۳۲ بایت) از CSPRNG؛ کوتاه‌تر نکنید مگر پروتکل صریحاً بگوید.
- **خروجی:** معمولاً ۳۲ بایت خام یا Encoding مثل Hex/Base64 برای انتقال — Encoding رمز نیست.
- **مقایسهٔ Tag:** همیشه Constant-Time Compare (مقایسهٔ زمان‌ثابت) تا از Timing Leak جلوگیری شود؛ در فصل ۲۲ عمیق‌تر می‌شود.
- **الگوریتم‌های منسوخ برای MAC جدید:** ساخت‌های خودساخته مثل `SHA256(key || message)` را در Production استفاده نکنید؛ HMAC استاندارد است.

```bash
# مفهومی — بررسی وجود ابزار؛ مقدار واقعی را در کد با کتابخانهٔ رمزنگاری بسازید
openssl dgst -sha256 -hmac "replace-with-secret-key" message.bin
```

در اپلیکیشن، به‌جای shell، از API کتابخانهٔ استاندارد زبان خودتان (`crypto`، `javax.crypto.Mac`، و مشابه) استفاده کنید.

## ۸.۴ Authenticity پیام یعنی چه؟

«پیام Authentic است» یعنی: گیرنده‌ای که کلید را می‌شناسد باور دارد سازنده هم همان کلید را داشته. این **هویت انسانی** یا «همین کاربر لاگین‌شده» نیست؛ فقط «دارندهٔ این Secret» است.

سناریوهای روزمره:

- **Webhook / API Callback:** سرویس ثالث Body را با Shared Secret و HMAC امضا می‌کند؛ شما Tag را Verify می‌کنید قبل از پردازش پرداخت یا رویداد.
- **Cookie یا Token داخلی ساده:** اگر فقط یک سرور دارید و می‌خواهید دستکاری کلاینت را ببینید، گاهی HMAC روی Payload کافی است (JWT با HS256 همین ایده است — دام‌ها در [فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md)).
- **فایل پیکربندی توزیع‌شده:** اگر فقط Integrity لازم است و کلید بین طرف‌ها مشترک است، MAC روی فایل؛ اگر فرستنده باید برای همه قابل‌اثبات باشد، Signature بهتر است.

## ۸.۵ Encrypt-then-MAC و «Verify سپس Decrypt»

اگر Encryption و MAC را **جدا** ترکیب می‌کنید (مثلاً AES-CBC + HMAC)، ترتیب مهم است.

ترتیب توصیه‌شدهٔ کلاسیک:

```text
Encrypt-then-MAC:
  ciphertext = Encrypt(key_enc, plaintext)
  tag = MAC(key_mac, ciphertext)   # روی Ciphertext، نه Plaintext
  ارسال: ciphertext || tag

گیرنده:
  1) Verify(tag, ciphertext)  — اگر شکست، رد کنید و Decrypt نکنید
  2) Decrypt فقط بعد از موفقیت Verify
```

چرا Verify اول؟

- روی دادهٔ دستکاری‌شده Decrypt نکنید (کاهش سطح حمله و رفتار نامشخص Padding).
- اگر MAC روی Plaintext باشد (MAC-then-Encrypt)، گیرنده ممکن است قبل از اطمینان از اصالت، وارد مسیر Decrypt شود — الگوی پرخطا.

**امروز در اکثر سیستم‌های جدید:** به‌جای ترکیب دستی، از AEAD مثل AES-GCM استفاده کنید که Confidentiality و Integrity را یکجا می‌دهد. جزئیات در [فصل ۶](06-block-modes-ecb-cbc-ctr-gcm.md) و [فصل ۱۷](17-aead-authenticated-encryption.md). مفهوم «ابتدا اصالت را چک کن» حتی در AEAD هم برقرار است: کتابخانه قبل از بازگرداندن Plaintext، Tag را بررسی می‌کند.

## ۸.۶ کی MAC، کی AEAD، کی Signature؟

| نیاز | انتخاب معمول |
|------|----------------|
| کانال یا فایل رمزشده با یک کلید مشترک | AEAD (ترجیح) یا Encrypt-then-MAC درست |
| پیام/رویداد بدون نیاز به محرمانگی، فقط ضددستکاری با Secret مشترک | HMAC-SHA256 |
| اثبات برای طرف‌های متعدد بدون اشتراک Secret | Digital Signature |
| فقط تشخیص خرابی تصادفی، بدون دشمن | Hash کافی است |

دام رایج: گذاشتن Hash در کنار Ciphertext و فکر کردن که Integrity دارید. بدون کلید، مهاجم هر دو را عوض می‌کند.

## ۸.۷ مدیریت کلید MAC

- کلید MAC را با کلید Encryption قاطی نکنید؛ اگر هر دو لازم است، از Key Derivation (اشتقاق کلید) استاندارد دو کلید جدا بسازید یا AEAD تک‌کلید استفاده کنید.
- کلید را در Source Code hard-code نکنید؛ [فصل ۲۰](20-secrets-in-applications.md).
- Rotation (چرخش): نسخهٔ کلید (`kid`) را کنار Tag بفرستید تا در دورهٔ انتقال چند کلید Verify ممکن باشد.

## ۸.۸ چک‌لیست پایان فصل

- [ ] می‌دانم چرا `SHA-256(message)` به‌تنهایی Authenticity نمی‌دهد.
- [ ] برای Webhook با Shared Secret، HMAC-SHA256 را انتخاب می‌کنم نه MD5 خام.
- [ ] اگر CBC و MAC جدا دارم، Encrypt-then-MAC و Verify-before-Decrypt را رعایت می‌کنم.
- [ ] ترجیح می‌دهم به‌جای ترکیب دستی، AEAD بگیرم مگر دلیل پروتکلی داشته باشم.
- [ ] مقایسهٔ Tag را Constant-Time انجام می‌دهم.
- [ ] کلید MAC را از CSPRNG می‌گیرم و در مخزن کد نمی‌گذارم.

## ۸.۹ آزمایش فکری

یک فروشگاه Online یک Endpoint برای تأیید پرداخت از درگاه دارد. Body را با HMAC-SHA256 و Secret مشترک امضا می‌کند. اگر شما فقط Ciphertext را Decrypt کنید و HMAC را نخوانید، چه می‌شود؟ اگر HMAC را Verify کنید ولی Secret را در Git عمومی commit کرده باشید، چه خاصیتی از بین می‌رود؟

---

**جمع‌بندی:** Hash بدون کلید در برابر دشمن فعال Integrity نمی‌دهد. MAC با کلید مشترک Tag می‌سازد؛ HMAC-SHA256 انتخاب عملی است. در ترکیب با رمز، اول Verify کنید؛ در طراحی جدید ترجیحاً AEAD. برای اثبات عمومی بدون اشتراک Secret، به [فصل ۱۳ — امضای دیجیتال](13-digital-signatures.md) بروید — ولی قبل از آن، Password را درست Hash کنید: [فصل ۹](09-password-hashing-bcrypt-argon2.md).
