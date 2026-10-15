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

# ۶. Modeهای بلوکی: ECB، CBC، CTR، GCM

**هدف یادگیری:** بفهمید چرا Block Cipher Alone کافی نیست؛ ضعف مفهومی ECB، نقش IV در CBC، ایدهٔ CTR، و برتری GCM به‌عنوان AEAD را بدانید و Mode اختراع نکنید.

**پیش‌نیاز:** [فصل ۵ — AES و کلید](05-symmetric-primitives-aes-and-keys.md)؛ Nonce/IV از [فصل ۴](04-randomness-entropy-csprng.md).

**خروجی پایان فصل:** برای دادهٔ جدید AEAD (مثل AES-GCM) را انتخاب پیش‌فرض می‌دانید، می‌توانید بگویید چرا ECB الگو لو می‌دهد، و چک‌لیست «هرگز Mode خودم را نسازم» را رعایت می‌کنید.

**قبلی:** [فصل ۵ — رمز متقارن: AES، کلید و اندازه](05-symmetric-primitives-aes-and-keys.md) | **بعدی:** [فصل ۷ — توابع Hash: SHA و Integrity](07-hash-functions-sha-and-integrity.md)

---

## ۶.۱ چرا Mode لازم است؟

AES روی بلوک ۱۶بایتی کار می‌کند. پیام واقعی چند بلوک است. **Mode of Operation** قواعد زنجیر کردن بلوک‌ها، استفاده از IV/Nonce، و گاهی تولید Tag احراز هویت را تعریف می‌کند.

```text
Plaintext بلند
  → تقسیم/پرداخت Padding در صورت نیاز
  → Mode + Key + IV/Nonce
  → Ciphertext (+ Tag در AEAD)
```

انتخاب Mode غلط، AES «قوی» را به سیستم ضعیف تبدیل می‌کند. انتخاب Mode باید از استاندارد و کتابخانه بیاید، نه از خلاقیت شبانه.

## ۶.۲ ECB: چرا از نظر مفهومی بد است؟

**ECB (Electronic Codebook)** هر بلوک Plaintext را جدا و با همان کلید به Ciphertext نگاشت می‌کند.

خاصیت خطرناک مفهومی:

- بلوک‌های Plaintext یکسان → بلوک‌های Ciphertext یکسان؛
- الگوهای ساختاری (تصویر، قالب تکراری، جدول) در Ciphertext **قابل‌مشاهده** می‌مانند.

استعارهٔ معروف: تصویر پنگوئن که با ECB رمز شده هنوز سیلوئت پنگوئن را نشان می‌دهد. این یعنی Confidentiality در برابر دشمن Passive که فقط Ciphertext می‌بیند، برای دادهٔ ساخت‌یافته ناکافی است — حتی بدون «شکستن AES».

علاوه بر نشت الگو، ECB معمولاً Integrity هم نمی‌دهد. برای طراحی جدید: **ECB را استفاده نکنید** (جز آزمایش آموزشی کنترل‌شده روی یک بلوک برای فهم).

## ۶.۳ CBC: زنجیره و IV

**CBC (Cipher Block Chaining)** قبل از Encrypt هر بلوک، آن را با Ciphertext بلوک قبل XOR می‌کند. بلوک اول با **IV** XOR می‌شود.

نقش IV:

- دو پیام یکسان با IV متفاوت، Ciphertext متفاوت می‌سازند؛
- IV معمولاً کنار Ciphertext ذخیره/ارسال می‌شود و Secret نیست؛
- برای CBC، IV باید غیرقابل‌پیش‌بینی (عملاً تصادفی امن) باشد و برای هر پیام به‌درستی مدیریت شود.

محدودیت‌های مفهومی CBC در سیستم‌های مدرن:

- به‌تنهایی **Authenticated نیست** — دستکاری Ciphertext ممکن است به Plaintext خراب/مخرب منجر شود بدون تشخیص قطعی؛
- نیاز به Padding برای طول غیرمضرب بلوک؛ اشتباهات Padding در گذشته منبع آسیب‌پذیری پروتکل‌ها بوده (این دوره روش حمله آموزش نمی‌دهد؛ فقط می‌گوید پیاده‌سازی خودتان خطرناک است)؛
- سریال‌تر از CTR/GCM در موازی‌سازی Encrypt.

اگر مجبور به CBC هستید (میراث)، حداقل با MAC جدا در ترتیب استاندارد (Encrypt-then-MAC) و کتابخانهٔ درست — ولی برای سبز جدید، AEAD را ترجیح دهید.

## ۶.۴ CTR: شمارنده و جریان

**CTR (Counter mode)** از Block Cipher یک Keystream می‌سازد: Nonce/Counter را Encrypt می‌کند و با Plaintext XOR می‌کند. از نظر شکل، شبیه Stream Cipher رفتار می‌کند.

خواص مفید:

- موازی‌سازی خوب؛
- نیازی به Padding بلوکی به سبک CBC نیست.

فرض حیاتی:

- جفت **(Key, Nonce/Counter)** نباید Keystream تکراری بسازد. تکرار Nonce با همان کلید برای دو پیام، مدل امنیتی را می‌شکند (جزئیات سوءاستفاده اینجا نیست؛ طراحی باید تکرار را غیرممکن کند).

CTR Alone هم Authenticity نمی‌دهد. برای Integrity باید با MAC ترکیب شود یا مستقیماً به GCM بروید.

