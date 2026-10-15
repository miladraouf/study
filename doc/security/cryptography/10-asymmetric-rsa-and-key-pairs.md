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

# ۱۰. رمز نامتقارن: RSA و جفت‌کلید

**هدف یادگیری:** مدل Public Key / Private Key را درونی کنید، نقش RSA در Encryption در برابر Signing را جدا کنید، اندازهٔ کلید و Paddingهای مدرن (OAEP / PSS) را بشناسید، و ایدهٔ Hybrid Encryption (رمز ترکیبی) را برای دادهٔ واقعی به‌کار ببرید.

**پیش‌نیاز:** رمز متقارن و AES از [فصل ۵](05-symmetric-primitives-aes-and-keys.md)؛ تفاوت اهداف از [فصل ۱](01-mental-model-crypto-goals.md). فصل‌های ۸ و ۹ برای تمایز MAC و Password Hash مفیدند ولی برای فهم جفت‌کلید اجباری نیستند.

**خروجی پایان فصل:** می‌گویید چه چیزی را با Public رمز می‌کنند و چه چیزی را با Private امضا؛ چرا فایل بزرگ را مستقیم با RSA رمز نمی‌کنید؛ و ترکیب «RSA برای Wrap کردن کلید AES» را توضیح می‌دهید.

**قبلی:** [فصل ۹ — Password Hashing](09-password-hashing-bcrypt-argon2.md) | **بعدی:** [فصل ۱۱ — Diffie–Hellman](11-key-exchange-diffie-hellman.md)

---

## ۱۰.۱ چرا نامتقارن؟

در رمز متقارن، همان Key را فرستنده و گیرنده باید از قبل داشته باشند. توزیع امن آن Key خودش مسئله است.

Asymmetric Cryptography (رمزنگاری نامتقارن) یک **Key Pair (جفت‌کلید)** می‌سازد:

```text
Private Key  → محرمانه؛ فقط مالک
Public Key   → قابل انتشار؛ همه می‌توانند ببینند
```

عملیات طوری طراحی شده‌اند که:

- آنچه با Public رمز شود، فقط با Private باز می‌شود (مدل Encryption)؛
- آنچه با Private امضا شود، با Public تأیید می‌شود (مدل Signature — جزئیات در [فصل ۱۳](13-digital-signatures.md)).

هرگز Private Key را در مخزن عمومی، Image داکر، یا لاگ نگذارید. Public Key به‌تنهایی Secret نیست.

## ۱۰.۲ RSA در یک نگاه کاربردی

RSA روی مسئلهٔ سخت ریاضی (فاکتورگیری اعداد بزرگ مرتبط با مدول) بنا شده. برای استفادهٔ روزمره لازم نیست اثبات را حفظ کنید؛ لازم است **Padding و اندازهٔ کلید** درست را انتخاب کنید و از API سطح‌بالا استفاده کنید.

جریان مفهومی تولید:

```text
تولید Key Pair (مثلاً 2048 یا 3072 بیت)
  → Private را در HSM / KMS / فایل محدود ذخیره کنید
  → Public را در Certificate یا فایل `.pub` منتشر کنید
```

## ۱۰.۳ دو نقش جدا: Encrypt در برابر Sign

| هدف | با کدام کلید عمل می‌کنید؟ | طرف مقابل چه می‌کند؟ |
|-----|---------------------------|----------------------|
| محرمانگی برای مالک کلید | فرستنده با **Public** رمز می‌کند | مالک با **Private** Decrypt می‌کند |
| اصالت از طرف مالک | مالک با **Private** Sign می‌کند | همه با **Public** Verify می‌کنند |

دام مرگبار: «با Private رمز کردم تا همه با Public بخوانند.» آن الگو Encryption برای محرمانگی نیست؛ در بهترین حالت شبیه Signature خام و خطرناک است. نقش‌ها را قاطی نکنید.

برای API و پیام‌رسانی مدرن، اغلب Signature و Key Exchange جدا از «RSA خام برای همه چیز» ترجیح داده می‌شوند؛ RSA هنوز در بسیاری Certificateها و Hybrid Wrapها دیده می‌شود.

## ۱۰.۴ اندازهٔ کلید (Key Size)

| اندازهٔ RSA | وضعیت عملی تقریبی |
|-------------|-------------------|
| ۱۰۲۴ بیت | منسوخ برای سیستم جدید؛ مهاجرت کنید |
| ۲۰۴۸ بیت | حداقل رایج قابل‌قبول برای بسیاری کاربردهای فعلی |
| ۳۰۷۲ بیت | هم‌تراز تقریبی با سطح امنیتی بالاتر / هم‌راستا با توصیه‌های سخت‌گیرانه‌تر |
| ۴۰۹۶ بیت | قوی‌تر ولی کندتر؛ برای عمر طولانی یا سیاست خاص |

ECC با کلید کوتاه‌تر سطح مشابه می‌دهد؛ مقایسه در [فصل ۱۲](12-elliptic-curves-ecc-practical.md). Post-Quantum افق جداست ([فصل ۲۴](24-post-quantum-cryptography-intro.md)).

## ۱۰.۵ Padding: OAEP و PSS

