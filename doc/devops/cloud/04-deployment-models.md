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

# ۴. مدل‌های استقرار: Public، Private، Hybrid، Multi-cloud

**هدف یادگیری:** تفاوت «چه کسی Cloud را می‌زبانی می‌کند» را از «چه لایه‌ای اجاره می‌کنید» جدا کنید.

**پیش‌نیاز:** [فصل ۳](03-service-models-iaas-paas-saas.md)

**خروجی پایان فصل:** برای سازمان فرضی بگویید Public، Private، Hybrid یا Multi-cloud کدام منطقی است و چرا.

---

## ۴.۱ دو محور جدا

مردم این دو را قاطی می‌کنند:

1. **Service Model:** IaaS / PaaS / SaaS (فصل ۳)
2. **Deployment Model:** Public / Private / Hybrid / Multi-cloud (همین فصل)

می‌توانید IaaS را روی Public Cloud بگیرید، یا یک Private Cloud داخل سازمان بسازید که API شبیه Cloud داشته باشد.

## ۴.۲ Public Cloud

زیرساخت متعلق به Provider است و بین مشتری‌های زیاد به‌صورت منطقی ایزوله می‌شود (Multi-Tenant).

مزایا: مقیاس عظیم، نوآوری سریع سرویس‌ها، ورود آسان.  
معایب: وابستگی، نگرانی حاکمیت داده، صورتحساب متغیر، محدودیت‌های Compliance در بعضی صنایع.

مثال: AWS، Microsoft Azure، Google Cloud، و Providerهای منطقه‌ای.

## ۴.۳ Private Cloud

زیرساخت اختصاصی یک سازمان — در Data Center خودش یا Host اختصاصی — با قابلیت‌های Cloud-like مثل Portal، API، Self-Service.

مزایا: کنترل بیشتر روی داده و شبکه.  
معایب: هزینه و پیچیدگی ساخت/نگهداشت؛ Elasticity واقعی Public را معمولاً ندارد مگر بودجهٔ خیلی بزرگ.

نکته: داشتن VMware در یک اتاق سرور، به‌تنهایی «Private Cloud بالغ» نیست؛ Self-Service، اندازه‌گیری مصرف و Automation هم لازم است.

## ۴.۴ Hybrid Cloud

ترکیب On-Prem/Private با Public؛ کارها و داده‌ها بین آن‌ها جابه‌جا یا یکپارچه می‌شوند.

سناریوهای رایج:

- دادهٔ حساس On-Prem؛ Front وب روی Public؛
- Burst: ظرفیت اضافه فقط در پیک روی Cloud؛
- Disaster Recovery در Cloud؛
- مهاجرت تدریجی (Strangler) از سیستم قدیمی.

چالش اصلی Hybrid: هویت یکپارچه، شبکهٔ امن، مشاهده‌پذیری یکسان، و تیم‌هایی که هر دو دنیا را بفهمند.

## ۴.۵ Multi-cloud

استفادهٔ هم‌زمان از بیش از یک Public Provider.

دلایل واقعی (نه شعاری):

- بهترین سرویس خاص (مثلاً یک AI API) نزد Provider دیگر است؛
- الزام کسب‌وکار/قرارداد؛
- کاهش ریسک خروج کامل یک Vendor؛
- ادغام شرکت‌ها با Stackهای متفاوت.

هزینهٔ پنهان Multi-cloud:

- دو برابر مهارت، IAM، صورتحساب، مانیتورینگ؛
- کمترین مخرج مشترک معماری؛
- پیچیدگی شبکه و داده بین ابرها.

قانون عملی: **Multi-cloud را به‌خاطر مد نگیرید.** اغلب «یک Cloud اصلی + خروج اضطراری مستند» عاقلانه‌تر از «همه‌چیز روی همه» است.

## ۴.۶ Community و مدل‌های خاص

Community Cloud: زیرساخت مشترک بین چند سازمان با دغدغهٔ مشترک (مثلاً بخش دولتی یک کشور). کمتر در گفتگوی روزمرهٔ استارتاپ‌ها دیده می‌شود، ولی در تعریف‌های کلاسیک هست.

## ۴.۷ ماتریس انتخاب سریع

| نیاز | مدل پیشنهادی |
|------|----------------|
| شروع سریع محصول اینترنتی | Public |
| داده هرگز از ساختمان خارج نشود | Private / On-Prem |
| مهاجرت تدریجی + پیک ترافیک | Hybrid |
| دو سازمان ادغام‌شده با دو Provider | Multi-cloud (اجباریِ عملی) |
| فقط ایمیل و Office | SaaS روی Public؛ بحث Multi-cloud معمولاً بی‌ربط |

## ۴.۸ ارتباط با تصور «غیرمتمرکز»

- Public Cloud توزیع جغرافیایی دارد، ولی حاکمیت سرویس متمرکز است.
- Multi-cloud وابستگی به یک شرکت را کم می‌کند، ولی سیستم شما را «غیرمتمرکزِ پروتکلی» نمی‌کند؛ فقط چند Vendor دارید.
- اگر هدف مقاومت در برابر سانسور/حذف مرکزی است، معماری Cloud معمولی ابزار اصلی آن حوزه نیست.

---

**قبلی:** [۳. مدل‌های سرویس](03-service-models-iaas-paas-saas.md) · **بعدی:** [۵. Region و AZ](05-regions-azs-edge-datacenters.md)
