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

# ۱۵. PKI، Certificate و زنجیرهٔ اعتماد

**هدف یادگیری:** مدل Public Key Infrastructure (زیرساخت کلید عمومی) را بفهمید؛ یک X.509 Certificate (گواهی) را بخوانید؛ بگویید Chain of Trust (زنجیرهٔ اعتماد) چه چیزی را ثابت می‌کند و چه چیزی را ثابت نمی‌کند.

**پیش‌نیاز:** [فصل ۱۰ — رمز نامتقارن](10-asymmetric-rsa-and-key-pairs.md)، [فصل ۱۳ — امضای دیجیتال](13-digital-signatures.md)، و آگاهی از اشتباهات رایج در [فصل ۱۴](14-everyday-crypto-mistakes.md).

**خروجی پایان فصل:** برای یک Certificate می‌توانید Issuer (صادرکننده)، Subject (موضوع)، SAN، Validity (اعتبار زمانی) و مسیر Trust Chain را نام ببرید و تصمیم بگیرید Self-Signed برای Lab مناسب است یا نه.

**قبلی:** [فصل ۱۴ — اشتباهات روزمره](14-everyday-crypto-mistakes.md) | **بعدی:** [فصل ۱۶ — TLS و HTTPS](16-tls-how-https-actually-works.md)

---

## ۱۵.۱ مشکل اعتماد بدون PKI

در [فصل ۱۳](13-digital-signatures.md) دیدید که Digital Signature (امضای دیجیتال) اصالت پیام را نسبت به یک Public Key (کلید عمومی) ثابت می‌کند. سؤال باز این است: **این Public Key مال کیست؟**

اگر مهاجم Public Key خودش را به‌جای کلید `bank.example` به شما بدهد و شما آن را بپذیرید، Signature درست تأیید می‌شود — ولی برای دشمن. PKI دقیقاً برای بستن این شکاف طراحی شده: یک طرف مورد اعتماد (CA) ادعا می‌کند «این کلید متعلق به این هویت است».

مدل ذهنی:

```text
هویت (نام دامنه / سازمان)
  ← ادعا در Certificate
  ← امضا شده توسط CA
  ← CA در Trust Store مرورگر/سیستم‌عامل
```

بدون Trust Anchor (لنگر اعتماد) شناخته‌شده، Certificate فقط یک فایل امضاشدهٔ خودارجاع است.

## ۱۵.۲ X.509 در یک نگاه

استاندارد رایج Certificate روی وب و اکثر سیستم‌های سازمانی، X.509 است. محتویات مهم برای برنامه‌نویس:

| فیلد | معنی عملی |
|------|-----------|
| Subject | هویت ادعا‌شده (در گذشته اغلب CN؛ امروز کمتر کافی است) |
| Issuer | کسی که این Certificate را امضا کرده |
| Public Key | کلید عمومیِ صاحب Certificate |
| Validity | `notBefore` و `notAfter` (شروع و پایان اعتبار) |
| Extensions | SAN، Key Usage، Basic Constraints و … |
| Signature | امضای Issuer روی این داده‌ها |

Certificate **کلید خصوصی را نگه نمی‌دارد**. Private Key (کلید خصوصی) جدا و محرمانه نزد صاحب سرویس می‌ماند. اگر کسی فقط `.crt` یا `.pem` عمومی را به شما داد، هنوز نمی‌تواند به‌جای آن سرویس حرف بزند — مگر Private Key را هم داشته باشد.

## ۱۵.۳ Certificate Authority (مرجع صدور گواهی)

CA (مرجع صدور گواهی) سازمانی است که پس از بررسی هویت (Validation)، Certificate صادر و با کلید خودش امضا می‌کند. انواع رایج Validation:

- **DV (Domain Validation):** کنترل دامنه را اثبات می‌کنید (مثلاً Challenge روی DNS یا HTTP). برای HTTPS عمومی معمولاً کافی است.
- **OV / EV:** بررسی سازمان؛ برای بیشتر اپلیکیشن‌های مدرن تمایز امنیتی عملی کمتری نسبت به DV دارند؛ UX مرورگرها هم EV را برجسته نمی‌کند.

