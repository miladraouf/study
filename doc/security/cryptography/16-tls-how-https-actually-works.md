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

# ۱۶. TLS: HTTPS واقعاً چگونه کار می‌کند

**هدف یادگیری:** بفهمید Transport Layer Security چه خواصی می‌دهد؛ Handshake را در سطح مفهومی دنبال کنید؛ نقش Certificate و Cipher Suite مدرن را بدانید؛ و Misconfigurationهای رایج (مخصوصاً Skip Verify) را تشخیص دهید.

**پیش‌نیاز:** [فصل ۱۱ — تبادل کلید](11-key-exchange-diffie-hellman.md)، [فصل ۱۵ — PKI و Certificate](15-pki-certificates-and-trust-chains.md).

**خروجی پایان فصل:** می‌توانید بگویید HTTPS چه چیزی را تضمین می‌کند و چه چیزی را نه؛ یک چک‌لیست پیکربندی دفاعی برای سرویس خودتان بنویسید؛ و بدانید چرا `verify=False` در Production خط قرمز است.

**قبلی:** [فصل ۱۵ — PKI و Certificate](15-pki-certificates-and-trust-chains.md) | **بعدی:** [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md)

---

## ۱۶.۱ HTTPS چیست؟

HTTPS یعنی HTTP روی TLS (و پیش‌تر SSL؛ امروز عملاً فقط TLS). قفل مرورگر به‌معنی «رمز شده» است، نه «سایت بی‌خطر تجاری». TLS برای کانال این‌ها را هدف می‌گیرد:

| خاصیت | معنی برای برنامه‌نویس |
|-------|------------------------|
| Confidentiality (محرمانگی) | شنودگر شبکه Body و Headerهای محافظت‌شده را به‌صورت Cleartext نمی‌بیند |
| Integrity (یکپارچگی) | دستکاری بایت‌های رکورد باید تشخیص داده شود |
| Authentication (اصالت) سرور | معمولاً با Certificate سرور؛ شما به Host درست وصل شده‌اید |
| (اختیاری) اصالت Client | با Client Certificate در mTLS |

TLS جایگزین Login، Authorization، یا امن بودن منطق کسب‌وکار نیست. فقط لایهٔ حمل را درست می‌کند.

## ۱۶.۲ مدل تهدید کانال

بدون TLS، در مسیر Wi-Fi عمومی، Proxy سازمانی، یا ISP می‌توان Contents را خواند یا تغییر داد. با TLS درست‌پیکربندی‌شده، هدف این است که حتی اگر Packetها دیده شوند، Plaintext و پیام دستکاری‌شده مفید در دسترس مهاجم شبکه نباشد — به‌شرطی که Client واقعاً هویت سرور را Validate کند.

این فصل برای کسی است که TLS را **پیکربندی و Validate** می‌کند. تمرکز روی برقراری درست اعتماد است، نه سناریوهای حمله یا دور زدن حفاظت.

## ۱۶.۳ Handshake در سطح مفهومی (بدون جزئیات حمله‌ای)

ایدهٔ Handshake (دست‌دهی) در TLS مدرن (۱.۲ و ۱.۳) تقریباً این است:

```text
1) Client و Server روی نسخه و قابلیت‌ها توافق می‌کنند
2) سرور هویت خود را با Certificate زنجیره‌دار ارائه می‌دهد
3) Client زنجیره و نام میزبان را Validate می‌کند
4) با Key Exchange (مثل ECDHE) کلیدهای نشست توافق می‌شود
5) از این به بعد رکوردها با کلیدهای نشست و AEAD رمز و Authentic می‌شوند
```

نکات مفهومی مهم برای Developer:

- **Forward Secrecy:** با ephemeral DH/ECDHE، لو رفتن Private Key بلندمدت سرور در آینده لزوماً همهٔ نشست‌های گذشته را باز نمی‌کند (اگر آن نشست‌ها درست برقرار شده باشند).
- **Session Keys** کوتاه‌عمرند و از Key Exchange به‌دست می‌آیند؛ جدا از کلید امضای Certificate.
- در TLS 1.3 بسیاری از الگوریتم‌های قدیمی حذف شده‌اند و Handshake جمع‌وجورتر است.

