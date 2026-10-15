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

# ۱۴. Containerها و نقش Orchestration در Cloud

**هدف یادگیری:** بفهمید Container چه مشکلی را حل می‌کند و Orchestration در Cloud کجا لازم می‌شود.

**پیش‌نیاز:** [فصل ۸](08-compute-vms-and-options.md)

**خروجی پایان فصل:** تفاوت Image، Container، Registry و Orchestrator را بگویید و برای تیم کوچک انتخاب agnostic پیشنهاد دهید.

---

## ۱۴.۱ مشکل «روی ماشین من کار می‌کرد»

اپ به نسخهٔ Runtime، کتابخانه، متغیر محیطی و مسیر فایل حساس است. Container بستهٔ اجرایی نسبتاً یکسانی می‌سازد:

> کد + وابستگی‌های لازم + تنظیمات اجرا → Image قابل حمل

روی لپ‌تاپ، CI و Cloud همان Image (با Config متفاوت) اجرا می‌شود.

## ۱۴.۲ واژگان ضروری

| واژه | معنی |
|------|------|
| Image | قالب غیرقابل‌تغییر (نسبتاً) از فایل‌سیستم و Metadata اجرا |
| Container | نمونهٔ در حال اجرای Image |
| Dockerfile / Build file | دستور ساخت Image |
| Registry | انبار Imageها (مثلاً ECR، ACR، Artifact Registry، Docker Hub) |
| Orchestrator | سیستم زمان‌بندی و نگهداشت تعداد مطلوب Containerها |
| Kubernetes | رایج‌ترین Orchestrator؛ قدرتمند و پیچیده |
| Managed Kubernetes | Control Plane را Provider نگه می‌دارد (EKS/AKS/GKE) |

## ۱۴.۳ Container در برابر VM

| | VM | Container |
|--|----|-----------| 
| ایزوله | قوی‌تر در سطح سخت‌افزار/هایپروایزر | سبک‌تر؛ کرنل مشترک میزبان |
| زمان استارت | کندتر | سریع‌تر |
| وزن | سنگین‌تر | سبک‌تر |
| مناسب | OS کامل، ابزار سیستمی | بسته‌بندی اپ و سرویس‌ها |

در عمل اغلب Containerها **روی** VMها یا سرویس‌های مدیریت‌شده اجرا می‌شوند؛ رقیب مطلق نیستند.

## ۱۴.۴ کی Orchestration لازم است؟

اگر ۱–۲ Container دارید، یک سرویس Container ساده یا PaaS کافی است.

وقتی این‌ها را هم‌زمان می‌خواهید، Orchestration معنا پیدا می‌کند:

- چند سرویس؛
- Restart خودکار؛
- Scale بر اساس بار؛
- Deploy تدریجی؛
- Service Discovery؛
- مدیریت Secret و Config در مقیاس.

Kubernetes پاسخ قدرتمند است، نه همیشه اولین پاسخ درست.

## ۱۴.۵ گزینه‌های Cloud از ساده تا پیچیده

```text
PaaS / Serverless Container (مثلاً Cloud Run-like)
  → Managed Container Service (ECS-like)
  → Managed Kubernetes
  → Kubernetes خودمدیریت‌شده روی VM (معمولاً آخرین انتخاب)
```

برای تیم کوچک: از چپ شروع کنید مگر دلیل روشن برای راست داشته باشید.

## ۱۴.۶ نکات عملی Cloud-native برای Container

- Image را کوچک و غیر‌Root در صورت امکان اجرا کنید؛
- Tag با `latest` برای Production خطرناک است؛ نسخه بزنید؛
- اسکن آسیب‌پذیری Registry را روشن کنید؛
- Config را داخل Image سخت‌کد نکنید؛ از Env/Secret استفاده کنید؛
- Health Check واقعی تعریف کنید؛
- منابع CPU/Memory Request/Limit بدهید تا همسایه را خفه نکند.

## ۱۴.۷ ارتباط با بقیهٔ Cloud

Container مشکل بسته‌بندی را حل می‌کند؛ جایگزین نمی‌شود برای:

- VPC درست؛
- IAM درست؛
- دیتابیس مدیریت‌شده؛
- Observability؛
- هزینهٔ Nodeها.

---

**قبلی:** [۱۳. دیتابیس مدیریت‌شده](13-managed-databases.md) · **بعدی:** [۱۵. Serverless](15-serverless-and-managed-services.md)
