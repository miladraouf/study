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

# ۲. CIA، Threat Model و دشمن

**هدف یادگیری:** سه‌گانهٔ CIA را به Asset (دارایی)، Adversary (دشمن) و Trust Boundary (مرز اعتماد) وصل کنید و یک Threat Model سبک برای اپلیکیشن بنویسید.

**پیش‌نیاز:** [فصل ۱ — مدل ذهنی اهداف](01-mental-model-crypto-goals.md).

**خروجی پایان فصل:** برای یک سرویس نمونه، دارایی‌ها، دشمن Passive/Active، مرزهای اعتماد و حداقل سه فرض امنیتی صریح را فهرست می‌کنید.

**قبلی:** [فصل ۱ — مدل ذهنی اهداف](01-mental-model-crypto-goals.md) | **بعدی:** [فصل ۳ — Encoding در برابر Encryption در برابر Hashing](03-encoding-vs-encryption-vs-hashing.md)

---

## ۲.۱ CIA Triad (سه‌گانهٔ محرمانگی، یکپارچگی، دسترس‌پذیری)

در امنیت اطلاعات، **CIA** سه ستون کلاسیک است:

| حرف | معنی | در زبان رمزنگاری |
|-----|------|-------------------|
| **C** — Confidentiality | محرمانگی | Encryption، کنترل دسترسی، حداقل افشا |
| **I** — Integrity | یکپارچگی | Hash/MAC/AEAD/Signature، کنترل تغییر |
| **A** — Availability | دسترس‌پذیری | Redundancy، Rate Limit، طراحی مقاوم — اغلب خارج از Cipher صرف |

رمزنگاری قوی روی C و I تمرکز دارد. Availability را Cipher به‌تنهایی تضمین نمی‌کند: اگر کلید را گم کنید، داده «امن» ولی غیرقابل‌استفاده است؛ اگر سرویس زیر بار بیفتد، Integrity پیام‌های نرسیده بی‌معنی است.

گسترش‌های رایج کنار CIA:

- **Authenticity** — هویت مبدأ (نزدیک به Integrity با کلید/گواهی).
- **Accountability / Audit** — ردپا برای تحقیق.
- **Privacy** — محدود کردن استنتاج و پیوند هویت؛ گاهی فراتر از «رمز کردن فیلد».

برای این دوره: وقتی می‌گویید «امن است»، بگویید کدام حرف CIA و در برابر چه کسی.

## ۲.۲ Asset (دارایی) را نام ببرید

Threat Model بدون Asset شعار است. دارایی‌های معمول در اپ:

1. **دادهٔ کاربر:** PII، شمارهٔ حساب، محتوای پیام.
2. **Secretهای سیستم:** API Key، Private Key، Session Secret، رمز اتصال DB.
3. **منطق کسب‌وکار قابل‌سوءاستفاده:** قیمت، موجودی، نقش Admin، سقف انتقال.
4. **اعتماد کاربران:** اگر Certificate اشتباه یا Token جعلی پذیرفته شود، برند و ایمنی با هم می‌شکنند.
5. **کلیدهای رمزنگاری خودشان:** Key Compromise = شکست همه‌چیز بالای آن کلید.

برای هر Asset بپرسید:

```text
اگر افشا شود چه؟ (Confidentiality)
اگر عوض شود چه؟ (Integrity)
اگر در دسترس نباشد چه؟ (Availability)
```

## ۲.۳ Adversary: Passive در برابر Active

### Passive Adversary (دشمن منفعل)

مشاهده می‌کند: Traffic Capture، خواندن Backup، کپی لاگ. هدفش معمولاً Confidentiality است. Encryption درست‌پیکربندی‌شده مسیر دفاع اصلی است.

### Active Adversary (دشمن فعال)

علاوه بر مشاهده، مداخله می‌کند: تغییر Packet، Replay پیام قدیمی، حذف پیام، جعل هویت (Spoofing)، تزریق داده به Queue یا DB.

دفاع در برابر Active معمولاً به Integrity + Authenticity نیاز دارد (MAC، AEAD، Signature، Sequence/Nonce ضد Replay در پروتکل).

| توانایی | مثال مفهومی | خاصیت لازم |
|---------|-------------|------------|
| Eavesdrop | شنود شبکهٔ Wi-Fi عمومی | Confidentiality |
| Tamper | تغییر بایت در Proxy | Integrity (+ معمولاً Authenticity) |
| Spoof | سرویس جعلی به‌جای API واقعی | Authenticity (مثلاً Certificate) |
| Replay | ارسال مجدد درخواست پرداخت موفق | پروتکل: Nonce، Timestamp، Idempotency |
| Insider | دسترسی خواندن DB | Encryption at Rest، تفکیک نقش، Audit |

این فصل روش حملهٔ عملی آموزش نمی‌دهد؛ فقط برای طراحی دفاع، دشمن را دسته‌بندی می‌کند.

## ۲.۴ Threat Model سبک برای اپلیکیشن

نیازی نیست اول کار STRIDE کامل سازمانی بنویسید. برای تیم کوچک، یک صفحه کافی است:

### گام ۱ — نمودار اعتماد

جعبه بکشید: Browser، App Server، DB، Object Storage، Payment Provider، Admin Panel. فلش‌ها کانال‌اند.

### گام ۲ — Trust Boundary (مرز اعتماد)

جایی که داده از «منطقهٔ قابل‌اعتماد» به «غیرقابل‌اعتماد» می‌رود (یا برعکس):

