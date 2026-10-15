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

# ۱۷. امنیت عمیق و Shared Responsibility

**هدف یادگیری:** مرز مسئولیت امنیت را دقیق بفهمید و لایه‌های دفاع در Cloud را بچینید.

**پیش‌نیاز:** [فصل ۱۲](12-identity-and-access-iam.md)، [فصل ۱۱](11-virtual-networks-vpc.md)، [فصل ۱۰](10-everyday-beginner-mistakes.md)

**خروجی پایان فصل:** برای یک اپ وب + DB یک Threat Model سبک و کنترل‌های حداقلی بنویسید.

---

## ۱۷.۱ Shared Responsibility به زبان ساده

Provider معمولاً مسئول امنیت **of the Cloud** است: ساختمان، سخت‌افزار، هایپروایزر، شبکهٔ پایه، و در سرویس‌های مدیریت‌شده بخشی از پلتفرم.

شما مسئول امنیت **in the Cloud** هستید: داده، هویت، پیکربندی، رمزنگاری سمت شما، Patch در IaaS، تنظیم شبکه، دسترسی‌ها.

| لایه | مثال مسئولیت شما |
|------|-------------------|
| SaaS | کاربران، داده، تنظیمات اشتراک‌گذاری |
| PaaS | کد، هویت اپ، تنظیمات سرویس |
| IaaS | OS، میدلور، اپ، Security Group، کلیدها |

هرچه کنترل بیشتر (IaaS)، مسئولیت امنیتی روزمره‌تان بیشتر.

## ۱۷.۲ دفاع لایه‌لایه (Defense in Depth)

یک کنترل کافی نیست. لایه‌ها:

1. هویت قوی (MFA، SSO، Least Privilege)
2. شبکه (Private Subnet، حداقل پورت)
3. داده (رمزنگاری، Backup، طبقه‌بندی)
4. اپلیکیشن (ورودی سالم، Secret بیرون کد)
5. تشخیص (لاگ، هشدار، پاسخ)
6. بازیابی (DR تمرین‌شده)

## ۱۷.۳ تهدیدهای پرتکرار Cloud

| تهدید | نشانه / مسیر |
|-------|----------------|
| Credential Leak | کلید در Git، لاگ، Image |
| Misconfiguration | Bucket عمومی، پورت باز، Policy ستاره‌ای |
| Account Takeover | بدون MFA، Phishing |
| Crypto mining بعد از نفوذ | CPU ناگهانی، صورتحساب عجیب |
| Insider / دسترسی زیاد | نبود تفکیک وظیفه |
| Supply chain | Image/Dependency آلوده |

## ۱۷.۴ رمزنگاری: at-rest و in-transit

- **In-transit:** TLS برای ترافیک؛ نسخه و Cipher مدرن
- **At-rest:** رمزنگاری دیسک/Bucket/DB (اغلب با کلید مدیریت‌شدهٔ Provider یا CMK خودتان)

رمزنگاری جایگزین کنترل دسترسی نیست. کسی که Permission خواندن دارد، دادهٔ رمزشدهٔ در اختیار سرویس را هم می‌خواند مگر طراحی Key جدا و پیچیده داشته باشید.

## ۱۷.۵ Secret Management

جای خوب برای Secret:

- سرویس Secret Manager / KMS یکپارچه؛
- تزریق در Runtime به اپ؛
- چرخش (Rotation) برنامه‌ریزی‌شده.

جای بد:

- کد، Image، Ticket، Chat، `.env` Commit‌شده.

## ۱۷.۶ Baseline امنیتی پیشنهادی Production

- MFA و حذف Access Keyهای بلندعمر غیرضروری
- هیچ DB/Redis با Public Access
- Block Public Access روی Object Storage مگر نیاز صریح
- لاگ Audit مرکزی روشن
- وصله‌کاری OS یا استفاده از سرویس مدیریت‌شده
- جداسازی حساب/پروژهٔ Prod از Non-Prod
- WAF جلوی اپ اینترنتی (در صورت تناسب)
- پایش تغییر Policyهای IAM حساس

## ۱۷.۷ Threat Model سبک در ۳۰ دقیقه

برای سیستم خودتان جواب دهید:

1. دارایی‌های باارزش کدام‌اند؟ (دادهٔ کاربر، پرداخت، کلید)
2. ورودی‌های سیستم کدام‌اند؟ (وب، API، CI، ادمین)
3. مهاجم محتمل کیست؟ (اسکنر اینترنت، کاربر بدخواه، همکار سابق)
4. بدترین سناریو چیست؟
5. کدام ۲ کنترل بیشترین کاهش ریسک را می‌دهد؟

کمال‌گرایی امنیتی لازم نیست؛ اولویت‌بندی لازم است.

---

**قبلی:** [۱۶. الگوهای معماری](16-cloud-architecture-patterns.md) · **بعدی:** [۱۸. قابلیت اطمینان](18-reliability-ha-backup-dr.md)
