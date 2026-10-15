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

# ۲۴. مقدمهٔ Post-Quantum Cryptography (PQC)

**هدف یادگیری:** بفهمید چرا رایانش کوانتومی روی بعضی الگوریتم‌های امروزی تهدید نظری/بلندمدت است؛ نام‌های استاندارد NIST برای KEM و Signature را بشناسید؛ ایدهٔ Hybrid TLS را درک کنید؛ و ذهنیت Migration (مهاجرت) را قبل از عجلهٔ تعویض همهٔ کلیدها بسازید.

**پیش‌نیاز:** [فصل ۱۰ — RSA](10-asymmetric-rsa-and-key-pairs.md)، [فصل ۱۱ — DH](11-key-exchange-diffie-hellman.md)، [فصل ۱۲ — ECC](12-elliptic-curves-ecc-practical.md)، [فصل ۱۶ — TLS](16-tls-how-https-actually-works.md)، [فصل ۲۳ — اصول پروتکل](23-protocol-design-principles.md).

**خروجی پایان فصل:** می‌توانید توضیح دهید کدام خانواده‌ها در برابر تهدید کوانتومی آسیب‌پذیرند، ML-KEM و ML-DSA را در گفتگو نام ببرید، و یک برنامهٔ مهاجرت Hybrid/Inventory برای سازمان فرضی پیشنهاد دهید.

**قبلی:** [فصل ۲۳ — اصول طراحی پروتکل](23-protocol-design-principles.md) | **بعدی:** [فصل ۲۵ — سختی و مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md)

---

## ۲۴.۱ مسئله به زبان مهندسی

بیشتر Public-Key Cryptography امروز روی مسائل ریاضی خاصی سوار است:

- Factoring (تجزیه به عامل‌ها) → RSA؛
- Discrete Logarithm (لگاریتم گسسته) روی گروه‌های کلاسیک یا منحنی بیضوی → DH، ECDH، ECDSA، EdDSA.

الگوریتم‌های کوانتومی شناخته‌شده (به‌ویژه خانوادهٔ Shor در مدل نظری) این مسائل را برای اندازهٔ کلید عملی امروز، در صورت وجود رایانهٔ کوانتومی به‌اندازهٔ کافی بزرگ و پایدار، تهدید می‌کنند. زمان دقیق «روز Q-Day» نامشخص است؛ برای معماری، مهم این است که:

1. **دادهٔ بلندعمر** که امروز Ciphertext آن ضبط شود، فردا ممکن است باز شود (Store Now, Decrypt Later)؛
2. **زیرساخت کلید و PKI** سال‌ها طول می‌کشد تا عوض شود؛ پس Migration از الان برنامه‌ریزی می‌خواهد؛
3. **Symmetric Crypto** (مثل AES-256) و Hashهای قوی، نسبت به تهدید کوانتومی شناخته‌شده وضعیت بهتری دارند (اغلب با بزرگ‌تر کردن کلید/خروجی مدیریت می‌شوند) — بحران اصلی فعلاً روی Public-Key است.

این فصل مقدمهٔ عملی است، نه فیزیک کوانتومی و نه پیاده‌سازی الگوریتم‌های مشبکه‌ای از صفر.

## ۲۴.۲ Post-Quantum Cryptography چیست؟

PQC یعنی الگوریتم‌هایی که روی مسائل ریاضی متفاوت (مثلاً Lattice / مشبکه، Hash-based، Code-based و …) بنا شده‌اند و هدفشان مقاومت در برابر دشمن کلاسیک **و** کوانتومی است — در حد دانش امروز و تحلیل‌های عمومی.

تفاوت با «Quantum Cryptography» / QKD: آن‌ها کانال فیزیکی کوانتومی‌اند و برای اکثر بک‌اندهای سازمانی موضوع روزمره نیستند. اینجا صحبت از **جایگزینی الگوریتم نرم‌افزاری/استاندارد** در TLS، Signature و KEM است.

## ۲۴.۳ خروجی فرآیند NIST (نام‌هایی که باید بلد باشید)

NIST پس از رقابت چندساله، خانواده‌هایی را برای استانداردسازی انتخاب کرد. نام‌های رایج در صنعت (قدیمی و جدید):