- اینترنت ↔ Edge / Load Balancer؛
- App ↔ Database؛
- App ↔ Third-party API؛
- Container ↔ Host / Orchestrator؛
- Developer Laptop ↔ Production Secret.

هر بار که داده از مرز رد می‌شود، بپرسید: آیا Encryption، Authentication، و Validation لازم است؟

### گام ۳ — فرض‌ها را بنویسید (Assumptions)

فرض‌های صریح بهتر از امنیت مبهم‌اند:

- «فرض می‌کنیم VPC داخلی در برابر Attacker اینترنتی جداست، ولی در برابر Insider ادمین Cloud نیست.»
- «فرض می‌کنیم TLS Termination روی Load Balancer درست است و از آنجا تا App هنوز داخل شبکهٔ کنترل‌شده است.»
- «فرض می‌کنیم کتابخانهٔ crypto زبان، به‌روز و استاندارد است؛ Cipher خودمان نمی‌نویسیم.»

فرض غلط = حفرهٔ طراحی. فرض را در Review عوض کنید، نه در Incident.

### گام ۴ — برای هر فلش، تهدید و کنترل

```text
Browser → API:
  تهدید: شنود، جعل Server، دستکاری Request
  کنترل: HTTPS اجباری، Certificate معتبر، Validation ورودی، Session/Token درست

API → DB:
  تهدید: نشت Connection String، خواندن جدول توسط Insider، SQL Injection (لایهٔ اپ)
  کنترل: Secret در Vault/KMS، حداقل Privilege، Encryption ستون‌های حساس در صورت نیاز
```

## ۲.۵ مرز اعتماد و جای کلید

کلید رمزنگاری فقط به اندازهٔ ضعیف‌ترین جایی که ذخیره یا استفاده می‌شود امن است.

- اگر کلید در Repository است، دشمن «اینترنتی» نیست؛ هر کسی با دسترسی Repo است.
- اگر Decrypt در App Server انجام می‌شود، حافظهٔ Process و لاگ Debug هم Trust Boundaryاند.
- اگر فقط می‌خواهید «در Transit امن باشد»، TLS ممکن است کافی باشد و Application Encryption پیچیدگی اضافه کند — یا برعکس، اگر Backup و Snapshot تهدیدند، Encryption at Rest معنی دارد.

Threat Model به شما می‌گوید **کجا** Cipher لازم است، نه فقط **کدام** Cipher.

## ۲.۶ مثال یک صفحه‌ای: سرویس یادداشت رمزشده

**دارایی:** متن یادداشت کاربر، کلیدهای رمزگشایی، Session.

**دشمن‌ها:**

- Passive روی شبکهٔ عمومی؛
- Active روی شبکه (Tamper)؛
- کسی با Dump دیتابیس (بدون کلید)؛
- کاربر بدخواه که یادداشت دیگران را می‌خواهد (IDOR — بیشتر کنترل دسترسی تا Cipher).

**مرزها:** Browser↔API، API↔DB، API↔KMS.

**تصمیم نمونه:**

- TLS برای Transit؛
- Encryption یادداشت با کلید برگرفته از KMS یا کلید به‌ازای کاربر؛
- AEAD تا دستکاری Ciphertext در DB تشخیص داده شود؛
- Authorization جدا از Encryption (رمز بودن محتوا، دسترسی دیگران را خودکار نمی‌بندد).

## ۲.۷ اشتباهات رایج Threat Modeling

1. **تهدید را «هکر» کلی گذاشتن** — بدون Passive/Active و بدون Asset.
2. **فقط شبکه را دیدن** — Disk، لاگ، CI، Backup، پشتیبانی را فراموش کردن.
3. **فرض اعتماد کامل به همهٔ سرویس‌های داخلی** — Lateral Movement واقعیت دارد.
4. **جایگزین کردن Threat Model با Compliance Checklist** — چک‌لیست مفید است ولی جایگزین فکر کردن به دشمن نیست.
5. **نادیده گرفتن Availability** — قفل کردن همهٔ کلیدها در یک HSM بدون طرح Recovery.

## ۲.۸ مرز این فصل

اینجا Exploit و روش نفوذ نمی‌آموزید. هدف، زبان مشترک برای انتخاب Primitive در فصل‌های بعد است. Encoding در برابر Encryption در [فصل ۳](03-encoding-vs-encryption-vs-hashing.md)؛ مدیریت کلید عمیق در [فصل ۱۹](19-key-management-rotation-kms.md).

---

**جمع‌بندی:** CIA را به Asset بچسبانید. دشمن Passive و Active را جدا کنید. Trust Boundary و فرض‌ها را بنویسید. رمزنگاری یکی از کنترل‌هاست، نه کل مدل تهدید.

### چک‌لیست خودآزمایی

- [ ] سه Asset برای اپ فعلی‌تان نام برده‌اید.
- [ ] حداقل یک تهدید Passive و یک Active نوشته‌اید.
- [ ] دو Trust Boundary روی نمودار شما مشخص است.
- [ ] یک فرض امنیتی صریح (و قابل‌رد) دارید.
- [ ] می‌دانید Availability بخشی از CIA است ولی با Encrypt Alone حل نمی‌شود.

**قبلی:** [فصل ۱ — مدل ذهنی اهداف](01-mental-model-crypto-goals.md) | **بعدی:** [فصل ۳ — Encoding در برابر Encryption در برابر Hashing](03-encoding-vs-encryption-vs-hashing.md)
