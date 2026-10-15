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

# Cloud Computing از صفر تا سطح Expert

Cloud (رایانش ابری) «یک اینترنت جادویی» یا لزوماً یک سیستم Decentralized (غیرمتمرکز) نیست. مدل درست‌تر این است:

> به‌جای اینکه خودتان سرور، دیسک، شبکه و دیتاسنتر بخرید و نگه دارید، **منابع محاسباتی را به‌صورت On-Demand (برحسب تقاضا)** از یک Provider (ارائه‌دهنده) اجاره می‌کنید؛ از طریق API/Console مدیریت می‌کنید؛ و معمولاً فقط به‌اندازهٔ مصرف پول می‌دهید.

سؤال درست این نیست که «Cloud کجاست؟». سؤال درست این است:

> چه چیزی را می‌خواهم اجرا کنم، چه کسی مالک سخت‌افزار است، مرز مسئولیت امنیت کجاست، و هزینه / مقیاس / دسترس‌پذیری را چطور کنترل می‌کنم؟

> تصور رایج «Cloud = غیرمتمرکز» معمولاً اشتباه است. کنترل و مالکیت سرویس نزد Provider متمرکز است؛ زیرساخت فیزیکی اغلب در چند Region و Data Center پخش شده است. پخش جغرافیایی ≠ غیرمتمرکز بودن کنترل.

## ۱. موضوع در یک نگاه

| سؤال روزمره | پاسخ کوتاه |
|-------------|------------|
| Cloud چیست؟ | اجارهٔ منابع IT (Compute، Storage، Network، سرویس‌های مدیریت‌شده) به‌صورت سرویس |
| با On-Prem چه فرقی دارد؟ | به‌جای خرید و نگه‌داری سخت‌افزار، مصرف و پرداخت برحسب استفاده |
| IaaS / PaaS / SaaS چیست؟ | سه لایهٔ «چقدر مدیریت را خودتان برمی‌دارید» |
| Region و AZ چیست؟ | مکان جغرافیایی و ناحیه‌های مقاوم به خرابی داخل آن |
| امنیت مال کیست؟ | Shared Responsibility (مسئولیت مشترک): Provider زیرساخت را، شما داده/هویت/پیکربندی را |
| از کجا شروع کنم؟ | یک حساب آزمایشی، یک VM یا یک Object Storage، هزینه را زیر نظر بگیرید |

جریان ذهنی روزمره:

```text
نیاز کسب‌وکار / اپلیکیشن
  → انتخاب مدل سرویس (IaaS / PaaS / SaaS / Serverless)
  → انتخاب Region و مرز داده
  → طراحی شبکه + هویت (IAM) + ذخیره‌سازی
  → استقرار با Infrastructure as Code در صورت امکان
  → مانیتورینگ، Backup، هزینه و امنیت را از روز اول فعال کنید
```

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی Cloud در برابر On-Premises و «غیرمتمرکز»؛
- مدل‌های سرویس و استقرار (IaaS/PaaS/SaaS، Public/Private/Hybrid/Multi-cloud)؛
- بلوک‌های اصلی: Compute، Storage، Network، Identity، Database؛
- مفاهیم Region، Availability Zone، Latency، Data Residency؛
- مسیر عملی: Console، CLI، اولین VM، Object Storage، VPC؛
- IAM، امنیت، Shared Responsibility؛
- Container، Orchestration در سطح مفهومی، Serverless؛
- الگوهای معماری، HA/DR، Observability، Cost/FinOps؛
- IaC، Well-Architected، Landing Zone و پروژه‌های عملی.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- آموزش کامل یک Provider واحد به‌عنوان Certification رسمی (AWS/Azure/GCP را به‌عنوان مثال می‌آوریم، نه به‌عنوان کتابچهٔ گواهینامه)؛
- Kubernetes از صفر تا Expert به‌عنوان دورهٔ مستقل (فقط به اندازهٔ نقش آن در Cloud)؛
- ساخت Exploit، دور زدن دسترسی ابری دیگران، یا هر کار غیرمجاز؛
- جزئیات حقوقی کامل GDPR/قوانین محلی هر کشور (اصول Data Residency را می‌گوییم).

پیش‌فرض مخاطب: با مفهوم سرور، وب‌سایت، فایل و شبکه در حد روزمره آشنا هستید. فرض نمی‌کنیم قبلاً Data Center یا Cloud کار کرده‌اید.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [Cloud چیست و چه چیزی نیست؟](01-what-cloud-is-and-is-not.md)
2. [چرا Cloud به‌وجود آمد؟ On-Prem در برابر Cloud](02-why-cloud-exists-onprem-vs-cloud.md)
3. [مدل‌های سرویس: IaaS، PaaS، SaaS و همسایه‌ها](03-service-models-iaas-paas-saas.md)
4. [مدل‌های استقرار: Public، Private، Hybrid، Multi-cloud](04-deployment-models.md)
5. [نقشهٔ فیزیکی: Region، AZ، Edge و Data Center](05-regions-azs-edge-datacenters.md)