Root CA (ریشه) معمولاً مستقیم برای سایت‌های روزمره صادر نمی‌کند؛ Intermediate CA (میانی) صادر می‌کند و Root در Trust Store سیستم می‌ماند. این جداسازی به Rotation و Revocation کمک می‌کند.

## ۱۵.۴ Chain of Trust (زنجیرهٔ اعتماد)

مسیر اعتماد معمولاً این‌گونه است:

```text
Trust Store
  → Root CA Certificate
    → Intermediate CA Certificate(s)
      → Leaf / End-Entity Certificate (سایت یا سرویس شما)
```

تأیید درست یعنی:

1. امضای هر حلقه با Public Key حلقهٔ بالاتر درست است؛
2. هر Certificate از نظر زمانی هنوز معتبر است؛
3. Basic Constraints و Key Usage اجازهٔ صدور به آن CA را می‌دهند؛
4. Leaf برای هویت مورد انتظار (مثلاً نام میزبان) تطبیق دارد؛
5. مسیر به یک Trust Anchor شناخته‌شده می‌رسد.

اگر فقط Leaf را بفرستید و Intermediate را جا بیندازید، Clientهایی که Intermediate را Cache نکرده‌اند شکست می‌خورند. در Production، Chain کامل (Leaf + Intermediateها) را سرو کنید؛ Root را معمولاً در پاسخ TLS نمی‌گذارند چون Client از قبل دارد.

## ۱۵.۵ SAN و تطبیق نام میزبان

امروز Name Matching روی Subject Alternative Name (SAN) انجام می‌شود، نه فقط Common Name (CN). SAN می‌تواند چند DNS Name یا IP داشته باشد:

```text
DNS:api.example.com
DNS:*.example.com
```

نکته‌های عملی:

- Wildcard معمولاً فقط یک برچسب را پوشش می‌دهد (`*.example.com` برای `a.example.com` است، نه `a.b.example.com`).
- Client باید Hostnameی که به آن وصل شده را با SAN مقایسه کند؛ رد کردن این چک، یکی از خطرناک‌ترین Misconfigurationهاست (جزئیات در [فصل ۱۶](16-tls-how-https-actually-works.md)).
- Certificate «معتبر» بودن به‌تنهایی کافی نیست؛ باید برای **همان** Hostی باشد که کاربر می‌خواست.

## ۱۵.۶ Expiry و چرخهٔ عمر Certificate

هر Certificate تاریخ انقضا دارد. دلایل عملی:

- محدود کردن پنجرهٔ سوءاستفاده اگر Private Key لو برود؛
- اجبار به Rotation سیاست‌ها و الگوریتم‌ها؛
- همسویی با ACME / Let's Encrypt و عمر کوتاه (مثلاً ۹۰ روز).

چک‌لیست عملی قبل از Production:

- Monitoring روی روزهای مانده تا Expiry؛
- Automation برای Renewal (تجدید)، نه یادآوری دستی تقویم؛
- همگام‌سازی ساعت سیستم (NTP)؛ Clock Skew باعث خطای Validity می‌شود؛
- دانستن مسیر Revocation (CRL / OCSP) در محیط‌هایی که سیاست ایجاب می‌کند — با آگاهی از محدودیت‌های عملی آن‌ها.

Certificate منقضی‌شده یعنی Trust شکست خورده؛ «فعلاً ignore کن» در Client یعنی شما عمداً مدل تهدید را خالی کرده‌اید.

## ۱۵.۷ Certificate چه چیزی را ثابت می‌کند؟

برای HTTPS معمولی با DV، تقریباً این ادعا ثابت می‌شود:

> «در لحظهٔ صدور، کنترل‌کنندهٔ این دامنه به این Public Key دسترسی داشت، و زنجیره تا یک CA مورد اعتماد می‌رسد؛ کانال هم با آن کلید برقرار شده.»

ثابت **نمی‌کند**:

- اینکه اپلیکیشن پشت TLS امن یا بدون باگ است؛
- اینکه سازمان «خوب» یا قانونی است (مگر Validation قوی‌تر و زمینهٔ حقوقی جدا)؛
- اینکه محتوای صفحه قابل اعتماد تجاری است؛
- اینکه Backend داخلی شما درست Authenticate شده — آن جداست (mTLS، Token و …).

