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

# ۲۲. Side Channel و Constant-Time در حد دفاعی

**هدف یادگیری:** بفهمید Side Channel (کانال جانبی) یعنی اطلاعات حساس از «زمان اجرا»، حافظهٔ Cache، یا رفتار خطا نشت می‌کند — نه از شکستن ریاضی Cipher — و بدانید دفاع مهندسی چیست: مقایسه و Verify با APIهای Constant-Time (زمان ثابت) کتابخانه، نه پیاده‌سازی دستی.

**پیش‌نیاز:** [فصل ۸ — MAC/HMAC](08-mac-hmac-and-integrity-with-key.md)، [فصل ۱۴ — اشتباهات روزمره](14-everyday-crypto-mistakes.md)، [فصل ۱۸ — JWT](18-jwt-tokens-and-crypto-pitfalls.md)، [فصل ۲۱ — برگهٔ انتخاب](21-algorithm-selection-cheat-sheet.md).

**خروجی پایان فصل:** برای Auth Token، API Key و MAC Verify تشخیص می‌دهید کجا `==` خطرناک است؛ می‌دانید از کدام تابع کتابخانه استفاده کنید؛ و مرز «آگاهی دفاعی» را از «تحلیل حمله» جدا می‌کنید.

**قبلی:** [فصل ۲۱ — برگهٔ انتخاب الگوریتم](21-algorithm-selection-cheat-sheet.md) | **بعدی:** [فصل ۲۳ — اصول طراحی پروتکل](23-protocol-design-principles.md)

---

## ۲۲.۱ Side Channel چیست؟ (مدل ذهنی)

رمزنگاری کلاسیک فرض می‌کند دشمن فقط Ciphertext (متن رمزی)، Public Key (کلید عمومی) یا Message (پیام) را می‌بیند. در دنیای واقعی، پیاده‌سازی روی CPU اجرا می‌شود و رفتار فیزیکی یا زمانی دارد:

| کانال | چه چیزی نشت می‌کند (مفهومی) | دفاع سطح اپلیکیشن |
|-------|------------------------------|-------------------|
| Timing (زمان‌بندی) | تفاوت مدت اجرای شاخه‌ها یا حلقه‌ها وابسته به Secret | Constant-Time Compare از کتابخانه |
| Cache (حافظهٔ نهان) | الگوی دسترسی به حافظه وابسته به کلید | استفاده از Primitiveهای بررسی‌شده؛ خودتان Cipher ننویسید |
| Error Oracle (پیشگویی خطا) | پیام خطای متفاوت برای «MAC غلط» در برابر «فرمت غلط» | پیام خطای یکسان؛ Fail Closed |
| Length / Size | طول Plaintext از طول Ciphertext یا Padding | AEAD استاندارد؛ Padding خودساخته ننویسید |

این فصل فقط **آگاهی دفاعی** است: وجود نشت زمانی را بپذیرید و از API امن استفاده کنید. هدف آموزش استخراج کلید، Power Analysis (تحلیل توان)، یا مونتاژ حمله نیست.

> قانون طلایی: اگر Secret (راز) با کد خودتان مقایسه می‌شود، تقریباً همیشه اشتباه است مگر اینکه از `constant-time` / `secure_compare` کتابخانهٔ معتبر استفاده کنید.

## ۲۲.۲ چرا `==` روی Secret خطرناک است؟

مقایسهٔ معمولی رشته در بیشتر زبان‌ها Early Exit (خروج زودهنگام) دارد: به محض اولین بایت متفاوت، حلقه تمام می‌شود. اگر مهاجم بتواند زمان پاسخ را با دقت کافی اندازه بگیرد، ممکن است بایت‌به‌بایت حدس بزند — به‌ویژه وقتی مقایسه روی شبکهٔ محلی، همان ماشین، یا با نمونه‌گیری آماری زیاد باشد.

سناریوهای عملی که این دام ظاهر می‌شود:

1. **API Key / Bearer Token** در Header با `secret == expected`؛
2. **HMAC / MAC Tag** که خودتان با حلقه بایت‌به‌بایت چک می‌کنید؛
3. **CSRF Token** یا Session Identifier در لایهٔ میانی؛
4. **Webhook Signature** از درگاه پرداخت که با `hmac_hex == header` مقایسه می‌شود.

