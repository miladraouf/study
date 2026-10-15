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

# ۱۲. هویت و دسترسی: IAM

**هدف یادگیری:** بفهمید در Cloud «چه کسی / چه چیزی مجاز است چه کار کند» ستون امنیت است.

**پیش‌نیاز:** [فصل ۶](06-accounts-billing-and-cost-mindset.md) و [فصل ۱۱](11-virtual-networks-vpc.md)

**خروجی پایان فصل:** اصل Least Privilege را روی یک سناریوی ساده (اپ خواندن از Bucket) پیاده کنید.

---

## ۱۲.۱ IAM چیست؟

Identity and Access Management یعنی سیستم تصمیم‌گیری اجازه:

> Principal (هویت) می‌خواهد Action (عمل) روی Resource (منبع) در Condition (شرط) انجام دهد → Allow یا Deny؟

بدون IAM درست، بقیهٔ کنترل‌ها ناقص‌اند.

## ۱۲.۲ بازیگران اصلی

| مفهوم | معنی |
|-------|------|
| User | هویت انسانی (گاهی بهتر است کمتر استفاده شود) |
| Group | دسته‌بندی کاربران |
| Role | هویت فرض‌کردنی؛ برای انسان از طریق SSO یا برای سرویس/VM |
| Policy | سند اجازه/منع |
| Permission Boundary / Guardrail | سقف اجازه حتی اگر Policy بازتر بدهد |
| Service Account / Managed Identity | هویت برای برنامه بدون پسورد در کد |

در معماری مدرن ترجیح این است: **انسان‌ها با SSO وارد شوند و Role فرض کنند؛ برنامه‌ها Identity مدیریت‌شده داشته باشند؛ کلید ثابت کمیاب باشد.**

## ۱۲.۳ Authentication در برابر Authorization

- **Authentication:** تو کیستی؟ (Login، MFA، فدریشن)
- **Authorization:** حالا چه کار می‌توانی بکنی؟ (Policy)

هر دو لازم‌اند. MFA قوی با Policy بازِ Admin همچنان خطرناک است.

## ۱۲.۴ Least Privilege عملی

به‌جای:

> «Admin Full Access بده تا راه بیفتد»

بگویید:

> اپ فقط `s3:GetObject` روی این Bucket مشخص.

مراحل عملی:

1. حداقل عمل لازم را لیست کنید؛
2. Resource را محدود کنید (ARN/ID مشخص)؛
3. Conditon بگذارید اگر ممکن است (IP، MFA، زمان، Tag)؛
4. در Logها استفاده واقعی را ببینید و اضافه/کم کنید.

## ۱۲.۵ ضدالگوهای مرگبار

- یک Access Key روی لپ‌تاپ همهٔ تیم؛
- Policy با `*` روی `*` «موقت» که ماندگار شد؛
- روشن کردن VM با کلید Admin داخل User Data؛
- به اشتراک گذاشتن کاربر Console؛
- فراموش کردن Revoke بعد از خروج همکار یا اتمام CI.

## ۱۲.۶ انسان، ماشین، Pipeline

| فاعل | الگوی بهتر |
|------|------------|
| توسعه‌دهنده | SSO + Role کوتاه‌عمر |
| VM/Container | Instance Role / Workload Identity |
| CI/CD | OIDC Federation به Cloud Role |
| اسکریپت لپ‌تاپ | حتی‌الامکان همان SSO؛ وگرنه کلید محدود و چرخش‌پذیر |

## ۱۲.۷ Audit و Visibility

IAM بدون لاگ مثل دوربین خاموش است:

- چه کسی Role حساس فرض کرد؟
- کدام کلید قدیمی هنوز استفاده می‌شود؟
- کدام Policy جدید دسترسی Admin داده؟

CloudTrail / Activity Log و مشابه را از روز اول خاموش نگذارید.

## ۱۲.۸ تمرین سناریو

سناریو: یک Function باید عکس را از Bucket بخواند و Thumbnail بسازد.

- هویت Function: Role مخصوص
- اجازه: خواندن Bucket ورودی + نوشتن Bucket خروجی
- نه: دسترسی به همهٔ Bucketها، نه IAM Admin، نه حذف حساب

این همان عضلهٔ IAM است که بعداً در امنیت پیشرفته گسترش می‌یابد.

---

**قبلی:** [۱۱. شبکهٔ مجازی](11-virtual-networks-vpc.md) · **بعدی:** [۱۳. دیتابیس مدیریت‌شده](13-managed-databases.md)
