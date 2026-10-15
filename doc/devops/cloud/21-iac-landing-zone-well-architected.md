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

# ۲۱. IaC، Landing Zone و Well-Architected

**هدف یادگیری:** محیط Cloud را تکرارپذیر، قابل بازبینی و هم‌راستا با چارچوب کیفیت طراحی کنید.

**پیش‌نیاز:** سطح Advanced و آشنایی با Git

**خروجی پایان فصل:** تفاوت کلیک Console با IaC را بگویید، اسکلت یک Landing Zone را توصیف کنید، و با لنز Well-Architected یک سیستم را نقد کنید.

---

## ۲۱.۱ Infrastructure as Code (IaC)

به‌جای ساخت دستی منابع، وضعیت مطلوب زیرساخت را در فایل‌های نسخه‌بندی‌شده توصیف می‌کنید و ابزار آن را اعمال می‌کند.

مزایا:

- تکرارپذیری Dev/Stage/Prod؛
- Review در Pull Request؛
- تاریخچه و Rollback بهتر؛
- کاهش «برف‌دانه‌ای» بودن محیطها.

ابزارهای رایج: Terraform / OpenTofu، Pulumi، CloudFormation، Bicep، Deployment Manager، و همچنین رویکرد GitOps.

قانون عملی Expert:

> اگر ساختنش بیش از یک‌بار ارزش دارد، کدش کنید. اگر Production است، تقریباً همیشه کدش کنید.

## ۲۱.۲ State و خطرهای IaC

- State فایل/Backend می‌گوید واقعیت قبلی چه بوده؛ محافظتش مثل Secret مهم است؛
- تغییر دستی کنار IaC → Drift؛
- `apply` بدون Plan/Review در Prod خطرناک است؛
- Secret را داخل کد IaC Commit نکنید؛ از تزریق امن استفاده کنید.

جریان سالم:

```text
کد → Plan → Review → Apply → مشاهده → Commit ماژول‌های مشترک
```

## ۲۱.۳ Landing Zone چیست؟

Landing Zone اسکلت استاندارد ورود سازمان به Cloud است؛ قبل از اینکه هر تیم برای خودش هرج‌ومرج بسازد.

اجزای معمول:

| جزء | نقش |
|-----|-----|
| ساختار حساب/Subscription | جداسازی Prod / Non-Prod / Shared |
| هویت مرکزی | SSO، نقش‌های استاندارد |
| شبکهٔ پایه | Hub-and-Spoke یا معادل |
| Guardrail | Policy منع Bucket عمومی، Region محدود و … |
| لاگ مرکزی | Audit و امنیت |
| Billing و Tag Policy | مالکیت هزینه |
| الگوی Deploy | Pipeline و ماژول‌های آماده |

بدون Landing Zone، هر پروژه چرخ امنیت و شبکه را از نو اختراع می‌کند — و معمولاً بدتر.

## ۲۱.۴ Well-Architected به‌عنوان لنز نقد

چارچوب‌های Providerها (مثل AWS Well-Architected) معمولاً روی این ستون‌ها می‌چرخند:

1. Operational Excellence
2. Security
3. Reliability
4. Performance Efficiency
5. Cost Optimization
6. Sustainability (در نسخه‌های جدیدتر)

روش استفادهٔ Expert: برای هر سیستم حیاتی، هر ستون را با سؤال‌های مشخص مرور کنید و ریسک‌ها را لیست کنید — نه اینکه مدرک جشن بگیرید.

نمونه سؤال:

- Security: کلید بلندعمر داریم؟ تفکیک Prod چگونه است؟
- Reliability: RTO/RPO مکتوب و تست‌شده است؟
- Cost: Owner هزینه کیست؟ Idle دیده می‌شود؟
- Ops: Deploy یک‌دست و قابل Rollback است؟

## ۲۱.۵ ماژول‌ها و پلتفرم داخلی

در سطح سازمانی، تیم Platform ماژول‌های طلایی می‌سازد:

- VPC استاندارد؛
- الگوی سرویس وب + DB؛
- Observability پیش‌فرض؛
- Policyهای امنیتی.

تیم‌های محصول روی این بستر «خودخدمت» می‌کنند؛ آزادی در منطق کسب‌وکار، محدودیت در هرج‌ومرج زیرساختی.

## ۲۱.۶ مسیر بلوغ پیشنهادی

1. همه چیز دستی (یادگیری)
2. اسکریپت/CLI تکراری
3. IaC برای یک پروژه
4. ماژول‌های مشترک
5. Landing Zone + Guardrail
6. اندازه‌گیری مستمر با Well-Architected / Scorecard

از پلهٔ ۶ شروع نکنید اگر هنوز پلهٔ ۳ را ندارید.

---

**قبلی:** [۲۰. Observability](20-observability-and-operations.md) · **بعدی:** [۲۲. آزمایشگاه‌ها](22-hands-on-labs.md)