| نقش | نام رایج قبلی | نام استاندارد (تقریبی) | کاربرد مهندسی |
|-----|---------------|------------------------|----------------|
| KEM (Key Encapsulation Mechanism) | Kyber | ML-KEM (FIPS 203) | توافق/کپسوله‌سازی کلید مشترک امن |
| Signature | Dilithium | ML-DSA (FIPS 204) | امضای دیجیتال عمومی |
| Signature (جایگزین/مکمل) | SPHINCS+ | SLH-DSA (FIPS 205) | امضای Hash-based؛ اندازه بزرگ‌تر، فرضیات متفاوت |
| KEM دیگر / جایگزین | — | خانواده‌های بعدی در مسیر استاندارد | تنوع و پشتیبان الگوریتمی |

نکات عملی:

- در مستندات و کتابخانه‌ها ممکن است هنوز `Kyber768` یا `Dilithium3` ببینید؛ با نام‌های ML-KEM / ML-DSA متناظرند (پارامترها را از جدول رسمی/کتابخانه بخوانید)؛
- اندازهٔ Public Key و Ciphertext/Signature معمولاً از ECDH/ECDSA بزرگ‌تر است → اثر روی Handshake، Certificate، پهنای باند و ذخیره؛
- پیاده‌سازی باید از کتابخانهٔ معتبر و به‌روز بیاید؛ پارامتر را خودتان «کم کنید» تا سبک شود.

## ۲۴.۴ Hybrid TLS / Hybrid Key Exchange

تا اعتماد بلندمدت به PQC و سازگاری اکوسیستم کامل شود، الگوی رایج **Hybrid (ترکیبی)** است:

```text
SharedSecret = KDF(
  classical_shared (مثلاً X25519)
  ||
  pqc_shared (مثلاً ML-KEM)
)
```

ایدهٔ امنیتی مهندسی (ساده شده): برای شکستن نشست، مهاجم باید **هر دو** جزء را بشکند — اگر یکی از دو جهان (کلاسیک یا PQC) هنوز امن بماند، نشست از آن مسیر محافظت می‌شود. جزئیات Binding و KDF داخل پیاده‌سازی TLS/کتابخانه است؛ شما باید:

- از نسخه‌ای از Stack شبکه استفاده کنید که Hybrid را به‌صورت استاندارد پشتیبانی می‌کند؛
- Cipher/Group را در Config Allow-list کنید؛
- متریک Handshake Failure و Latency را بعد از روشن کردن Hybrid ببینید.

«خودتان دو ECDH را با OR منطقی بچسبانید» همان DIY ممنوعِ [فصل ۲۳](23-protocol-design-principles.md) است. Hybrid را از OpenSSL/BoringSSL/ارائه‌دهندهٔ Cloud یا Library رسمی بگیرید.

## ۲۴.۵ Signature و PKI در دنیای PQC

مهاجرت Signature سخت‌تر از KEM روی Wire است، چون:

- Certificate Chain، Root Store، HSM، و ابزار Signing Release همه درگیر می‌شوند؛
- اندازهٔ کلید/امضا روی Firmware Update و سند قانونی اثر دارد؛
- اعتماد به Root سال‌هاست؛ تعویض Root پروژهٔ سازمانی است نه یک PR.

ذهنیت عملی:

1. Inventory کنید کجا RSA/ECDSA برای امضای بلندعمر دارید (کد، سند، Timestamp، CA داخلی)؛
2. برای کانال کوتاه‌عمر (TLS Session) اولویت با Hybrid KEM است؛
3. برای امضای بلندعمر، طرح Dual-Sign یا مهاجرت تدریجی به ML-DSA/SLH-DSA را با تیم PKI طراحی کنید؛
4. HSM/KMS باید الگوریتم جدید را پشتیبانی کند قبل از Cutover — [فصل ۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md).

## ۲۴.۶ Store Now, Decrypt Later (ضبط کن، بعداً باز کن)

اگر مهاجم Ciphertext ترافیک یا Backup را امروز ذخیره کند و سال‌ها بعد کلید Public-Key شکسته شود، محرمانگی گذشته از بین می‌رود. برای داده‌هایی با عمر حساسیت بالا (سلامت، اسرار تجاری، هویت دولتی):