خروجی این سطح: می‌توانید Cloud را بدون شعار بازاریابی تعریف کنید، تفاوت «توزیع‌شده» و «غیرمتمرکز» را بگویید، و مدل سرویس/استقرار مناسب را انتخاب کنید.

### سطح دوم: Daily Use (استفادهٔ روزمره)

6. [حساب، Billing و ذهنیت هزینه](06-accounts-billing-and-cost-mindset.md)
7. [اولین مسیر عملی: Console و CLI](07-console-and-cli-first-steps.md)
8. [Compute: ماشین مجازی و گزینه‌های اجرا](08-compute-vms-and-options.md)
9. [Storage: Object، Block، File](09-storage-object-block-file.md)
10. [اشتباهات روزمرهٔ تازه‌واردها](10-everyday-beginner-mistakes.md)

خروجی این سطح: یک منبع ساده می‌سازید، هزینه را زیر نظر می‌گیرید، و دامنه‌های رایج (پورت باز، منبع فراموش‌شده، Region اشتباه) را بلد هستید.

### سطح سوم: Intermediate (پیکربندی واقعی)

11. [شبکهٔ مجازی: VPC/VNet، Subnet، Routing](11-virtual-networks-vpc.md)
12. [هویت و دسترسی: IAM](12-identity-and-access-iam.md)
13. [دیتابیس‌های مدیریت‌شده](13-managed-databases.md)
14. [Containerها و نقش Orchestration در Cloud](14-containers-and-orchestration.md)
15. [Serverless و سرویس‌های مدیریت‌شده](15-serverless-and-managed-services.md)

خروجی این سطح: یک اپ ساده را با شبکه، هویت، ذخیره و Compute درست کنار هم می‌چینید و می‌دانید کجا خودتان مدیریت کنید و کجا Managed Service بگیرید.

### سطح چهارم: Advanced (طراحی و عملیات)

16. [الگوهای معماری ابری](16-cloud-architecture-patterns.md)
17. [امنیت عمیق و Shared Responsibility](17-security-and-shared-responsibility.md)
18. [قابلیت اطمینان: HA، Backup، DR](18-reliability-ha-backup-dr.md)
19. [هزینه، FinOps و بهینه‌سازی](19-cost-finops-and-optimization.md)
20. [Observability و عملیات روزمره](20-observability-and-operations.md)

خروجی این سطح: برای یک سیستم واقعی تصمیم معماری، امنیت، بازیابی و هزینه می‌گیرید؛ نه فقط «یک VM روشن کنید».

### سطح پنجم: Expert (معماری و تثبیت)

21. [IaC، Landing Zone و Well-Architected](21-iac-landing-zone-well-architected.md)
22. [آزمایشگاه دست‌به‌کیبورد و پروژه‌های Expert](22-hands-on-labs.md)
23. [واژه‌نامه، چک‌لیست و مرجع فشرده](23-glossary-and-checklists.md)

خروجی این سطح: یک محیط ابری قابل تکرار طراحی می‌کنید، با IaC مستند می‌کنید، و با چک‌لیست Expert خودتان را می‌سنجید.

## ۴. مسیر یادگیری پیشنهادی

- اگر فقط می‌خواهید بفهمید Cloud چیست: فصل‌های ۱ ← ۲ ← ۳ ← ۵.
- اگر می‌خواهید امروز دست به کیبورد شوید: ۶ ← ۷ ← ۸ ← ۹ ← ۱۰.
- اگر اپ واقعی می‌سازید: ۱۱ ← ۱۲ ← ۱۳ ← ۱۶.
- اگر مسئول امنیت/هزینه/عملیات هستید: ۱۷ ← ۱۸ ← ۱۹ ← ۲۰ ← ۲۱.
- برای تثبیت Expert: ۲۲ و ۲۳.

## ۵. خروجی مورد انتظار کل مجموعه

پس از اتمام مسیر می‌توانید:

1. Cloud را دقیق تعریف کنید و تصور «غیرمتمرکز بودن» را اصلاح کنید؛
2. بین IaaS/PaaS/SaaS و Public/Hybrid انتخاب آگاهانه کنید؛
3. بلوک‌های Compute، Storage، Network و IAM را در یک سناریو واقعی کنار هم بچینید؛
4. امنیت، هزینه، Backup و Observability را از روز اول در طراحی ببینید؛
5. با IaC و الگوهای معماری، یک محیط تکرارپذیر و قابل توضیح بسازید.