مقایسهٔ ناامن (فقط برای نشان دادن دام — استفاده نکنید):

```python
# BAD: short-circuit string compare on secrets
def insecure_equals(a: str, b: str) -> bool:
    return a == b
```

راه درست: تابع Constant-Time کتابخانه که روی طول ثابت کار می‌کند و زمان را به محتوای Secret وابسته نمی‌کند (تا حد ممکن در سطح نرم‌افزار).

```python
# GOOD: use library constant-time compare
import hmac

def secure_token_equals(provided: bytes, expected: bytes) -> bool:
    return hmac.compare_digest(provided, expected)
```

در Java معمولاً از `MessageDigest.isEqual` برای آرایهٔ بایت استفاده می‌شود؛ در Go از `subtle.ConstantTimeCompare`؛ در .NET از `CryptographicOperations.FixedTimeEquals`. نام دقیق را در مستند کتابخانهٔ پلتفرم خودتان پیدا کنید — اصل یکی است.

### دام طول متفاوت

بسیاری از توابع Constant-Time اگر طول دو ورودی فرق کند، فوراً `false` برمی‌گردانند. این خودش یک Timing Signal کوچک است. دفاع عملی:

- قبل از مقایسه، طول را نرمال کنید یا همیشه با یک Digest با طول ثابت مقایسه کنید (مثلاً خروجی HMAC-SHA256 همیشه ۳۲ بایت است)؛
- Token را به‌صورت خام رشتهٔ متغیر با `==` چک نکنید؛ اگر باید، ابتدا Hash/HMAC با کلید سرور بگیرید و Digestها را Constant-Time مقایسه کنید.

## ۲۲.۳ کجا واقعاً مهم است؟

همهٔ مقایسهٔ رشته‌ها نیاز به Constant-Time ندارند. اولویت با جایی است که **حدس تعاملی** روی Secret ممکن است:

| موقعیت | اولویت Constant-Time | توضیح |
|--------|----------------------|--------|
| Verify کردن MAC / HMAC / AEAD Tag | بالا | هستهٔ Integrity؛ کتابخانه معمولاً خودش درست Verify می‌کند — API سطح‌بالا را صدا بزنید |
| مقایسهٔ API Key / Auth Token | بالا | مهاجم می‌تواند هزاران درخواست بفرستد |
| Password Verify | متوسط تا بالا | خود Password را با `==` مقایسه نکنید؛ از `argon2.verify` / `bcrypt.check` استفاده کنید که طراحی‌شده‌اند |
| مقایسهٔ Username یا Role | معمولاً پایین | Secret نیستند؛ نشت Timing اینجا معمولاً هدف حملهٔ کلید نیست |
| لاگ کردن «کدام فیلد Invalid است» | طراحی پیام | حتی بدون Timing، Error Oracle اطلاعات می‌دهد |

قانون عملی: اگر مقدار «باید محرمانه بماند و حدس‌زدنی است»، مقایسه را به کتابخانه بسپارید.

## ۲۲.۴ AEAD و MAC: Verify را خودتان بازنویسی نکنید

در [فصل ۱۷](17-aead-authenticated-encryption.md) دیدید AES-GCM هم Encryption است هم Authentication. وقتی `decrypt` کتابخانه صدا می‌زنید، Tag داخل همان عملیات Verify می‌شود. اگر خودتان Tag را جدا کنید و با حلقه مقایسه کنید، دو خطر دارید:

1. Timing روی Tag؛
2. فراموش کردن Verify و فقط Decrypt کردن (فاجعهٔ امنیتی).

مسیر درست:

```text
کتابخانهٔ AEAD.decrypt(key, nonce, ciphertext, aad)
  → یا Plaintext
  → یا خطای Authentication Failed (یکسان برای همهٔ شکست‌ها)
```

برای HMAC جداگانه:

```text
expected = HMAC(key, message)
provided = از درخواست
constant_time_compare(expected, provided)
```

ترجیح: APIهایی مثل `hmac.compare_digest` یا Verify داخلی کتابخانهٔ JWT/JWS.

## ۲۲.۵ Cache و پیاده‌سازی Cipher

دسترسی به جداول بزرگ وابسته به بایت کلید (مثلاً در پیاده‌سازی‌های قدیمی بعضی الگوریتم‌ها) می‌تواند الگوی Cache ایجاد کند. برای مهندس اپلیکیشن:

