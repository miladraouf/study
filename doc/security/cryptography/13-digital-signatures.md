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

# ۱۳. امضای دیجیتال

**هدف یادگیری:** Digital Signature را از Encryption جدا کنید، جریان Sign / Verify را مسلط شوید، Detached Signature و پیش‌نمایش Certificate را ببینید، و حد و مرز «امضا چه چیزی را ثابت نمی‌کند» را بدانید.

**پیش‌نیاز:** [فصل ۱۰ — RSA](10-asymmetric-rsa-and-key-pairs.md) و [فصل ۱۲ — ECC](12-elliptic-curves-ecc-practical.md)؛ مقایسه با MAC در [فصل ۸](08-mac-hmac-and-integrity-with-key.md).

**خروجی پایان فصل:** برای یک Artifact (فایل، Payload، Release) می‌گویید چه کسی Sign می‌کند، چه کسی Verify می‌کند، آیا Detached مناسب است، و امضا چه ادعایی دربارهٔ زمان، هویت انسانی، یا محرمانگی ندارد.

**قبلی:** [فصل ۱۲ — ECC کاربردی](12-elliptic-curves-ecc-practical.md) | **بعدی:** [فصل ۱۴ — اشتباهات روزمره](14-everyday-crypto-mistakes.md)

---

## ۱۳.۱ Sign در برابر Encrypt

| عملیات | کلید مورد استفاده | هدف |
|--------|-------------------|-----|
| Encrypt برای محرمانگی | Public گیرنده (یا کلید متقارن) | خواندن فقط برای دارندهٔ Private / کلید |
| Sign | **Private** امضاکننده | Integrity + Authenticity + معمولاً Non-repudiation در مدل کلید |

پیام امضاشده می‌تواند کاملاً خوانا (Plaintext) باشد. Signature محرمانگی نمی‌دهد مگر جداگانه رمز کنید.

مقایسه با HMAC: در HMAC هر دو طرف Secret یکسان دارند؛ هر دارندهٔ کلید می‌تواند Tag جعل کند. در Signature فقط دارندهٔ Private می‌تواند امضای معتبر بسازد؛ همه با Public Verify می‌کنند. برای توزیع نرم‌افزار به هزاران کلاینت، Signature مناسب‌تر از Shared HMAC است.

## ۱۳.۲ جریان استاندارد

```text
امضاکننده:
  digest = Hash(message)          # داخل الگوریتم معمولاً توکار است
  signature = Sign(private_key, message یا digest)

Verifier:
  ok = Verify(public_key, message, signature)
  اگر ok نباشد → پیام را نپذیرید
```

الگوریتم‌های رایج کاربردی:

