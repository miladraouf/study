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

# ۲۳. اصول طراحی پروتکل رمزنگاری

**هدف یادگیری:** یاد بگیرید چرا «پروتکل خودساخته» تقریباً همیشه شکست می‌خورد؛ چگونه اهداف امنیتی را صریح بنویسید؛ و چگونه با ترکیب Primitiveهای استاندارد (AEAD، TLS، Signature، KDF) یک طرح دفاعی بسازید — بدون اختراع Cipher یا Handshake جدید.

**پیش‌نیاز:** [فصل ۲ — Threat Model](02-cia-threat-model-and-adversary.md)، [فصل ۱۶ — TLS](16-tls-how-https-actually-works.md)، [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md)، [فصل ۱۹ — Key Management](19-key-management-rotation-kms.md)، [فصل ۲۲ — Side Channel دفاعی](22-side-channels-and-constant-time-basics.md).

**خروجی پایان فصل:** برای یک API یا سرویس داخلی، یک صفحهٔ Design Note می‌نویسید که هدف، تهدید، Primitiveهای استاندارد، Versioning و رفتار Fail Closed را مشخص می‌کند — بدون DIY Crypto Protocol.

**قبلی:** [فصل ۲۲ — Side Channel](22-side-channels-and-constant-time-basics.md) | **بعدی:** [فصل ۲۴ — مقدمهٔ PQC](24-post-quantum-cryptography-intro.md)

---

## ۲۳.۱ قانون اول: پروتکل اختراع نکنید

بیشتر «باگ‌های رمزنگاری» در الگوریتم AES نیستند؛ در **ترکیب اشتباه** هستند: Encrypt بدون Integrity، Nonce تکراری، Handshake بدون Binding هویت، Downgrade به نسخهٔ ضعیف، یا کلید اشتراکی بدون Context.

تاریخچه پر است از طرح‌های به‌ظاهر منطقی که در برابر Active Attacker (مهاجم فعال) می‌شکنند. درس مهندسی:

```text
نیاز امنیتی را بنویسید
  → ببینید آیا TLS / SSH / Signal / Age / JWT+JWKS استاندارد کافی است
  → اگر کافی است، همان را درست پیکربندی کنید
  → اگر کافی نیست، با Cryptographer / Security Engineer طراحی کنید؛ خودتان Cipher و Handshake ننویسید
```

این فصل **اصول طراحی برای اجتناب از DIY** است، نه دستور پخت حمله و نه آموزش شکستن پروتکل‌ها.

## ۲۳.۲ اهداف را صریح بنویسید (قبل از الگوریتم)

قبل از انتخاب AES یا RSA، روی کاغذ جواب دهید:

| سؤال | مثال بد | مثال خوب |
|------|---------|----------|
| چه خاصیتی؟ | «امن باشد» | Confidentiality + Integrity برای Body؛ Authenticity فرستنده |
| در برابر چه کسی؟ | «هکر» | مهاجم روی شبکهٔ عمومی؛ Insider با دسترسی Read به DB |
| تا کی؟ | «همیشه» | دادهٔ PII تا ۷ سال؛ Token تا ۱۵ دقیقه |
| کلید کجاست؟ | «در کانفیگ» | در KMS؛ App فقط Data Key پیچیده می‌بیند |
| شکست یعنی چه؟ | — | درخواست Reject؛ هیچ Plaintext جزئی برنگردد |

اگر هدف Non-repudiation (عدم انکار) است، فقط HMAC کافی نیست — به Digital Signature و مدیریت کلید خصوصی نیاز دارید. اگر فقط Integrity در کانال TLS دارید، لایهٔ اپلیکیشن ممکن است به Signature جدا نیاز نداشته باشد. ابهام اینجا هزینهٔ بعدی می‌سازد.

## ۲۳.۳ ترکیب استاندارد به‌جای اختراع

الگوی سالم برای بیشتر سیستم‌های سازمانی:

