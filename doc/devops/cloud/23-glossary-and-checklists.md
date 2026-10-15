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

# ۲۳. واژه‌نامه، چک‌لیست و مرجع فشرده

**هدف یادگیری:** یک مرجع سریع برای مرور و خودآزمایی داشته باشید.

**پیش‌نیاز:** کل مسیر یا حداقل Foundations + Daily Use

**خروجی پایان فصل:** بتوانید با چک‌لیست‌ها آمادگی خود را بسنجید و واژه‌های کلیدی را دقیق تعریف کنید.

---

## ۲۳.۱ واژه‌نامه فشرده

| واژه | تعریف کوتاه |
|------|-------------|
| Cloud Computing | اجارهٔ On-Demand منابع IT از Provider با API و اندازه‌گیری مصرف |
| On-Premises | زیرساخت در مالکیت/محل سازمان |
| Provider | ارائه‌دهندهٔ Cloud |
| IaaS | اجارهٔ زیرساخت (مثل VM و شبکه) |
| PaaS | پلتفرم اجرای اپ با مدیریت کمتر سرور |
| SaaS | نرم‌افزار آمادهٔ مصرف |
| Public / Private / Hybrid | مدل‌های استقرار مالکیت و میزبانی |
| Region | ناحیهٔ جغرافیایی استقرار |
| AZ | ناحیهٔ دردسترس داخل Region با خرابی مستقل‌تر |
| VPC/VNet | شبکهٔ مجازی خصوصی حساب شما |
| IAM | مدیریت هویت و مجوزها |
| Least Privilege | فقط حداقل دسترسی لازم |
| Shared Responsibility | تقسیم مسئولیت امنیت بین شما و Provider |
| Object / Block / File Storage | سه مدل اصلی ذخیره |
| Elasticity | تغییر سریع ظرفیت با بار |
| Horizontal / Vertical Scale | بیشتر کردن تعداد / بزرگ‌تر کردن ماشین |
| Serverless | اجرای بدون مدیریت روزمرهٔ سرور توسط شما |
| IaC | توصیف زیرساخت به‌صورت کد |
| Landing Zone | اسکلت استاندارد سازمانی ورود به Cloud |
| RTO / RPO | هدف زمان بازیابی / هدف از دست رفتن داده |
| HA / DR | دسترس‌پذیری بالا / بازیابی از فاجعه |
| FinOps | مدیریت هزینهٔ Cloud به‌صورت مستمر و چندنقشی |
| Observability | قابلیت فهم وضعیت سیستم از خروجی‌هایش |
| Egress | خروج داده (اغلب هزینه‌دار) |
| Distributed ≠ Decentralized | پخش فیزیکی/منطقی ≠ نبود کنترل مرکزی |

## ۲۳.۲ یک پاراگراف جمع‌بندی کل دوره

Cloud فروشگاه اجارهٔ ظرفیت و سرویس‌های IT است: کنترل سرویس معمولاً نزد Provider متمرکز است، زیرساخت اغلب جغرافیایی توزیع شده، و موفقیت شما به انتخاب مدل سرویس، طراحی شبکه و IAM، مدیریت هزینه، امنیت پیکربندی، و تمرین بازیابی بستگی دارد — نه به شعار «رفتیم روی ابر».

## ۲۳.۳ چک‌لیست سطح Foundations

- [ ] Cloud را بدون کلمهٔ «جادو» تعریف می‌کنم
- [ ] فرق توزیع‌شده و غیرمتمرکز را بلدم
- [ ] IaaS/PaaS/SaaS را با مثال می‌گویم
- [ ] Public/Private/Hybrid را از هم جدا می‌کنم
- [ ] Region و AZ را توضیح می‌دهم

## ۲۳.۴ چک‌لیست Daily Use

- [ ] MFA و Budget Alert دارم
- [ ] یک Resource را با Console و CLI ساخته/پاک کرده‌ام
- [ ] می‌دانم Stop با Delete یکی نیست
- [ ] Object و Block را قاطی نمی‌کنم
- [ ] پایان آزمایش Inventory می‌گیرم

## ۲۳.۵ چک‌لیست Intermediate

- [ ] طرح Public/Private Subnet می‌کشم
- [ ] برای اپ Role با Least Privilege می‌دهم
- [ ] دلیل Managed DB را بلدم و Public DB نمی‌سازم
- [ ] می‌دانم کی Kubernetes Overkill است
- [ ] یک جریان Serverless ساده + Idempotency را می‌فهمم

## ۲۳.۶ چک‌لیست Advanced / Expert

- [ ] الگوی معماری را با Trade-off انتخاب می‌کنم
- [ ] Shared Responsibility را برای سیستم خودم می‌نویسم
- [ ] RTO/RPO دارم و یک بار Restore کرده‌ام
- [ ] روال هفتگی هزینه دارم
- [ ] Alertهای اقدام‌پذیر دارم
- [ ] Production را با IaC می‌سازم
- [ ] اسکلت Landing Zone را توصیف می‌کنم
- [ ] با لنز Well-Architected نقد می‌کنم

## ۲۳.۷ چک‌لیست قبل از Production

- [ ] Multi-AZ برای اجزای حیاتی (یا پذیرش ریسک مکتوب)
- [ ] Backup + آزمایش Restore
- [ ] بدون Secret در کد
- [ ] DB و پنل ادمین روی اینترنت باز نیست
- [ ] لاگ Audit و متریک خطا فعال است
- [ ] Budget و Owner مشخص است
- [ ] Runbook حادثه حداقل برای ۲ سناریو
- [ ] Rollback Deploy تمرین شده

## ۲۳.۸ مسیر مرور سریع ۹۰ دقیقه‌ای

1. فصل ۱ و ۵ (مدل ذهنی + نقشهٔ فیزیکی) — ۲۰ دقیقه
2. فصل ۳ و ۱۲ (مدل سرویس + IAM) — ۲۰ دقیقه
3. فصل ۱۱ و ۱۳ (شبکه + DB) — ۲۰ دقیقه
4. فصل ۱۷ و ۱۸ (امنیت + بازیابی) — ۲۰ دقیقه
5. فصل ۲۳ همین چک‌لیست‌ها — ۱۰ دقیقه

## ۲۳.۹ قدم بعدی پیشنهادی بعد از این مجموعه

- یک Provider را عمیق‌تر با مسیر رسمی Learning انتخاب کنید (نه هر سه هم‌زمان)؛
- IaC را روی یک پروژه واقعی اجباری کنید؛
- اگر Container زیاد شد، دورهٔ Kubernetes جدا بخوانید؛
- امنیت را با تمرین Misconfiguration و Audit ادامه دهید؛
- برای کار تیمی، Landing Zone حتی کوچک بسازید.

---

**قبلی:** [۲۲. آزمایشگاه‌ها](22-hands-on-labs.md) · **فهرست:** [۰۰. README](00-README.md)