نیازی نیست State Machine را از بر کنید؛ باید بدانید شکست Validation یعنی «کانال را امن فرض نکن».

## ۱۶.۴ نقش Certificate داخل TLS

همان‌طور که در [فصل ۱۵](15-pki-certificates-and-trust-chains.md) دیدید، Client باید:

1. Chain را تا Trust Anchor بسازد و امضاها را چک کند؛
2. Validity زمانی را چک کند؛
3. Hostname / SAN را با نامی که کاربر درخواست کرده تطبیق دهد؛
4. در صورت سیاست، وضعیت Revocation را در نظر بگیرد.

اگر هر کدام رد شود، اتصال نباید به‌عنوان HTTPS معتبر ادامه یابد. کتابخانه‌های استاندارد این کار را می‌کنند — مگر شما خاموششان کنید.

## ۱۶.۵ Cipher Suite مدرن

Cipher Suite (مجموعهٔ رمز) ترکیب توافق‌شده برای Key Exchange، Authentication، Encryption و MAC/AEAD است. در عمل امروز:

- **ترجیح:** TLS 1.3 با AEADهایی مثل AES-GCM یا ChaCha20-Poly1305 (جزئیات AEAD در [فصل ۱۷](17-aead-authenticated-encryption.md)).
- **TLS 1.2:** فقط Suiteهای با ECDHE + AEAD؛ از RC4، 3DES، CBC قدیمیِ مشکل‌دار، و Export Cipherها دوری کنید.
- **غیرفعال کنید:** SSL 3.0، TLS 1.0 و ۱.۱ در سرویس‌های جدید.

پیکربندی را از «لیست طولانی الگوریتم برای سازگاری حداکثری» به «مجموعه‌ای کوچک و مدرن» نزدیک کنید؛ سازگاری با Clientهای مرده را آگاهانه و موقت نگه دارید.

نمونهٔ ذهنی (نه کپی کور از یک سرور خاص):

```text
حداقل نسخه: TLS 1.2 (بهتر: 1.3)
ترجیح: AEAD + ECDHE
رد: NULL ciphers، RC4، export، anonymous DH
```

## ۱۶.۶ HSTS (یادآوری کوتاه)

HTTP Strict Transport Security به مرورگر می‌گوید برای این دامنه فقط HTTPS بیاید و Upgrade ناامن را نپذیرد. HSTS:

- جلوی برخی سناریوهای Downgrade به HTTP روی مرورگرهای سازگار را می‌گیرد؛
- باید با احتیاط برای دامنه و زیردامنه‌ها (`includeSubDomains`) و Preload فکر شود؛
- جایگزین Certificate معتبر یا پیکربندی درست سرور نیست.

برای APIهای خالصِ بدون مرورگر، HSTS کمتر دیده می‌شود؛ برای وب‌اپلیکیشن عمومی، بخشی از Hygiene مدرن است.

## ۱۶.۷ mTLS در یک جمله

گاهی سرور علاوه بر Certificate خودش، از Client هم Certificate می‌خواهد (Mutual TLS). برای سرویس‌به‌سرویس داخل سازمان یا Zero Trust مفید است. باز هم: Validation زنجیره و هویت Client را جدی بگیرید؛ داشتن «یک Cert» به‌تنهایی مدل دسترسی نیست — باید به هویت و Policy وصل شود.

## ۱۶.۸ Misconfigurationهای رایج (دفاعی)

### ۱) Skip Verify / InsecureSkipVerify / verify=False

خطرناک‌ترین خط برای برنامه‌نویس. معنی عملی: «Certificate هر کسی را بپذیر». در این حالت خاصیت اصالت سرور از بین می‌رود و کانال در برابر Impersonation آسیب‌پذیر می‌شود. موارد قابل قبول بسیار محدودند: آزمایش یک‌بارمصرف محلی با آگاهی کامل، نه مسیر پیش‌فرض SDK.

جایگزین درست در Lab: افزودن CA خصوصی به Trust Store، یا Pinning همان Cert آزمایشی — نه خاموش کردن Verify.

