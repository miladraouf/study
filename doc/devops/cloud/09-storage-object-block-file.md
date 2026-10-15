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

# ۹. Storage: Object، Block، File

**هدف یادگیری:** سه مدل اصلی ذخیره‌سازی ابری را از هم جدا کنید و مورد استفادهٔ هر کدام را بشناسید.

**پیش‌نیاز:** [فصل ۸](08-compute-vms-and-options.md)

**خروجی پایان فصل:** برای Backup، دیسک OS، و فایل اشتراکی بگویید کدام Storage درست است.

---

## ۹.۱ چرا Storage فقط «دیسک» نیست؟

روی لپ‌تاپ همه چیز مثل فایل روی یک دیسک حس می‌شود. در Cloud حداقل سه الگوی مهم دارید که API و هزینه و کارایی‌شان فرق دارد.

## ۹.۲ Block Storage

مثل دیسک مجازی که به یک VM وصل می‌شود (و گاهی بین AZ محدودیت جابه‌جایی دارد).

- مناسب: دیسک سیستم‌عامل، دیتابیس خودمدیریت‌شده روی VM
- ویژگی: Latency پایین، فایل‌سیستم معمولی (ext4، NTFS، …)
- مثال ذهنی: EBS، Managed Disk، Persistent Disk

نکته: این دیسک معمولاً **مستقل از عمر VM** می‌تواند زنده بماند. حذف VM ≠ حذف خودکار همهٔ Volumeها در همهٔ حالت‌ها — همیشه چک کنید.

## ۹.۳ Object Storage

ذخیرهٔ اشیاء (Object) داخل Bucket/Container با کلید/مسیر منطقی. دسترسی معمولاً از طریق HTTP API.

- مناسب: Backup، لاگ آرشیو، تصویر/ویدیو، Data Lake، استاتیک وب
- ویژگی: بسیار مقیاس‌پذیر، ارزان‌تر برای حجم زیاد، نه مثل دیسک محلی برای دیتابیس تراکنشی
- مثال ذهنی: Amazon S3، Azure Blob، Google Cloud Storage

مفهوم‌های مهم:

| مفهوم | معنی |
|-------|------|
| Bucket | ظرف سطح بالا |
| Object Key | نام/مسیر شیء |
| Storage Class | داغ/خنک/آرشیو با قیمت و زمان بازیابی متفاوت |
| Versioning | نگه داشتن نسخه‌های قبلی شیء |
| Lifecycle Policy | انتقال خودکار به آرشیو یا حذف بعد از N روز |
| Presigned URL | لینک موقت دسترسی بدون عمومی کردن کل Bucket |

## ۹.۴ File Storage

سیستم فایل اشتراکی روی شبکه (مثل NFS/SMB مدیریت‌شده).

- مناسب: چند VM که باید یک فایل‌سیستم مشترک ببینند
- مثال ذهنی: Amazon EFS، Azure Files، Filestore

اگر فقط یک VM دارید، معمولاً Block کافی است. اگر اشتراک واقعی فایل می‌خواهید، File Storage معنا پیدا می‌کند.

## ۹.۵ جدول انتخاب سریع

| نیاز | انتخاب |
|------|--------|
| دیسک OS یا DB روی یک VM | Block |
| عکس کاربران، Backup، آرشیو | Object |
| پوشهٔ مشترک چند سرور | File |
| دادهٔ تحلیلی حجیم | Object (+ سرویس تحلیلی) |
| دیتابیس تراکنشی مدیریت‌شده | معمولاً سرویس DB، نه اینکه خودتان روی Object بسازید |

## ۹.۶ دوام، Replication و حذف خطرناک

Object Storageهای بزرگ معمولاً دوام بسیار بالا داخل Region تبلیغ می‌کنند؛ ولی:

- حذف اشتباه با دسترسی زیاد همچنان ممکن است؛
- Versioning + Recycle/Soft Delete نجات‌دهنده است؛
- Replication به Region دیگر برای Disaster جداگانه طراحی می‌شود و پول دارد؛
- Bucket عمومی تصادفی هنوز یکی از بزرگ‌ترین رسوایی‌های امنیتی Cloud است.

## ۹.۷ هزینه را از روز اول ببینید

- ذخیرهٔ خام ارزان به نظر می‌رسد؛
- Request زیاد، خروج داده، و آرشیو با بازیابی گران می‌تواند غافلگیر کند؛
- Lifecycle: لاگ‌های قدیمی را به Cold/Archive ببرید یا پاک کنید.

## ۹.۸ تمرین کوچک

1. یک Bucket خصوصی بسازید.
2. یک فایل Upload کنید.
3. Versioning را روشن کنید (اگر Provider پشتیبانی می‌کند).
4. فایل راOverwrite کنید و نسخهٔ قبل را ببینید.
5. Lifecycle برای حذف بعد از ۷ روز تعریف کنید (در محیط تست).
6. در پایان Bucket را خالی و حذف کنید.

---

**قبلی:** [۸. Compute](08-compute-vms-and-options.md) · **بعدی:** [۱۰. اشتباهات روزمره](10-everyday-beginner-mistakes.md)