1. **کانال:** TLS 1.2+ (ترجیحاً 1.3) با Cipher Suite مدرن؛ Certificate Validation کامل ([فصل ۱۶](16-tls-how-https-actually-works.md)).
2. **داده در Rest:** AEAD (مثلاً AES-256-GCM) با کلید از KMS/HSM ([فصل ۱۷](17-aead-authenticated-encryption.md)، [۱۹](19-key-management-rotation-kms.md)).
3. **رمز عبور:** Argon2id / bcrypt — نه SHA روی Password ([فصل ۹](09-password-hashing-bcrypt-argon2.md)).
4. **Token هویت:** JWT با الگوریتم محدود (مثلاً RS256/ES256)، `alg=none` ممنوع، کلید از JWKS ([فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md)).
5. **Webhook / Callback:** HMAC-SHA256 روی Body خام + Timestamp + Constant-Time Compare ([فصل ۲۲](22-side-channels-and-constant-time-basics.md)).

هر جا وسوسه شدید «یک لایهٔ Encrypt خودمان روی TCP خام» بسازید، اول بپرسید: چرا TLS کافی نیست؟ معمولاً هست.

### Anti-Patternهای کلاسیک (فقط برای اجتناب)

| Anti-Pattern | چرا رد می‌شود |
|--------------|----------------|
| AES-CBC + HMAC «خودمان چیدیم» بدون ترتیب استاندارد | ترتیب Encrypt-then-MAC و مدیریت IV آسان اشتباه می‌شود؛ AEAD آماده بگیرید |
| «با Base64 و یک Shared Secret بفرست» | Encoding ≠ Encryption |
| Rolling your own Challenge–Response | Binding Session، Replay، و Downgrade را فراموش می‌کنید |
| پشتیبانی همزمان از «نسخهٔ ضعیف برای سازگاری» بدون Policy | Downgrade Attack ممکن می‌شود |

جزئیات Exploitation عمداً اینجا نیست؛ کافی است بدانید این الگوها در Review باید رد شوند.

## ۲۳.۴ Versioning (نسخه‌بندی) و Agility

هر پیام یا رکورد رمزشده باید **نسخهٔ طرح** داشته باشد:

```text
version || key_id || nonce || ciphertext
```

فایده:

- Rotation کلید بدون شکستن دادهٔ قدیم (`key_id`)؛
- مهاجرت الگوریتم (مثلاً از یک AEAD به دیگری) با خواندن `version`؛
- Rollback کنترل‌شده وقتی Decrypt نسخهٔ N+1 هنوز همه‌جا Deploy نشده.

بدون Version، روز مهاجرت یا Incident مجبور می‌شوید همهٔ داده را یک‌جا باز و دوباره ببندید — یا بدتر، دو فرمت را با Heuristic حدس بزنید.

## ۲۳.۵ Downgrade Resistance (مقاومت در برابر تنزل)

Downgrade یعنی مهاجم یا باگ پیکربندی، طرفین را به حالت ضعیف‌تر هل دهد: TLS قدیمی، Cipher ضعیف، یا «حالت سازگاری» بدون Authentication.

اصول دفاعی:

1. **لیست مجاز سخت‌گیرانه** — نه «هر چه Client پیشنهاد داد»؛
2. **حذف الگوریتم‌های منسوخ از Config** (RC4، 3DES، TLS 1.0 در لبهٔ اینترنت مدرن)؛
3. **Negotiation را Authenticate کنید** — در TLS این کار داخل پروتکل استاندارد است؛ در طرح خودساخته معمولاً فراموش می‌شود؛
4. **Feature Flag موقت** برای سازگاری را با تاریخ انقضا و متریک Monitor کنید؛ Flag ابدی = حفرهٔ دائمی.

برای JWT: اجازه ندهید Header، الگوریتم را آزادانه عوض کند؛ الگوریتم را در Server ثابت کنید یا از Allow-list کوتاه.

## ۲۳.۶ Fail Closed (در شکست، در را ببندید)

Fail Open یعنی اگر Crypto یا Config خراب شد، سیستم «برای در دسترس ماندن» بدون بررسی ادامه دهد. نمونه‌ها:

- اگر JWKS در دسترس نبود، Token را بدون Verify بپذیر؛
- اگر Decrypt شکست خورد، Ciphertext خام را به Downstream بده؛
- اگر Certificate Expire شد، Validation را خاموش کن تا «سایت بالا بماند».

مسیر درست: **Deny by default**. Availability را با Redundancy و Cache کوتاه‌مدت کلید عمومی حل کنید، نه با خاموش کردن امنیت.

