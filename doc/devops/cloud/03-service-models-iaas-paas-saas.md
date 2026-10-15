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

# ۳. مدل‌های سرویس: IaaS، PaaS، SaaS و همسایه‌ها

**هدف یادگیری:** بفهمید با هر مدل سرویس، چه چیزی را خودتان مدیریت می‌کنید و چه چیزی را Provider.

**پیش‌نیاز:** [فصل ۱](01-what-cloud-is-and-is-not.md) و [فصل ۲](02-why-cloud-exists-onprem-vs-cloud.md)

**خروجی پایان فصل:** برای یک نیاز مشخص بگویید IaaS مناسب است، PaaS، SaaS، یا ترکیبی.

---

## ۳.۱ سؤال طلایی: «چه چیزی را می‌خواهم اجاره کنم؟»

مدل‌های سرویس روی یک طیف‌اند: از کنترل زیاد + مسئولیت زیاد تا راحتی زیاد + کنترل کمتر.

```text
کنترل بیشتر ←————————————————→ راحتی بیشتر
IaaS                 PaaS              SaaS
(VM/شبکه)     (پلتفرم اجرا)     (نرم‌افزار آماده)
```

## ۳.۲ IaaS — Infrastructure as a Service

**چه می‌گیرید:** ماشین مجازی، دیسک، شبکهٔ مجازی، Load Balancer خام‌تر، IP.

**چه چیزی با شماست:** سیستم‌عامل، Patch، Runtime، اپلیکیشن، داده، بخش بزرگی از امنیت مهمان.

**مثال ذهنی:** اجارهٔ یک کامپیوتر خام در Data Center دیگران، با کنترل از راه دور.

نمونه‌های معروف: Amazon EC2، Azure Virtual Machines، Google Compute Engine.

چه زمانی خوب است؟

- نیاز به کنترل دقیق OS/شبکه دارید؛
- نرم‌افزار قدیمی (Legacy) دارید که روی VM بهتر سوار می‌شود؛
- می‌خواهید معماری خودتان را از پایه بچینید.

## ۳.۳ PaaS — Platform as a Service

**چه می‌گیرید:** محیطی برای Deploy کردن کد/کانتینر بدون مدیریت روزمرهٔ سرور.

**چه چیزی با شماست:** کد، تنظیمات اپ، داده، بخش Identity اپلیکیشن.

**مثال ذهنی:** «کد را بده، پلتفرم Build/Run/Scale کند».

نمونه‌ها: Azure App Service، Google App Engine، Heroku، بخش‌هایی از Elastic Beanstalk، دیتابیس‌های Fully Managed وقتی به‌عنوان پلتفرم دیده شوند.

چه زمانی خوب است؟

- تیم کوچک است و نمی‌خواهد OS نگه دارد؛
- الگوی اپ استاندارد است (وب API، Worker)؛
- سرعت تحویل مهم‌تر از کنترل Kernel است.

## ۳.۴ SaaS — Software as a Service

**چه می‌گیرید:** نرم‌افزار آمادهٔ مصرف.

**چه چیزی با شماست:** کاربران، داده‌ای که وارد می‌کنید، تنظیمات سازمانی، گاهی Integration.

نمونه‌ها: Gmail، Microsoft 365، Salesforce، Slack، Notion.

چه زمانی خوب است؟

- نیاز عمومی است (ایمیل، CRM، تیکتینگ)؛
- ساختن درون‌سازمانی ارزش رقابتی ندارد.

## ۳.۵ همسایه‌های مهم طیف

| مدل | ایده | مثال ذهنی |
|-----|------|-----------|
| FaaS / Serverless | فقط Function را اجرا کن | AWS Lambda، Azure Functions |
| CaaS | Container را اجرا کن، کمتر درگیر VM شو | Cloud Run، ECS، ACI |
| DBaaS | دیتابیس مدیریت‌شده | RDS، Cloud SQL، Azure SQL |
| StaaS | ذخیره‌سازی به‌صورت سرویس | S3، Blob Storage |

این‌ها را لازم نیست حفظ کنید؛ مهم است بفهمید هر کدام **چه لایه‌ای از Stack را از دوش شما برمی‌دارد**.

## ۳.۶ پیتزای مسئولیت (تشبیه کلاسیک)

فرض کنید هدف «پیتزا خوردن» است:

| مدل | تشبیه |
|-----|--------|
| On-Prem | آرد و فر و جعبه را خودتان می‌خرید و می‌پزید |
| IaaS | فر اجاره‌ای در آشپزخانهٔ مشترک؛ دستور پخت با شما |
| PaaS | خمیر آماده + فر هوشمند؛ فقط topping و زمان‌بندی با شما |
| SaaS | پیتزای آماده‌ای که به در می‌آید |

## ۳.۷ جدول «چه کسی چه چیزی را مدیریت می‌کند؟»

| جزء | On-Prem | IaaS | PaaS | SaaS |
|-----|---------|------|------|------|
| ساختمان / برق / سخت‌افزار | شما | Provider | Provider | Provider |
| مجازی‌سازی / Hypervisor | شما | Provider | Provider | Provider |
| سیستم‌عامل | شما | شما | Provider | Provider |
| Runtime / Middleware | شما | شما | اغلب Provider | Provider |
| اپلیکیشن | شما | شما | شما | Provider |
| داده | شما | شما | شما | شما + Provider |
| هویت کاربران نهایی | شما | شما | شما | مشترک (تنظیمات) |

این جدول تقریبی است؛ محصولات واقعی روی مرزها می‌نشینند.

## ۳.۸ اشتباه رایج: انتخاب مدل از روی مُد

- «همه Serverless شده‌اند» → برای Job طولانی یا Stateful پیچیده ممکن است دردسر شود.
- «همه چیز باید Kubernetes باشد» → برای یک API ساده ممکن است Overkill باشد.
- «SaaS کافی است» → اگر منطق کسب‌وکار شما تمایز رقابتی است، شاید باید خودتان بسازید (روی PaaS/IaaS).

قانون عملی: **هرچه به هستهٔ تمایز محصول نزدیک‌ترید، کنترل بیشتر می‌خواهید؛ هرچه عمومی‌تر، SaaS/PaaS ترجیح دارد.**

## ۳.۹ تمرین انتخاب

برای هر مورد مدل پیشنهادی بدهید (پاسخ نمونه در پرانتز):

1. ایمیل سازمانی (SaaS)
2. اپ اختصاصی با نیاز به Agent خاص روی OS (IaaS یا Container روی IaaS)
3. API تیم ۴ نفره بدون Ops اختصاصی (PaaS یا Serverless)
4. ذخیرهٔ Backupهای شبانهٔ ارزان (Object Storage / StaaS)
5. CRM فروش (SaaS مگر نیاز خیلی خاص)

---

**قبلی:** [۲. چرا Cloud؟](02-why-cloud-exists-onprem-vs-cloud.md) · **بعدی:** [۴. مدل‌های استقرار](04-deployment-models.md)