## ۶.۵ GCM: AEAD عملی

**GCM (Galois/Counter Mode)** ترکیب CTR-مانند با Authentication Tag است؛ نمونه‌ای از **AEAD (Authenticated Encryption with Associated Data)**.

چه می‌دهد؟

- **Confidentiality** برای Plaintext؛
- **Integrity و Authenticity** برای Ciphertext (و معمولاً برای AAD)؛
- **AAD (Additional Authenticated Data):** داده‌ای که رمز نمی‌شود ولی به Tag Bind می‌شود (مثلاً Header، شناسهٔ رکورد، نسخهٔ پروتکل) تا جداگانه عوض نشود.

مدل ذهنی:

```text
Encrypt(Key, Nonce, Plaintext, AAD) → Ciphertext + Tag
Decrypt(...): اگر Tag معتبر نباشد → شکست (Plaintext ندهید)
```

قانون طلایی پیاده‌سازی: اگر Verification Tag شکست خورد، داده را به‌عنوان معتبر مصرف نکنید.

Nonce در GCM: یکتا به‌ازای هر کلید. تکرار Nonce خطرناک است. بسیاری APIها Nonce/IV ۱۲بایتی تصادفی توصیه می‌کنند؛ محدودیت تعداد پیام به‌ازای کلید را در سیستم‌های بسیار پرحجم در مستند الگوریتم و [فصل ۱۷](17-aead-authenticated-encryption.md) ببینید.

## ۶.۶ جدول مقایسهٔ فشرده

| Mode | نشت الگو | IV/Nonce | Authentication | توصیه برای کار جدید |
|------|----------|----------|----------------|---------------------|
| ECB | بله، شدید | — | خیر | خیر |
| CBC | بهتر از ECB | IV تصادفی | خیر Alone | فقط میراث + MAC |
| CTR | بدون الگوی ECB | Nonce یکتا | خیر Alone | ترجیحاً داخل AEAD |
| GCM | طراحی‌شده برای کاربرد عمومی | Nonce یکتا | بله (AEAD) | بله، پیش‌فرض رایج |
| ChaCha20-Poly1305 | — | Nonce یکتا | بله (AEAD) | جایگزین عالی در بسیاری پشته‌ها |

ChaCha20-Poly1305 هم AEAD است و در موبایل/نرم‌افزار بدون AES-NI گاهی ترجیح داده می‌شود؛ همان اصول Nonce و «خودتان نسازید» برقرار است.

## ۶.۷ Associated Data و یکپارچگی متادیتا

مثال: رمز کردن فیلد `ssn` در ردیف کاربر `user_id=42`.

اگر فقط Ciphertext را Bind کنید، ممکن است مهاجمی با دسترسی DB Ciphertext را به ردیف دیگری کپی کند (Copy-Paste Attack مفهومی). با گذاشتن `user_id` در AAD، Decrypt فقط در همان بافت معتبر می‌شود.

AAD جایگزین Authorization کامل نیست، ولی کلاس باگ جابه‌جایی Ciphertext را سخت‌تر می‌کند.

## ۶.۸ هرگز Mode اختراع نکنید

الگوهای ممنوع در Production:

- XOR دستی با «کلید تکرارشونده»؛
- چند بار Encrypt با الگوریتم‌های قاطی برای «امن‌تر شدن» بدون تحلیل؛
- ECB به‌اضافهٔ «یک Hash کنارش» به‌جای AEAD استاندارد؛
- پیاده‌سازی CBC و Padding از روی مقاله بدون تست و بدون MAC؛
- استفاده از یک IV ثابت سراسری برای همهٔ رکوردها.

مسیر درست: یک کتابخانهٔ نگهداری‌شده، یک AEAD استاندارد، تست Round-trip و شکست Tag، و Rotation کلید.

## ۶.۹ ارتباط با بقیهٔ مسیر

- جزئیات بیشتر AEAD: [فصل ۱۷](17-aead-authenticated-encryption.md)
- MAC جدا اگر لازم شد: [فصل ۸](08-mac-hmac-and-integrity-with-key.md)
- انتخاب الگوریتم: [فصل ۲۱](21-algorithm-selection-cheat-sheet.md)

## ۶.۱۰ مرز این فصل

این فصل روش شکستن CBC یا بازیابی Plaintext از Nonce تکراری را آموزش نمی‌دهد. فقط می‌گوید فرض‌ها کدام‌اند و چرا پیش‌فرض شما باید AEAD باشد.

---

**جمع‌بندی:** Mode رفتار AES روی پیام بلند را می‌سازد. ECB الگو لو می‌دهد. CBC بدون Authentication ناقص است. CTR به یکتایی Nonce حساس است. GCM (و AEADهای مشابه) انتخاب روزمرهٔ درست‌اند. Mode خودساخته ننویسید.

### خودآزمایی

1. چرا دو بلوک یکسان در ECB مشکل‌سازند؟
2. IV در CBC Secret است یا نه؟ نقش اصلی‌اش چیست؟
3. اگر Tag در GCM معتبر نباشد چه باید کرد؟
4. یک مثال از داده برای AAD بزنید.

**قبلی:** [فصل ۵ — رمز متقارن: AES، کلید و اندازه](05-symmetric-primitives-aes-and-keys.md) | **بعدی:** [فصل ۷ — توابع Hash: SHA و Integrity](07-hash-functions-sha-and-integrity.md)
