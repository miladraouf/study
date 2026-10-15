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

# ۱۸. JWT، Token و دام‌های رمزنگاری

**هدف یادگیری:** ساختار JWT را بشناسید؛ بین HS256 و RS256/ES256 انتخاب آگاهانه کنید؛ Verification امن (از جمله رد `alg=none` و اعتبارسنجی Claimها) را پیاده کنید؛ و بدانید چه چیزی را هرگز در Payload نگذارید.

**پیش‌نیاز:** [فصل ۸ — HMAC](08-mac-hmac-and-integrity-with-key.md)، [فصل ۱۳ — امضای دیجیتال](13-digital-signatures.md)، آشنایی با HTTPS در [فصل ۱۶](16-tls-how-https-actually-works.md).

**خروجی پایان فصل:** یک چک‌لیست Verification برای Access Token می‌نویسید؛ الگوریتم را در سرور Pin می‌کنید؛ و تفاوت «امضا شده» با «محرمانه» را برای JWT توضیح می‌دهید.

**قبلی:** [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md) | **بعدی:** [فصل ۱۹ — مدیریت کلید و KMS](19-key-management-rotation-kms.md)

---

## ۱۸.۱ JWT چیست؟

JSON Web Token قالبی فشرده برای انتقال Claimها (ادعاها) بین طرف‌هاست. شکل رایج JWS (امضاشده):

```text
base64url(header).base64url(payload).base64url(signature)
```

- **Header:** معمولاً `alg` و `typ`.
- **Payload:** Claimهایی مثل `sub`، `iss`، `aud`، `exp`.
- **Signature / MAC:** اصالت و یکپارچگی دو بخش اول نسبت به کلید.

مهم: Payload پیش‌فرض **رمز نیست**؛ فقط Base64URL است. هر کسی Token را ببیند Claimها را می‌خواند. محرمانگی از TLS و از نذاشتن Secret در Payload می‌آید، نه از خود JWT معمولی.

## ۱۸.۲ HS256 در برابر RS256 / ES256

| الگوریتم | نوع | کلید | سناریوی مناسب |
|----------|-----|------|----------------|
| HS256 | HMAC-SHA256 | یک Shared Secret | یک Issuer و یک Consumer داخلی که هر دو Secret را دارند |
| RS256 | RSA Signature | زوج کلید؛ Verify با Public | Issuer جدا؛ بسیاری Verifier فقط Public Key دارند |
| ES256 | ECDSA P-256 | مشابه RSA ولی با ECC | همان الگوی نامتقارن با کلید کوچکتر |

با HS256 هر سرویسی که بتواند Verify کند، از نظر کلیدی می‌تواند Token هم بسازد. اگر Verifierهای زیادی دارید و نمی‌خواهید همه قدرت صدور داشته باشند، RS256 یا ES256 مناسب‌تر است: فقط Ownerِ Private Key صادر می‌کند.

کلید HMAC باید طولانی و تصادفی باشد (مثلاً ۳۲ بایت از CSPRNG)، نه پسورد کوتاه انسانی.

## ۱۸.۳ هرگز به `alg` داخل Token اعتماد کور نکنید

Header فیلد `alg` را حمل می‌کند. کتابخانه‌های قدیمی یا پیکربندی بد ممکن بود به مهاجم اجازه دهند الگوریتم را عوض کند — از جمله مقدار بدنام `none` (بدون امضا) یا جایگزینی الگوریتم نامتقارن با HMAC به‌شکلی که Verification اشتباه قبول شود.

قواعد دفاعی:

1. **الگوریتم را در سرور Allowlist و Pin کنید** (مثلاً فقط `ES256`)؛ از Token نخوانید که «چه می‌خواهد».
2. `alg=none` را صریحاً رد کنید؛ در تست واحد یک Token بدون امضا بفرستید و انتظار Fail داشته باشید.
3. کتابخانه را به‌روز نگه دارید و از API سطح بالا با `algorithms=[...]` صریح استفاده کنید.
4. برای RSA/EC، هرگز کلید عمومی را به‌عنوان Secretِ HMAC تفسیر نکنید — پیکربندی جدا و تایپ‌شده.

هدف آموزشی این بخش: Verification سخت‌گیرانه، نه ساخت Token جعلی برای حمله.

## ۱۸.۴ Claimهایی که باید Validate شوند

حداقل برای Access Tokenهای امنیتی:

| Claim | کار دفاعی |
|-------|-----------|
| `exp` | انقضا؛ Token تاریخ‌گذشته رد شود |
| `iat` / `nbf` | در صورت استفاده، پنجرهٔ زمانی معقول با Clock Skew کم |
| `iss` | Issuer دقیقاً همان که انتظار دارید |
| `aud` | Audience برای همین API / سرویس |
| `sub` | هویت موضوع؛ با Authorization بعدی |

بدون `aud`، یک Token صادرشده برای سرویس A ممکن است در سرویس B پذیرفته شود اگر فقط Signature را چک کنید. Always bind Token به مخاطب.

