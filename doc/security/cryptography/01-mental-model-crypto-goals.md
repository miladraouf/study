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

# ۱. مدل ذهنی: محرمانگی، یکپارچگی، اصالت

**هدف یادگیری:** قبل از انتخاب الگوریتم، هدف امنیتی را نام ببرید و بدانید Encryption (رمزگذاری) به‌تنهایی Integrity (یکپارچگی) یا Authenticity (اصالت) نمی‌دهد.

**پیش‌نیاز:** آشنایی مقدماتی با Client/Server و مفهوم «دادهٔ حساس»؛ ریاضیات پیشرفته لازم نیست.

**خروجی پایان فصل:** برای چند سناریوی واقعی می‌گویید کدام‌یک از Confidentiality، Integrity، Authenticity و Non-repudiation لازم است و چرا فقط «رمز کردن» کافی نیست.

**قبلی:** [فهرست](00-README.md) | **بعدی:** [فصل ۲ — CIA، Threat Model و دشمن](02-cia-threat-model-and-adversary.md)

---

## ۱.۱ رمزنگاری ابزار است، هدف نیست

Cryptography (رمزنگاری) مجموعه‌ای از ابزارهای دقیق است برای برآوردن چند هدف محدود. اگر هدف را اشتباه تعریف کنید، قوی‌ترین Cipher هم حس امنیت می‌دهد ولی امنیت نمی‌دهد.

سؤال درست این نیست: «AES بهتر است یا RSA؟»
سؤال درست این است:

> چه چیزی را از چه کسی محافظت می‌کنم، و اگر دشمن موفق شود چه آسیبی می‌زند؟

مدل کوتاه:

```text
هدف امنیتی (Goal)
  → تهدید و توانایی دشمن (Threat / Adversary)
  → Primitive مناسب (Encryption، Hash، MAC، Signature، …)
  → کتابخانهٔ استاندارد + مدیریت کلید
```

بدون این ترتیب، معمولاً Base64 را «رمز» می‌نامند، یا فقط Encrypt می‌کنند و بعد از دستکاری Ciphertext غافلگیر می‌شوند.

## ۱.۲ چهار هدف کلاسیک

### Confidentiality (محرمانگی)

فقط طرف‌های مجاز بتوانند محتوا را بخوانند. Encryption با کلید درست، مسیر رایج رسیدن به این هدف است.

مثال: شمارهٔ کارت در Database، پیام در Transit بین Client و Server.

### Integrity (یکپارچگی)

داده بدون تشخیص تغییر نکرده باشد — حتی اگر محتوا «خوانا» نباشد. Integrity می‌گوید «این بایت‌ها همان‌اند که فرستاده/ذخیره شده‌اند»، نه لزوماً «چه کسی فرستاده».

مثال: فایل به‌روزرسانی نرم‌افزار؛ رکورد تنظیمات که نباید دستکاری شود.

### Authenticity (اصالت)

مبدأ یا هویت طرف مقابل قابل‌اعتماد است: «این پیام واقعاً از Alice است» یا «این Server همان سرویس مورد انتظار است».

مثال: Certificate در TLS؛ امضای دیجیتال روی Release.

### Non-repudiation (عدم انکار)

فرستنده بعداً نتواند انکار کند که پیام را فرستاده (در مدل‌های حقوقی/پروتکلی قوی‌تر، معمولاً با Digital Signature و زیرساخت اعتماد). برای اپلیکیشن روزمره اغلب Authenticity و Audit کافی‌اند؛ Non-repudiation سخت‌تر و وابسته به فرآیند است.

| هدف | سؤال کلیدی | ابزار نمونه (بعداً عمیق می‌شود) |
|-----|------------|----------------------------------|
| Confidentiality | آیا دشمن می‌تواند بخواند؟ | Encryption (مثلاً AES-GCM) |
| Integrity | آیا دشمن می‌تواند عوض کند بدون تشخیص؟ | Hash با کانال امن، یا بهتر: MAC / AEAD |
| Authenticity | آیا مبدأ قابل‌اعتماد است؟ | MAC با کلید مشترک، Signature، Certificate |
| Non-repudiation | آیا فرستنده می‌تواند انکار کند؟ | معمولاً Signature + PKI / فرآیند |

## ۱.۳ Alice، Bob و Eve: مدل سه‌نفره

در متون کلاسیک:

- **Alice** و **Bob** طرف‌های مشروع‌اند که می‌خواهند ارتباط امن داشته باشند.
- **Eve** (از Eavesdropper) معمولاً دشمن Passive است: گوش می‌دهد، کپی می‌گیرد، نمی‌نویسد.
- **Mallory** (از Malicious) دشمن Active است: پیام را تغییر می‌دهد، حذف می‌کند، یا خودش را جای کسی جا می‌زند.

برای برنامه‌نویس، این اسامی استعارهٔ Threat Model هستند:

```text
Alice (اپ شما)  ←—— کانال (شبکه / Disk / Queue) ——→  Bob (کاربر یا سرویس دیگر)
                         ↑
                    Eve / Mallory
```

اگر فقط در برابر Eve طراحی کنید (محرمانگی در برابر شنود)، Mallory ممکن است Ciphertext را عوض کند و سیستم شما بدون Integrity آن را بپذیرد. جزئیات توانایی دشمن در [فصل ۲](02-cia-threat-model-and-adversary.md).

## ۱.۴ Encryption ≠ Integrity

این مهم‌ترین دام مدل ذهنی است.

