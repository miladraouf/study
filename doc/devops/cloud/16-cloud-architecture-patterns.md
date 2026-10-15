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

# ۱۶. الگوهای معماری ابری

**هدف یادگیری:** چند الگوی ثابت طراحی را بشناسید تا هر مسئله را از صفر اختراع نکنید.

**پیش‌نیاز:** سطح Intermediate (به‌ویژه ۱۱ تا ۱۵)

**خروجی پایان فصل:** برای یک محصول مشخص بگویید Monolith روی PaaS کافی است یا به Event-Driven / Multi-AZ نیاز دارید.

---

## ۱۶.۱ معماری یعنی Trade-off آگاهانه

معماری خوب لزوماً پیچیده‌ترین نیست. معماری خوب:

- نیاز فعلی را پوشش می‌دهد؛
- مسیر رشد منطقی دارد؛
- هزینه و عملیات را می‌فهمد؛
- نقاط شکست را صریح می‌کند.

## ۱۶.۲ الگوی ۱: سه لایه کلاسیک (N-Tier)

```text
Client → Load Balancer → App Tier → Database Tier
                 ↘ Object Storage برای فایل
```

- مناسب: اکثر وب/APIهای تجاری در شروع
- افزودنی مهم Cloud: Multi-AZ، Managed DB، Auto Scaling

## ۱۶.۳ الگوی ۲: Monolith ماژولار روی Cloud

یک Deploy واحد، ماژول‌های داخلی تمیز.

مزایا: سادگی Debug، تراکنش ساده‌تر، هزینهٔ کمتر Ops.  
چه زمانی بشکنید؟ وقتی تیم‌ها و Scale مستقل واقعاً درد می‌سازند — نه وقتی فقط کلمهٔ Microservices مد شده.

## ۱۶.۴ الگوی ۳: Microservices

چند سرویس مستقل با API/Event، Deploy جدا، احتمالاً دیتابیس جدا (یا حداقل Schema جدا).

هزینهٔ پنهان: مشاهده‌پذیری توزیع‌شده، نسخه‌بندی قرارداد، تست یکپارچه، مالکیت داده، Latency شبکه.

قانون: **اول مرز دامنه را بفهمید؛ بعد سرویس ببرید.**

## ۱۶.۵ الگوی ۴: Event-Driven

به‌جای فراخوانی همزمان همه‌چیز، رویداد منتشر می‌شود و مصرف‌کننده‌ها واکنش می‌دهند.

خوب برای: پردازش ناهمگام، جداسازی سیستم‌ها، پیک‌های ناگهانی.  
سخت برای: تراکنش توزیع‌شده، تجربهٔ کاربری که نتیجه را فوری می‌خواهد (مگر UI هوشمند طراحی شود).

مفاهیم کلیدی: Queue در برابر Pub/Sub، Retry، DLQ (Dead Letter Queue)، Idempotency، Ordering.

## ۱۶.۶ الگوی ۵: CQRS و خواندن مقیاس‌پذیر (در حد آگاهی)

جدا کردن مسیر Write و Read وقتی بار خواندن خیلی متفاوت است. همراه Cache و Replica خواندنی. برای شروع اکثر محصولات لازم نیست؛ وقتی درد خواندن آمد وارد شوید.

## ۱۶.۷ الگوی ۶: Strangler Fig برای مهاجرت

سیستم قدیمی On-Prem را یک‌شبه بازننویسید؟ معمولاً شکست می‌خورد.

به‌جای آن:

1. Facade/Proxy جلوی سیستم قدیم؛
2. قابلیت‌های جدید را یکی‌یکی روی Cloud بسازید؛
3. ترافیک را تدریجی قطع کنید؛
4. قطعهٔ قدیمی را بازنشسته کنید.

## ۱۶.۸ الگوی ۷: Multi-AZ و بعد Multi-Region

- **Multi-AZ:** پیش‌فرض Production جدی در یک Region
- **Multi-Region Active-Passive:** DR
- **Active-Active:** پیچیده؛ Conflict داده و Latency را جدی بگیرید

از آخر شروع نکنید.

## ۱۶.۹ چک‌لیست انتخاب الگو

| سؤال | اگر بله… |
|------|----------|
| تیم کوچک و محصول اولیه؟ | N-Tier / Monolith ماژولار |
| پردازش پس‌زمینه زیاد؟ | Event-Driven اضافه کنید |
| نیاز به Deploy مستقل چند تیم؟ | Microservices تدریجی |
| مهاجرت از سیستم قدیم؟ | Strangler |
| SLA بالا در یک کشور؟ | Multi-AZ (+ Backup تست‌شده) |
| تحمل از دست رفتن یک کشور/Region؟ | Multi-Region با هزینهٔ مشخص |

## ۱۶.۱۰ ضدالگوهای معماری ابری

- Distributed Monolith: سرویس‌های جدا که بدون هم Deploy نمی‌شوند؛
- Chatty services: ده‌ها Call همزمان برای یک کلیک کاربر؛
- Shared DB بزرگ بین همهٔ سرویس‌ها بدون قرارداد؛
- «همه‌چیز Serverless» یا «همه‌چیز Kubernetes» بدون معیار؛
- نادیده گرفتن هزینهٔ Egress در طراحی داده.

---

**قبلی:** [۱۵. Serverless](15-serverless-and-managed-services.md) · **بعدی:** [۱۷. امنیت عمیق](17-security-and-shared-responsibility.md)