مدل تهدید را با شعار «چون قفل سبز داریم پس امنیم» قاطی نکنید. TLS و PKI لایهٔ Transport و هویت میزبان‌اند، نه جایگزین AuthZ برنامه.

## ۱۵.۸ Self-Signed: Lab در برابر Production

Self-Signed Certificate یعنی Issuer همان Subject است؛ امضا با کلید خودش. برای:

| محیط | قضاوت |
|------|--------|
| Lab محلی، تست یک‌باره | قابل قبول اگر Trust را صریحاً به همان Cert پین کنید |
| CI داخلی کنترل‌شده | گاهی با Private CA داخلی بهتر از Self-Signed پراکنده |
| Production عمومی | خیر؛ مرورگر و Clientها Trust نمی‌کنند مگر Trust Store را خطرناک دستکاری کنید |
| سرویس‌های داخلی سازمانی | Private CA / Internal PKI معمولاً درست‌تر از Self-Signed دستی روی هر سرویس |

دام رایج: خاموش کردن Verify در کد («چون Self-Signed بود») و جا ماندن همان فلگ در Staging یا Production. قانون ساده: در Lab، Trust Store یا Pinning محدود بسازید؛ Verify را خاموش نکنید مگر در اسکریپت یک‌بارمصرف دور از مسیر اصلی.

## ۱۵.۹ Private CA داخلی (جمع‌بندی کوتاه)

سازمان‌ها اغلب Root داخلی می‌سازند، آن را روی لپ‌تاپ‌ها و سرورها توزیع می‌کنند، و برای سرویس‌های داخلی Leaf صادر می‌کنند. مزیت: کنترل سیاست و نام‌های داخلی. هزینه: محافظت از Root مثل Secret حیاتی، فرآیند صدور، و جلوگیری از نصب Rootهای نامعتبر توسط کاربران.

اگر Internal CA ضعیف مدیریت شود، یک Leaf جعلی برای `gitlab.internal` کل اعتماد سازمان را می‌شکند. جزئیات عملیات کلید در [فصل ۱۹](19-key-management-rotation-kms.md).

## ۱۵.۱۰ چه چیزی را در عمل بررسی کنید

وقتی Certificate یک سرویس را می‌بینید، این سؤال‌ها را بپرسید:

1. Issuer کیست و آیا به Trust Store من می‌رسد؟
2. زنجیره کامل است یا Intermediate کم است؟
3. SAN با Hostname مورد نظر می‌خواند؟
4. هنوز داخل پنجرهٔ Validity است؟
5. الگوریتم امضا و اندازهٔ کلید قدیمی نیست (مثلاً اجتناب از میراث ضعیف؛ انتخاب مدرن در [فصل ۲۱](21-algorithm-selection-cheat-sheet.md))؟
6. Private Key کجا ذخیره شده و چه کسانی دسترسی دارند؟

## ۱۵.۱۱ اشتباهات رایج

- اعتماد به CN و نادیده گرفتن SAN.
- سرو کردن فقط Leaf بدون Intermediate.
- تمدید نکردن و کشف انقضا توسط مشتری در جمعه شب.
- کپی Private Key در چند سرور بدون Inventory.
- استفاده از یک Wildcard غول‌پیکر برای همهٔ محیط‌ها بدون تفکیک Dev/Prod.
- «موقتاً» غیرفعال کردن Validation و فراموشی آن.

## ۱۵.۱۲ جمع‌بندی

PKI یعنی: کلید عمومی + هویت + امضای CA + لنگر اعتماد در Client. Certificate ابزار Binding است، نه جادوی امنیت کامل. برای Lab از Self-Signed یا CA خصوصی با Verify درست استفاده کنید؛ برای Production، Chain معتبر، SAN صحیح، Expiry تحت نظر، و Private Key محافظت‌شده.

در فصل بعد می‌بینید همین Certificate چگونه داخل TLS Handshake برای HTTPS به کار می‌رود.

---

**قبلی:** [فصل ۱۴ — اشتباهات روزمره](14-everyday-crypto-mistakes.md) | **بعدی:** [فصل ۱۶ — TLS و HTTPS](16-tls-how-https-actually-works.md)
