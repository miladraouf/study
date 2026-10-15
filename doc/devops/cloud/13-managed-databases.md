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

# ۱۳. دیتابیس‌های مدیریت‌شده

**هدف یادگیری:** بفهمید چرا Managed Database یکی از بهترین خریدهای Cloud است و چه تصمیم‌هایی هنوز با شماست.

**پیش‌نیاز:** [فصل ۹](09-storage-object-block-file.md)، [فصل ۱۱](11-virtual-networks-vpc.md)، [فصل ۱۲](12-identity-and-access-iam.md)

**خروجی پایان فصل:** بین DB روی VM و Managed DB انتخاب کنید و حداقل‌های Production (Backup، Multi-AZ، شبکهٔ Private) را بشناسید.

---

## ۱۳.۱ درد دیتابیس خودمدیریت‌شده

اگر PostgreSQL/MySQL را روی VM خودتان بیاورید، شما مسئولید:

- نصب، Patch، Upgrade؛
- دیسک، IOPS، پر شدن فضا؛
- Backup و آزمایش Restore؛
- Replication و Failover؛
- مانیتورینگ کندی Query.

Managed Database بخش بزرگی از این Ops را برمی‌دارد.

## ۱۳.۲ چه چیزی مدیریت‌شده است؟

معمولاً Provider مسئول:

- زیرساخت، جایگزینی میزبان خراب؛
- Patchهای توافق‌شده؛
- Automated Backup (اگر روشن کنید/پیش‌فرض)؛
- گزینهٔ Multi-AZ / High Availability؛
- متریک‌های پایه.

شما هنوز مسئول:

- Schema، Query، Index؛
- انتخاب Size و Scale؛
- امنیت داده، رمزعبور/IAM، رمزنگاری در سطح اپ؛
- طراحی برای Connection Pool و Timeout؛
- آزمایش دوره‌ای Restore.

## ۱۳.۳ خانواده‌های رایج

| خانواده | مثال ذهنی | خوب برای |
|---------|-----------|----------|
| Relational (SQL) | RDS، Cloud SQL، Azure SQL | تراکنش، روابط، Consistency قوی |
| Document | DocumentDB، Firestore، Cosmos در حالت Document | اسناد منعطف |
| Key-Value / Cache | DynamoDB، Memorystore/Redis مدیریت‌شده | Session، کش، کلید-مقدار با Scale بالا |
| Warehouse / Analytics | BigQuery، Snowflake روی Cloud، Redshift | تحلیل، نه OLTP لحظه‌ای |
| Queue/Stream مرتبط | گاهی کنار داده برای Event | معماری رویدادمحور (فصل ۱۶) |

انتخاب اشتباه خانواده گران‌تر از انتخاب اشتباه Size است.

## ۱۳.۴ تصمیم‌های روز ساخت

1. **Engine و نسخه** (PostgreSQL 16 و …)
2. **Size** شروع کوچک، با مانیتورینگ رشد
3. **Multi-AZ** برای Production
4. **Subnet خصوصی**؛ بدون Public Access مگر دلیل قوی
5. **Backup Retention** و پنجرهٔ نگهداری
6. **رمزنگاری at-rest** روشن
7. **کاربر اپ جدا** از کاربر Admin
8. **Parameter/Options** مرتبط با Locale، Connection و …

## ۱۳.۵ الگوهای اتصال

```text
App در Private Subnet
  → Security Rule فقط از App به پورت DB
  → Credential از Secret Manager
  → Connection Pool (مثلاً داخل اپ یا Proxy)
```

ضد الگو: دیتابیس با IP عمومی و یوزر `postgres` با پسورد ساده روی اینترنت.

## ۱۳.۶ Backup کافی نیست؛ Restore باید تمرین شود

داشتن Backup روشن ≠ قابلیت بازیابی.

حداقل ماهی یک‌بار در Non-Prod:

- Restore کنید؛
- زمان بازیابی را اندازه بگیرید (RTO عملی)؛
- تازگی داده را بسنجید (RPO عملی).

جزئیات RTO/RPO در [فصل ۱۸](18-reliability-ha-backup-dr.md).

## ۱۳.۷ هزینه و قفل‌شدن

- Instance بزرگ + Storage + I/O + Backup + خروج داده همه پول‌اند؛
- Serverless DB یا Autoscale برای بار متغیر جذاب است ولی سقف هزینه بگذارید؛
- ویژگی اختصاصی یک Provider مهاجرت را سخت می‌کند — آگاهانه انتخاب کنید، نه تصادفی.

---

**قبلی:** [۱۲. IAM](12-identity-and-access-iam.md) · **بعدی:** [۱۴. Containerها](14-containers-and-orchestration.md)