### ۲) Certificate به نام اشتباه

Cert برای `example.com` است ولی سرویس روی `api.example.com` گوش می‌دهد و SAN ندارد. کاربران خطا می‌بینند؛ عجله برای Skip Verify شروع می‌شود. راه درست: SAN درست یا Cert جدا.

### ۳) زنجیره ناقص

مرورگر گاهی Intermediate را Cache دارد و «کار می‌کند»؛ Clientهای دیگر نه. همیشه Chain کامل سرو کنید.

### ۴) نسخه و Cipher ضعیف برای «سازگاری»

باز گذاشتن TLS قدیمی فقط یک Client حسابداری ۲۰۰۹ را زنده نگه می‌دارد و سطح حمله را برای همه بالا می‌برد. سازگاری را اندازه‌گیری و زمان‌بندی کنید.

### ۵) مخلوط HTTP و HTTPS (Mixed Content)

صفحه HTTPS که Script یا API را روی HTTP می‌آورد، مدل تهدید را سوراخ می‌کند. برای وب، همهٔ منابع حساس را HTTPS کنید.

### ۶) Termination بدون فکر

TLS را روی Load Balancer تمام می‌کنید و تا اپ Backward را Cleartext می‌فرستید. در شبکهٔ داخلیِ کاملاً کنترل‌شده گاهی پذیرفته است؛ در Shared Network یا Cloud بدون رمزنگام مسیر، باید TLS یا معادل محافظت‌شده تا Backend ادامه یابد. تصمیم را صریح در Threat Model بنویسید.

## ۱۶.۹ چه چیزی را TLS تضمین نمی‌کند؟

- امن بودن Endpointهای Application و Injectionها؛
- اینکه JWT یا Session درست Validate شده ([فصل ۱۸](18-jwt-tokens-and-crypto-pitfalls.md))؛
- اینکه Secret در لاگ نرفته ([فصل ۲۰](20-secrets-in-applications.md))؛
- Phishing روی دامنهٔ شبیه (`examp1e.com`)؛
- بدافزار روی دستگاه Client.

## ۱۶.۱۰ چک‌لیست پیکربندی برای Developer

1. حداقل TLS 1.2؛ ترجیح ۱.۳.
2. فقط Cipher/AEAD مدرن؛ Suiteهای NULL و میراثی خاموش.
3. Certificate معتبر با SAN درست و Chain کامل.
4. Monitoring انقضا.
5. در کد Client: Verification پیش‌فرض روشن؛ هر Bypass با Ticket و تاریخ انقضا.
6. HSTS برای سایت‌های وب عمومی (با برنامه‌ریزی).
7. Redirect HTTP→HTTPS روی Edge.
8. مستند کردن اینکه TLS کجا Terminate می‌شود و مسیر بعد از آن چیست.

## ۱۶.۱۱ آزمایش فکری

فرض کنید Microservice شما به `https://payments.internal` می‌رود و در Staging کسی `verify=False` گذاشته چون Cert داخلی Self-Signed بود. شش ماه بعد همان Image به Production می‌رود. کدام خاصیت TLS از دست رفته؟ فقط محرمانگی در برابر شنود منفعل، یا اصالت سرور هم؟ پاسخ: اصالت عملاً تهی شده؛ محرمانگی نسبت به Impersonator هم بی‌معنی است.

راه درست از روز اول: Internal CA در Trust Store کانتینر/VM.

## ۱۶.۱۲ جمع‌بندی

TLS کانال محرمانه، یکپارچه و (معمولاً) اصالت‌سنجی‌شده به سرور می‌دهد — اگر Validation را خاموش نکنید و نسخه/Cipher مدرن بخواهید. Certificate همان Binding هویت است که در فصل ۱۵ خواندید؛ AEAD همان موتور رمز رکورد است که در فصل بعد عمیق می‌شود.

---

**قبلی:** [فصل ۱۵ — PKI و Certificate](15-pki-certificates-and-trust-chains.md) | **بعدی:** [فصل ۱۷ — AEAD](17-aead-authenticated-encryption.md)