RSA «خام» روی بلوک عدد بدون Padding استاندارد **ناامن** است. همیشه از طرح‌های استاندارد کتابخانه استفاده کنید:

- **RSA-OAEP** (با Hashهایی مثل SHA-256): برای **Encryption** / Key Encapsulation.
- **RSA-PSS**: برای **Digital Signature**.
- طرح‌های قدیمی مثل PKCS#1 v1.5 برای Encryption در سیستم جدید توصیه نمی‌شوند؛ برای Signature هنوز در اکوسیستم‌های قدیمی دیده می‌شود ولی PSS ترجیح مدرن است.

اگر API فقط می‌گوید `RSA/ECB/PKCS1Padding` بدون OAEP، مستندات به‌روز و گزینه‌های OAEP/PSS را بررسی کنید.

## ۱۰.۶ Hybrid Encryption: RSA کلید AES را می‌پیچد

RSA برای دادهٔ بزرگ کند است و محدودیت طول دارد (تقریباً به اندازهٔ کلید منهای سربار Padding). الگوی استاندارد صنعت:

```text
1) یک AES Key تصادفی (مثلاً 256-bit) از CSPRNG بسازید
2) داده را با AES-GCM (AEAD) رمز کنید
3) همان AES Key را با RSA-OAEP و Public گیرنده Wrap (بپیچید) کنید
4) ارسال: wrapped_key || nonce || ciphertext || tag
```

گیرنده با Private، AES Key را Unwrap می‌کند، سپس AEAD را Decrypt/Verify می‌کند.

این همان ایدهٔ پشت بسیاری فرمت‌های «فایل رمزشده برای یک گیرنده» و بخشی از عقلانیت TLS است (جزئیات پروتکل در [فصل ۱۶](16-tls-how-https-actually-works.md)).

```text
[ RSA-OAEP(pub, aes_key) ]  +  [ AES-GCM(aes_key, plaintext) ]
         ↑ نامتقارن کوچک              ↑ متقارن برای حجم بالا
```

## ۱۰.۷ تولید و نگهداری عملی

```bash
# مثال مفهومی OpenSSL — مسیر و passphrase را مطابق سیاست امنیتی خود بگذارید
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out private.pem
openssl pkey -in private.pem -pubout -out public.pem
```

- Private را با Permission محدود و ترجیحاً Passphrase یا HSM محافظت کنید.
- Backup کلید را مثل دارایی حساس مدیریت کنید؛ گم شدن Private یعنی دادهٔ فقط-برای-شما از دست می‌رود.
- Rotation: Key Pair جدید بسازید، Public جدید را منتشر کنید، دادهٔ جدید را با آن Wrap کنید؛ برای دادهٔ قدیمی تا پایان عمر به کلید قدیم نیاز دارید مگر Re-encrypt کنید.

## ۱۰.۸ محدودیت‌ها و دام‌ها

- RSA محرمانگی جلوه‌ای می‌دهد اگر Public درست به گیرنده برسد؛ اگر مهاجم Public جعلی را به فرستنده بدهد، پیام برای مهاجم رمز می‌شود — نیاز به Trust (اعتماد) از راه Certificate / PKI ([فصل ۱۵](15-pki-certificates-and-trust-chains.md)).
- امضای RSA را با Encryption قاطی نکنید.
- «RSA-2048 پس forever امن است» را فرض نکنید؛ سیاست سازمانی و افق زمانی مهم است.
- خودتان ماژول و نما را از عدد اول نسازید؛ از کتابخانه استفاده کنید.

## ۱۰.۹ چک‌لیست پایان فصل

- [ ] Public را منتشر و Private را قفل می‌کنم؛ نقش Encrypt و Sign را جدا می‌دانم.
- [ ] برای دادهٔ حجیم، Hybrid: AES-GCM + RSA-OAEP Wrap.
- [ ] OAEP برای رمز، PSS برای امضا (در سیستم جدید).
- [ ] حداقل ۲۰۴۸ بیت برای RSA جدید؛ ۱۰۲۴ را بازنشسته می‌کنم.
- [ ] کلید را hard-code نمی‌کنم؛ Backup و Rotation دارم.
- [ ] بدون تأیید هویت Public Key، به محرمانگی در برابر MITM اعتماد نمی‌کنم.

## ۱۰.۱۰ آزمایش فکری

می‌خواهید گزارش محرمانه را برای واحد مالی بفرستید. فقط Public آن‌ها را از یک کانال ناامن گرفته‌اید. Hybrid Encryption را درست پیاده کرده‌اید. کدام حلقه هنوز می‌تواند بشکند؟ اگر به‌جای Wrap کلید AES، کل فایل ۱۰ مگابایتی را تکه تکه با RSA رمز کنید، چه مشکلات عملی پیش می‌آید؟

---

**جمع‌بندی:** جفت‌کلید توزیع Secret از پیش‌مشترک را دور می‌زند؛ RSA با OAEP/PSS و اندازهٔ کافی، معمولاً برای Wrap کلید یا امضا در اکوسیستم‌های موجود است. برای توافق کلید روی کانال عمومی بدون ارسال کلید متقارن خام، [فصل ۱۱ — Diffie–Hellman](11-key-exchange-diffie-hellman.md) را بخوانید.
