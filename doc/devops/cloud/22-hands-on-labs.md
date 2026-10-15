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

# ۲۲. آزمایشگاه دست‌به‌کیبورد و پروژه‌های Expert

**هدف یادگیری:** مفاهیم دوره را با پروژه‌های قابل‌اجرا تثبیت کنید.

**پیش‌نیاز:** بسته به آزمایشگاه؛ حداقل فصل‌های ۶ تا ۱۳ برای Labهای میانی

**خروجی پایان فصل:** حداقل سه Lab را تمام کنید و یکی از پروژه‌های Expert را تا Deploy قابل توضیح جلو ببرید.

---

## ۲۲.۱ قوانین ایمنی همهٔ Labها

- Budget Alert از قبل؛
- Region ثابت انتخاب کنید و یادداشت کنید؛
- به همه چیز Tag `env=lab` و `owner=you` بزنید؛
- پایان هر Lab منابع را پاک کنید مگر پروژهٔ ادامه‌دار باشد؛
- هیچ دادهٔ واقعی شخصی/شرکتی وارد نکنید؛
- کلید را در Git نگذارید.

## ۲۲.۲ Lab A — صفر تا اولین Resource (مبتدی)

**هدف:** ترس Console بریزد.

1. حساب + MFA + Budget
2. یک Bucket خصوصی بسازید؛ یک فایل Upload کنید
3. همان را با CLI لیست کنید
4. پاک‌سازی کامل

**معیار موفقیت:** می‌توانید بدون راهنما Create/List/Delete کنید و هزینه را ببینید.

## ۲۲.۳ Lab B — VM + شبکه حداقلی (مبتدی/میانی)

1. VPC با یک Public Subnet (یا استفاده از شبکهٔ پیش‌فرض فقط برای Lab، با آگاهی)
2. VM کوچک لینوکسی
3. دسترسی SSH محدود به IP خودتان
4. یک صفحهٔ وب ساده با Nginx یا مشابه
5. Stop و اندازه‌گیری اثر هزینه؛ سپس Delete + بررسی Volumeها

**معیار موفقیت:** از اینترنت فقط پورت لازم باز است؛ بعد از پاک‌سازی چیزی یتیم نمانده.

## ۲۲.۴ Lab C — وب سه لایهٔ کوچک (میانی)

```text
LB → App (۲ Instance در ۲ AZ اگر بودجه اجازه داد، وگرنه ۱ + طراحی مکتوب Multi-AZ)
   → Managed DB در Subnet خصوصی
   → Object Storage برای فایل ایستا/آپلود
```

حداقل‌ها:

- DB بدون Public Access
- Secret اتصال DB در Secret Manager یا معادل
- Backup خودکار روشن
- داشبورد Latency/Error ساده

**معیار موفقیت:** یک Request واقعی از اینترنت تا DB می‌رود؛ سند یک‌صفحه‌ای معماری دارید.

## ۲۲.۵ Lab D — رویداد Serverless (میانی)

1. Upload تصویر به Bucket
2. Function پردازش (مثلاً ساخت Thumbnail فرضی یا فقط Metadata)
3. نتیجه در Bucket دوم یا جدول
4. Dead Letter / Retry را در حد امکان فعال کنید
5. Idempotency را با کلید یکتا تست کنید (دو بار همان رویداد)

**معیار موفقیت:** اجرای تکراری رویداد خرابکاری ایجاد نمی‌کند.

## ۲۲.۶ Lab E — IAM سخت‌گیر (میانی/پیشرفته)

1. Roleای بسازید که فقط خواندن یک Bucket مشخص را دارد
2. عمداً عمل ممنوع را تست و Deny را ببینید
3. Access Key آزمایشی بسازید، استفاده کنید، فوراً غیرفعال/حذف کنید
4. Audit Log را برای این اعمال پیدا کنید

**معیار موفقیت:** می‌توانید Least Privilege را نشان دهید، نه فقط حرفش را بزنید.

## ۲۲.۷ Lab F — بازیابی (پیشرفته)

1. از DB یا Bucket نسخه‌دار Backup/Version بگیرید
2. عمداً داده را خراب یا پاک کنید
3. Restore کنید و زمان را اندازه بگیرید
4. RTO/RPO عملی را با هدف‌تان مقایسه کنید

**معیار موفقیت:** یک بار بازیابی واقعی انجام شده، نه فقط Backup روشن.

## ۲۲.۸ پروژهٔ Expert ۱ — «فروشگاه کوچک Cloud-native»

محدوده:

- کاتالوگ کالا (API + DB)
- آپلود تصویر کالا (Object Storage + رویداد)
- محیط Dev و Prod جدا (حساب جدا یا حداقل Resource Group/Project جدا)
- IaC برای شبکه، DB، Compute/PaaS
- داشبورد + Budget + Backup تست‌شده
- سند Threat Model یک‌صفحه‌ای + Well-Architected سبک

خروجی تحویل: Repo شامل IaC، README استقرار، نمودار معماری، هزینهٔ تخمینی ماهانه.

## ۲۲.۹ پروژهٔ Expert ۲ — Landing Zone شخصی/تیمی کوچک

- ساختار پوشه‌ای حساب‌ها/محیط‌ها
- SSO یا حداقل کاربران با نقش استاندارد
- Guardrail: منع Public Bucket در Prod
- لاگ مرکزی
- ماژول VPC استاندارد
- سند «چطور یک تیم جدید سرویس جدید می‌سازد؟»

## ۲۲.۱۰ پروژهٔ Expert ۳ — بازی حادثه

روی Lab C یا پروژهٔ ۱:

1. Instance را بکشید؛ ببینید LB چطور رفتار می‌کند
2. Deployment بد بدهید و Rollback کنید
3. صورتحساب جعلیِ هشدار Budget را تمرین کنید (آستانه را موقتاً پایین بیاورید)
4. Postmortem یک‌صفحه‌ای بنویسید

---

اگر Labها را کامل کنید، از «تعریف شنیدن دربارهٔ Cloud» به «ساختن و خراب کردن و درست کردن» رسیده‌اید — همان مرز Expert عملی.

**قبلی:** [۲۱. IaC و Landing Zone](21-iac-landing-zone-well-architected.md) · **بعدی:** [۲۳. واژه‌نامه و چک‌لیست](23-glossary-and-checklists.md)