- اولویت Migration روی **Key Exchange / Envelope Encryption** که به RSA/ECDH وابسته است؛
- AES-GCM با کلید ۲۵۶ بیتی برای لایهٔ متقارن معمولاً بخش راحت‌تر معادله است؛
- فرض نکنید «چون امروز کوانتوم نیست، Backup پنج‌ساله امن است».

## ۲۴.۷ ذهنیت Migration (نه Panic)

برنامهٔ واقع‌بینانه برای تیم بک‌اند:

| فاز | کار | خروجی |
|-----|-----|--------|
| ۱. Inventory | کجا RSA/ECDH/ECDSA دارید؟ TLS، VPN، JWT، S/MIME، Signing Artifact | جدول دارایی + عمر داده |
| ۲. وابستگی | نسخهٔ OpenSSL، JDK، Load Balancer، موبایل SDK | گلوگاه Compatibility |
| ۳. آزمایش Hybrid | محیط Staging با متریک Latency/CPU/Failure | گزارش ظرفیت |
| ۴. Crypto Agility | `version` / `key_id` / Algorithm ID روی پیام‌ها ([۲۳](23-protocol-design-principles.md)) | امکان تعویض بدون Big Bang |
| ۵. Rollout تدریجی | درصد ترافیک، Feature Flag، Rollback | Cutover کنترل‌شده |
| ۶. بازنشستگی | حذف الگوریتم ضعیف از Allow-list | کاهش سطح حمله |

اشتباه رایج: تعویض همهٔ JWTها به یک الگوریتم آزمایشی ناشناخته بدون Review. درست: از استاندارد NIST + Library پخته + Hybrid جایی که صنعت توافق دارد.

## ۲۴.۸ چه چیزی را امروز عوض نکنید؟

- Password Hashing با Argon2 — تهدید اصلی کوانتوم روی Offline hash با طراحی درست، با پارامتر و Salt مدیریت می‌شود؛ موضوع جدا از PQC Public-Key است؛
- AES-GCM برای داده در Rest با مدیریت کلید خوب — نگه دارید؛ روی Wrapping Key و نحوهٔ توافق کلید تمرکز کنید؛
- کد خودساخته «PQC از روی مقاله» — ممنوع برای Production.

## ۲۴.۹ ارتباط با مفاهیم امنیتی

«مقاومت کوانتومی» جایگزین مفاهیم IND-CPA/IND-CCA نمی‌شود؛ فقط فرض دشمن را گسترش می‌دهد. برای شهود کلاسیک امنیتی [فصل ۲۵](25-cryptographic-hardness-and-security-notions.md) را بخوانید؛ بعد بپرسید: آیا طرح PQC انتخابی شما در مدل کلاسیک هم CCA-secure است و آیا پیاده‌سازی Audited دارد؟

## ۲۴.۱۰ چک‌لیست آمادگی PQC

1. Inventory الگوریتم‌های نامتقارن انجام شده؟
2. داده با حساسیت > ۵–۱۰ سال شناسایی شده؟
3. Stack شبکه قابلیت Hybrid / ML-KEM دارد یا Roadmap فروشنده مشخص است؟
4. Crypto Agility (نسخه، Key ID) در فرمت پیام هست؟
5. HSM/KMS و CA داخلی Roadmap PQC دارند؟
6. تست Staging با بودجهٔ Latency/Size انجام شده؟
7. هیچ پیاده‌سازی خانگی PQC در Repo نیست؟

## ۲۴.۱۱ جمع‌بندی

PQC پاسخ استاندارد صنعت به تهدید بلندمدت روی RSA/ECC است. نام‌های ML-KEM (Kyber) و ML-DSA (Dilithium) را بشناسید، برای TLS به Hybrid فکر کنید، از Panic و DIY دوری کنید، و با Inventory + Agility مهاجرت کنید. سختی محاسباتی پشت این ادعاها در فصل بعد دقیق‌تر می‌شود.

---

**قبلی:** [فصل ۲۳ — اصول طراحی پروتکل](23-protocol-design-principles.md) | **بعدی:** [فصل ۲۵ — سختی و مفاهیم امنیتی](25-cryptographic-hardness-and-security-notions.md)