Clock Skew: چند ده ثانیه تلرانس گاهی لازم است؛ پنج دقیقه «برای راحتی» پنجرهٔ Replay را بی‌دلیل بزرگ می‌کند.

## ۱۸.۵ کجا Secret نگذارید

Payload JWT را مثل Postcard امضاشده ببینید: خوانا برای حامل. نگذارید:

- رمز عبور، کلید API، شماره کامل کارت، Secretهای بازیابی؛
- دادهٔ شخصی حساس بدون نیاز و بدون لایهٔ محرمانگی جدا؛
- چیزی که افشایش در لاگ Gateway فاجعه است.

اگر واقعاً به محرمانگی Claim نیاز دارید، به JWE (رمزشده) یا نگهداری داده روی سرور و ارسال فقط Reference Id فکر کنید — پیچیدگی بیشتر، دلیل قوی‌تر لازم است.

اندازه: JWT بزرگ در Headerهای HTTP دردسر Operational می‌سازد؛ Claimهای ضروری را نگه دارید.

## ۱۸.۶ Storage و انتقال

- Prefer ارسال روی HTTPS فقط ([فصل ۱۶](16-tls-how-https-actually-works.md)).
- در مرورگر: محل نگهداری (Memory، Cookie با پرچم‌های امن، و غیره) Trade-off XSS/CSRF دارد؛ این فصل رمزنگاری است ولی بدانید Signature جلوی دزدیدن Token از XSS را نمی‌گیرد.
- در لاگ دسترسی، Query String و Crash Report، JWT کامل را ننویسید ([فصل ۲۰](20-secrets-in-applications.md)).

Refresh Token معمولاً عمر بلندتر و حساس‌تر است: ذخیرهٔ امن‌تر، Rotation، و Binding به Client در صورت امکان.

## ۱۸.۷ Rotation کلید امضا

برای RS/ES: کلیدها را با `kid` در Header معرفی کنید؛ JWKS را Publish کنید؛ کلید قدیم را تا اتمام عمر Tokenهای معتبر برای Verify نگه دارید؛ Encrypt/Sign جدید فقط با کلید تازه. جزئیات عمر کلید در [فصل ۱۹](19-key-management-rotation-kms.md).

برای HS256: Rotation Shared Secret بین همهٔ طرف‌ها سخت‌تر است؛ یکی از دلایل ترجیح نامتقارن در اکوسیستم بزرگ.

## ۱۸.۸ JWT جایگزین Session؟

JWT Stateless مزیت Scale دارد ولی:

- Revocation فوری سخت‌تر است (مگر Blocklist کوتاه‌عمر یا عمر خیلی کم Access Token)؛
- اشتباه Verification در همهٔ Nodeها تکرار می‌شود؛
- Claimهای کهنه تا `exp` می‌مانند.

گاهی Hybrid بهتر است: Session سمت سرور، یا Access Token کوتاه + Introspection برای موارد حساس.

## ۱۸.۹ چک‌لیست Verification (کپی برای Code Review)

1. HTTPS فقط.
2. Allowlist الگوریتم؛ رد `none`.
3. کلید از Config/KMS؛ Hardcode نه.
4. بررسی `iss`، `aud`، `exp` (و `nbf` در صورت وجود).
5. `kid` ناشناخته → Fail.
6. خطاها را یکسان و بدون نشت جزئیات به Client عمومی برگردانید.
7. تست منفی: Token دستکاری‌شده، منقضی، `aud` غلط، الگوریتم غیرمجاز.

## ۱۸.۱۰ اشتباهات رایج

- Decode بدون Verify و اعتماد به Payload.
- یک Secret مشترک برای همهٔ محیط‌ها (Dev در Prod).
- عمر چند روزه برای Access Token بدون نیاز.
- گذاشتن نقش‌های حساس فقط در JWT و بدون چک سروری در عمل‌های Critical.
- فرض اینکه «JWT یعنی امن»؛ امنیت = Verify درست + TLS + طراحی Claim + نگهداری کلید.

## ۱۸.۱۱ آزمایش فکری

API شما فقط Signature را با کلید عمومی چک می‌کند و `aud` را نمی‌خواند. Token مربوط به سرویس گزارش‌گیری داخلی عیناً برای API پرداخت پذیرفته می‌شود. کدام کنترل کم بود؟ Audience Validation — نه قدرت الگوریتم.

## ۱۸.۱۲ جمع‌بندی

JWT ابزار انتقال Claim امضاشده است، نه صندوق محرمانه. الگوریتم را روی سرور ثابت کنید، `none` را رد کنید، `iss`/`aud`/`exp` را اجباری کنید، و Secret را از Payload دور نگه دارید. فصل بعد چرخهٔ عمر همان کلیدهای امضا و رمز را منظم می‌کند.

---

**قبلی:** [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md) | **بعدی:** [فصل ۱۹ — مدیریت کلید و KMS](19-key-management-rotation-kms.md)