Encryption محتوا را برای کسی که کلید ندارد ناخوانا می‌کند. اما بسیاری از ساخت‌ها (به‌خصوص Modeهای قدیمی بدون Authentication) تضمین نمی‌کنند که Ciphertext دستکاری‌نشده است. دشمن ممکن است بایت‌ها را تغییر دهد؛ گیرنده با کلید درست Decrypt می‌کند و به دادهٔ خراب یا مخرب می‌رسد — بدون اینکه «رمز شکسته» شده باشد.

نتیجهٔ عملی:

- برای دادهٔ حساس در Transit یا Rest، معمولاً به **Authenticated Encryption** نیاز دارید (مثلاً AES-GCM): محرمانگی + یکپارچگی با هم.
- «فقط Encrypt کردم» برای API Token، Cookie، یا پیام بین سرویس‌ها اغلب ناقص است مگر لایهٔ دیگری Authenticity بدهد (مثل TLS یا MAC جدا).

مدل ذهنی:

```text
Encryption alone  →  «نمی‌خواند» (اگر کلید نباشد)
MAC / Signature   →  «عوض نشده / از کیست»
AEAD (مثلاً GCM)  →  هر دو با هم
```

## ۱.۵ چه وقت کدام خاصیت؟

| سناریو | Confidentiality | Integrity | Authenticity | نکته |
|--------|-----------------|-----------|--------------|------|
| پشتیبان رمزشده روی Disk عمومی | بله | بله (ترجیحاً) | گاهی | بدون Integrity، باج‌افزار می‌تواند Backup را خراب کند |
| Checksum فایل دانلود از سایت رسمی | نه لزوماً | بله | با کانال اعتماد (HTTPS + Signature) | Hash خام روی HTTP ناامن کافی نیست |
| رمز عبور کاربر در DB | بله (ولی با Password Hashing، نه Encrypt ساده) | بله در برابر تعویض | — | فصل‌های ۹ و ۳ |
| لاگ عمومی بدون PII | نه | گاهی | — | رمز کردن همه‌چیز هزینه و پیچیدگی می‌آورد |
| Webhook از شریک تجاری | گاهی | بله | بله (HMAC یا Signature) | باید بدانید درخواست از شریک است |
| قرارداد الکترونیکی / تراکنش مالی حساس | بله | بله | بله | Non-repudiation ممکن است جداگانه لازم باشد |

قانون سرانگشتی: اگر دشمن از تغییر داده سود می‌برد، Integrity (و معمولاً Authenticity) را فراموش نکنید — حتی وقتی محتوا «رمز» شده است.

## ۱.۶ اهداف ترکیبی و لایه‌ها

در سیستم واقعی اهداف روی هم می‌افتند:

1. **TLS** برای کانال: Confidentiality + Integrity + Authenticity سرور (با Certificate) در Transit.
2. **Application-level Encryption** اگر Host یا Backup هم غیرقابل‌اعتماد است (Defense in Depth).
3. **Password Hashing** برای Secretهایی که هرگز نباید Decrypt شوند.
4. **Signature** وقتی باید به Third Party ثابت کنید داده از شماست.

اشتباه رایج: فرض کردن که «HTTPS داریم پس دیتابیس هم امن است». TLS کانال را پوشش می‌دهد، نه Disk و نه Insider با دسترسی DB.

## ۱.۷ آزمایش فکری

سه مورد را برای خودتان بنویسید (جواب نمونه در چک‌لیست):

1. فروشگاه، فیلد `discount_percent` در Cookie سمت Client ذخیره می‌شود.
2. Microservice داخلی، پیام Queue فقط داخل VPC است؛ محتوا شمارهٔ شبا است.
3. توزیع باینری اپ دسکتاپ از CDN.

برای هر کدام: Eve چه می‌خواهد؟ Mallory چه می‌خواهد؟ کدام چهار هدف لازم است؟

## ۱.۸ مرز این فصل

این فصل الگوریتم انتخاب نمی‌کند و Threat Model کامل نمی‌سازد. فقط نقشهٔ اهداف است. در [فصل ۲](02-cia-threat-model-and-adversary.md) CIA و دشمن دقیق‌تر می‌شوند؛ در [فصل ۳](03-encoding-vs-encryption-vs-hashing.md) Encoding را از Encryption جدا می‌کنید؛ AEAD در فصل‌های ۶ و ۱۷ عمیق می‌شود.

---

**جمع‌بندی:** اول Goal را بنویسید. Encryption محرمانگی است نه جادوی همه‌کاره. Integrity و Authenticity اغلب همان‌قدر ضروری‌اند. Alice/Bob/Eve فقط یادآوری‌اند که دشمن را نام ببرید.

### خودآزمایی

1. فرق Integrity و Authenticity را در یک جمله بگویید.
2. چرا Encrypt Alone برای پیام قابل‌دستکاری در شبکه کافی نیست؟
3. برای Cookie تخفیف سمت Client کدام اهداف حیاتی‌اند؟

**پاسخ کوتاه نمونهٔ آزمایش فکری:** (۱) Integrity+Authenticity حیاتی؛ Confidentiality کمتر — کاربر نباید بتواند تخفیف را عوض کند. (۲) Confidentiality برای شبا؛ Integrity در Queue هم مهم است. (۳) Integrity+Authenticity (امضا)؛ Confidentiality باینری معمولاً هدف اصلی نیست.

**قبلی:** [فهرست](00-README.md) | **بعدی:** [فصل ۲ — CIA، Threat Model و دشمن](02-cia-threat-model-and-adversary.md)