```text
Verify / Decrypt شکست → 401/403 یا خطأ دامنه
  → لاگ داخلی با دلیل دقیق
  → به Client پیام کلی
  → هرگز Plaintext ناقص یا «بهترین تلاش» برنگردان
```

## ۲۳.۷ Context Binding و Key Separation

کلید باید به **هدف** Bind شود:

- کلید Encrypt فایل ≠ کلید HMAC وب‌هوک ≠ کلید امضای JWT؛
- در AAD (Associated Authenticated Data) یا در KDF Info/Context، شناسهٔ Tenant، نوع شیء، و نسخه را بگنجانید تا Ciphertext جابه‌جا نشود؛
- از یک Master Secret برای همهٔ محیط‌ها (Dev/Prod) استفاده نکنید.

مثال ذهنی KDF:

```text
data_key = KDF(master, info="tenant:42|purpose:pii-field|v1")
```

جزئیات KDF در مدیریت کلید ([فصل ۱۹](19-key-management-rotation-kms.md)).

## ۲۳.۸ Threat Model یک‌صفحه‌ای برای پروتکل اپلیکیشن

قالب کوتاه قبل از پیاده‌سازی:

```text
دارایی: ...
دشمن: (شبکه / Insider خواندن DB / مهاجم با Token دزدیده‌شده)
فرض اعتماد: (TLS termination کجاست؟ KMS در کدام حساب Cloud؟)
ترکیب استاندارد: (TLS + AES-GCM + Argon2 + RS256)
نسخه و Key ID: ...
Fail Closed: بله / خیر (باید بله)
خارج از دامنه: (مثلاً حفاظت در برابر اپراتور با دسترسی Root روی Host — نیاز به HSM؟)
```

اگر «خارج از دامنه» را ننویسید، بعداً کسی انتظار معجزه از JWT دارد در حالی که کلید روی همان دیسک لاگ شده است.

## ۲۳.۹ چه وقت طراحی سفارشی مجاز است؟

تقریباً هیچ‌وقت در تیم محصول معمولی. استثناهای نادر:

- محدودیت شدید Embedded بدون TLS Stack — باز هم از پروفایل‌های استاندارد (مثلاً OSCORE، Noise Framework با پیاده‌سازی Audited) استفاده کنید؛
- نیاز Compliance خاص که کتابخانهٔ تأییدشده می‌طلبد؛
- تحقیق دانشگاهی با Peer Review — نه میان‌بر Production.

در همهٔ این حالات: Review امنیتی مستقل، Test بردارهای شکست شناخته‌شده، و مستند Versioning الزامی است. این مجموعه جای «طراحی Handshake از صفر برای Production» نیست.

## ۲۳.۱۰ چک‌لیست Design Review

1. اهداف CIA به‌صورت جدا نوشته شده‌اند؟
2. آیا TLS/استاندارد موجود کافی است و رد شدن آن مستند است؟
3. فقط Primitive استاندارد و AEAD؟
4. `version` و `key_id` روی پیام/رکورد؟
5. Allow-list الگوریتم؛ بدون Downgrade خاموش؟
6. Fail Closed روی Verify/Decrypt؟
7. کلیدها از هم جدا و در KMS/HSM؟
8. Constant-Time Compare برای MAC/Token ([۲۲](22-side-channels-and-constant-time-basics.md))؟
9. مسیر مهاجرت و Rollback؟
10. هیچ «حالت سازگاری ناامن» بدون تاریخ حذف؟

## ۲۳.۱۱ جمع‌بندی

پروتکل خوب بیشتر **انتخاب و پیکربندی استاندارد** است تا خلاقیت ریاضی. اهداف را بنویسید، TLS و AEAD را درست بچینید، نسخه و کلید را مدیریت کنید، در شکست در را ببندید، و وسوسهٔ Handshake خودساخته را در Review بکشید. آیندهٔ الگوریتم‌ها (PQC) هم با همین Versioning و Agility قابل مهاجرت است — [فصل ۲۴](24-post-quantum-cryptography-intro.md).

---

**قبلی:** [فصل ۲۲ — Side Channel](22-side-channels-and-constant-time-basics.md) | **بعدی:** [فصل ۲۴ — مقدمهٔ PQC](24-post-quantum-cryptography-intro.md)