- **RSA-PSS** (و در میراث: PKCS#1 v1.5 Signature)؛
- **ECDSA** روی P-256 (مثلاً JWT با `ES256`)؛
- **Ed25519**.

همیشه از API کامل کتابخانه استفاده کنید؛ «Hash را خودم SHA کنم و عدد را RSA خام کنم» مسیر خطاست.

## ۱۳.۳ Detached Signature (امضای جدا)

گاهی Signature داخل همان فایل نیست؛ فایل جدا می‌آید:

```text
report.pdf
report.pdf.sig      ← Detached
```

مزایا:

- فرمت فایل اصلی عوض نمی‌شود؛
- چند امضا از چند نفر روی یک Artifact؛
- انتشار Signature در کانال جدا از فایل.

هنگام Verify باید دقیقاً همان بایت‌های امضاشده را بدهید: تغییر یک بایت Newline یا تبدیل Encoding باعث شکست درست می‌شود. برای متن، قرارداد Canonicalization (یکسان‌سازی) را مشخص کنید.

## ۱۳.۴ پیش‌نمایش Certificate

Public Key خام روی اینترنت هویت نمی‌دهد؛ هر کسی می‌تواند یک Key Pair بسازد و بگوید «من بانک‌ام». Certificate (گواهی) یک Public Key را به یک Identity (نام دامنه، سازمان، …) با امضای Issuer می‌چسباند.

```text
Certificate ≈
  هویت ادعا شده
  + Public Key
  + اعتبار زمانی
  + Signature از CA (یا Issuer دیگر)
```

مرورگر وقتی به `https://example.com` می‌رود، نه فقط «امضای TLS درست است»، بلکه زنجیرهٔ اعتماد Certificate را هم می‌سنجد. جزئیات کامل: [فصل ۱۵ — PKI](15-pki-certificates-and-trust-chains.md). در این فصل همین را بدانید: **Verify امضا با کلید داخل Certificate، به‌علاوه اعتماد به خود Certificate.**

## ۱۳.۵ امضا چه چیزی را ثابت می‌کند؟

با مدل درست کلید و Verify موفق، معمولاً می‌توان گفت:

1. از زمان امضا، پیام (در محدودهٔ آنچه امضا شده) عوض نشده؛
2. سازنده به Private Key دسترسی داشته؛
3. در بسیاری Threat Modelها، مالک کلید بعداً به‌سختی می‌تواند انکار کند که «کلید من نبود» (Non-repudiation نسبی — در دادگاه به سیاست و کنترل کلید هم وابسته است).

## ۱۳.۶ امضا چه چیزی را ثابت نمی‌کند؟

- **محرمانگی محتوا:** همه می‌توانند پیام امضاشده را بخوانند.
- **هویت انسانی قطعی:** فقط کنترل کلید را نشان می‌دهد؛ اگر کلید دزدیده شود، امضا «معتبر» ولی منتسب به مهاجم است.
- **تازگی به‌تنهایی:** بدون Timestamp / Nonce / شماره‌پیام، Replay ممکن است — امضای یک درخواست قدیمی را دوباره بفرستند.
- **درستی معنای کسب‌وکار:** امضای JSON یعنی بایت‌ها دست نخورده؛ نمی‌گوید مبلغ منطقی است یا کاربر مجاز بوده.
- **اعتماد به کلید درست:** اگر Public اشتباه را در Config بگذارید، Verify در برابر کلید مهاجم «سبز» می‌شود.
- **تمامیت فیلدهای امضانشده:** اگر فقط بعضی فیلدها Sign شوند، مهاجم فیلدهای بیرون از پوشش را عوض می‌کند.

## ۱۳.۷ الگوهای کاربردی درست

- **Release نرم‌افزار:** سازنده با Ed25519/RSA Sign می‌کند؛ نصب‌کننده Public یا Certificate را از کانال امن قبلی دارد.
- **Webhook با جفت‌کلید:** به‌جای HMAC مشترک، سرویس با Private امضا می‌کند (کمتر رایج از HMAC، ولی مفید وقتی Secret مشترک نمی‌خواهید).
- **JWT با الگوریتم نامتقارن (`RS256` / `ES256`):** سرور Sign، کلاینت‌ها یا سرویس‌های دیگر Verify با Public — دام `alg=none` در [فصل ۱۴](14-everyday-crypto-mistakes.md) و [فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md).
- **سند حقوقی الکترونیکی:** علاوه بر کریپتو، به سیاست Timestamp و نگهداری کلید نیاز دارید.

## ۱۳.۸ چک‌لیست Verify دفاعی

- [ ] الگوریتم و منحنی/اندازهٔ مجاز را Whitelist کرده‌ام (نه «هر چه Header گفت»).
- [ ] Public Key از منبع اعتماد (Pin، CA، Config امن) آمده است.
- [ ] پیام کاملاً همان چیزی است که امضا شده (Canonicalization).
- [ ] در صورت نیاز، `exp` / Timestamp / Nonce ضد Replay دارم.
- [ ] شکست Verify را Silent Ignore نمی‌کنم.
- [ ] Private فقط در محیط Sign در دسترس است؛ CI برای Sign از Secret جدا استفاده می‌کند.

## ۱۳.۹ چک‌لیست پایان فصل

- [ ] Sign با Private، Verify با Public؛ با Encrypt قاطی نمی‌کنم.
- [ ] تفاوت Signature و HMAC را برای مخاطب چندگانه می‌دانم.
- [ ] Detached Signature را می‌شناسم و به بایت دقیق حساسم.
- [ ] نقش Certificate را به‌عنوان «هویت + کلید + اعتماد» می‌فهمم.
- [ ] محدودیت‌های امضا (محرمانگی، Replay، سرقت کلید) را بلدم.

## ۱۳.۱۰ آزمایش فکری

یک CDN فایل `app.zip` و `app.zip.sig` را توزیع می‌کند. Verify روی لپ‌تاپ شما موفق است. آیا این ثابت می‌کند فایل روی CDN با MITM عوض نشده، یا فقط ثابت می‌کند فایل فعلی با کلید سازنده جور است؟ اگر کلید Sign در لپ‌تاپ توسعه‌دهنده بدون passphrase بوده و دزدیده شده، Verify کاربران چه چیزی را از دست می‌دهد؟

---

**جمع‌بندی:** امضای دیجیتال اصالت و یکپارچگی را با جفت‌کلید ثابت می‌کند، نه محرمانگی و نه به‌تنهایی هویت انسانی یا تازگی. Certificate پل Trust است. قبل از رفتن به PKI عمیق، دام‌های روزمره را ببندید: [فصل ۱۴](14-everyday-crypto-mistakes.md).