- **Cipher را از صفر ننویسید**؛ از OpenSSL، BoringSSL، libsodium، یا `cryptography` / `javax.crypto` استفاده کنید؛
- کتابخانه‌های معروف برای الگوریتم‌های استاندارد، سال‌ها روی Constant-Time و Cache Hardening کار کرده‌اند؛
- اگر نیاز به الگوریتم خاص دارید، فقط از پیاده‌سازی Audited (ممیزی‌شده) استفاده کنید، نه Tutorial وبلاگ.

آگاهی کافی است: شما مسئول مونتاژ حملهٔ Cache نیستید؛ مسئول انتخاب کتابخانهٔ درست هستید.

## ۲۲.۶ Error Handling یکسان (Fail Closed)

حتی بدون اندازه‌گیری نانوثانیه، پیام‌های متفاوت یک Oracle می‌سازند:

| پاسخ بد | چرا خطرناک است |
|---------|----------------|
| «MAC invalid» در برابر «JSON malformed» | مهاجم می‌فهمد کدام لایه شکسته |
| «User not found» در برابر «Wrong password» | Enumeration کاربر (گاهی جدا از Side Channel کلاسیک) |
| Stack Trace با جزئیات Crypto | اطلاعات پیاده‌سازی و مسیر کد |

دفاع:

- به Client یک پیام کلی بدهید: `Unauthorized` یا `Invalid token`؛
- جزئیات را فقط در Log داخلی با Correlation ID بنویسید؛
- در مسیر Auth، همیشه پس از شکست، همان Status Code و تقریباً همان زمان پاسخ را هدف بگیرید (مثلاً با کار ثابت بعد از شکست — بدون افشای شاخه‌بندی دقیق در پاسخ).

## ۲۲.۷ مرز دفاعی این فصل (صریح)

**انجام می‌دهیم:**

- تشخیص کدهایی که Secret را با `==` / `equals` مقایسه می‌کنند؛
- جایگزینی با `compare_digest` / معادل پلتفرم؛
- استفاده از Verify داخلی AEAD/JWT؛
- یکسان‌سازی پیام خطا.

**انجام نمی‌دهیم / آموزش نمی‌دهیم:**

- نحوهٔ اندازه‌گیری Timing برای استخراج کلید؛
- Power Analysis، EM، Fault Injection؛
- اسکریپت حمله به سیستم واقعی یا CTF استخراج Secret؛
- بهینه‌سازی حمله روی شبکه.

اگر در Code Review دیدید کسی «برای تست امنیتی» یک Timing Probe نوشته، آن را خارج از Production و فقط در محیط کنترل‌شده با مجوز نگه دارید — و این مجموعه آن مسیر را پوشش نمی‌دهد.

## ۲۲.۸ چک‌لیست Code Review (دفاعی)

1. آیا هر مقایسهٔ API Key / Token / MAC از Constant-Time API است؟
2. آیا Decrypt AEAD فقط از API سطح‌بالای کتابخانه است؟
3. آیا Password با Argon2/bcrypt Verify می‌شود نه `hash == stored` دستی روی SHA؟
4. آیا پیام خطای Auth برای Client یکنواخت است؟
5. آیا Cipher یا HMAC خودساخته در PR نیست؟
6. آیا وابستگی Crypto به‌روز و از منبع معتبر است؟

## ۲۲.۹ جمع‌بندی

Side Channel یعنی پیاده‌سازی، نه ریاضی الگوریتم، نشت می‌دهد. برای مهندس روزمره، مهم‌ترین کنترل این است: **Secret را با مقایسهٔ معمولی چک نکنید؛ Verify را به کتابخانه بسپارید.** بقیهٔ کانال‌ها (Cache، توان، Fault) دلیل دیگری است که خودتان Primitive ننویسید و به HSM/کتابخانهٔ سخت‌شده تکیه کنید — ادامه در [فصل ۲۶](26-hsm-tpm-and-hardware-roots-of-trust.md).

---

**قبلی:** [فصل ۲۱ — برگهٔ انتخاب الگوریتم](21-algorithm-selection-cheat-sheet.md) | **بعدی:** [فصل ۲۳ — اصول طراحی پروتکل](23-protocol-design-principles.md)
