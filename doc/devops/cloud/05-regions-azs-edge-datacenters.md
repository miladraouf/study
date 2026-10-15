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

# ۵. نقشهٔ فیزیکی: Region، AZ، Edge و Data Center

**هدف یادگیری:** بفهمید منابع Cloud روی چه جغرافیایی سوارند و انتخاب Region چرا مهم است.

**پیش‌نیاز:** [فصل ۱](01-what-cloud-is-and-is-not.md) و [فصل ۴](04-deployment-models.md)

**خروجی پایان فصل:** برای یک اپ با کاربران مشخص، Region منطقی پیشنهاد دهید و فرق AZ با Region را توضیح دهید.

---

## ۵.۱ پشت API هنوز ساختمان و کابل است

وقتی در Console یک VM می‌سازید، جادو رخ نمی‌دهد: درخواست شما به یکی از Data Centerهای Provider می‌رود، روی سرور واقعی (یا مجموعهٔ سرورها) ظرفیت رزرو می‌شود، و شبکه شما را به اینترنت یا شبکهٔ خصوصی وصل می‌کند.

مدل ذهنی لایه‌ای:

```text
Edge / CDN  (نزدیک کاربر)
    ↑
Region (مثلاً eu-west یا me-central)
    ↑
Availability Zone ها (چند Data Center جدا در همان منطقه)
    ↑
Rack / Server / Disk
```

## ۵.۲ Region چیست؟

Region یک محدودهٔ جغرافیایی مستقل برای استقرار منابع است (مثلاً Frankfurt، Bahrain، Virginia).

چرا مهم است؟

- **Latency:** کاربر تهران به Region نزدیک‌تر معمولاً پاسخ سریع‌تری می‌گیرد؛
- **Data Residency:** بعضی قوانین می‌گویند داده باید در کشور/اتحادیه بماند؛
- **قیمت و تنوع سرویس:** همهٔ سرویس‌ها در همهٔ Regionها یکسان نیستند؛
- **بلایای منطقه‌ای:** زلزله/قطع برق گسترده روی یک Region اثر می‌گذارد.

قانون ساده: **پیش‌فرض، Region را نزدیک کاربر و مطابق قانون داده انتخاب کنید؛ بعد به سرویس و قیمت نگاه کنید.**

## ۵.۳ Availability Zone (AZ) چیست؟

داخل یک Region معمولاً چند AZ وجود دارد: هر AZ یک یا چند Data Center با برق، شبکه و خنک‌کنندهٔ جدا است که طوری طراحی شده‌اند یک خرابی محلی همه را نگیرد.

هدف AZ:

- اگر یک AZ از دست برود، سرویس در AZهای دیگر Region زنده بماند (اگر شما Multi-AZ طراحی کرده باشید).

نکتهٔ حیاتی: **ساخت یک VM در یک AZ ≠ High Availability خودکار.** شما باید صریحاً Multi-AZ طراحی کنید (مثلاً دو Instance پشت Load Balancer + دیتابیس Multi-AZ).

## ۵.۴ Edge و CDN

Edge یعنی نقاط نزدیک‌تر به کاربر برای محتوای ایستا یا منطق سبک (CDN، DNS نزدیک، بعضی Serverless Edge).

مثال ذهنی:

- عکس و JS سایت از Edge کش می‌شود؛
- منطق اصلی و دیتابیس در Region اصلی می‌ماند.

Edge جایگزین معماری درست Region/AZ نیست؛ مکمل کاهش Latency برای محتوای مناسب است.

## ۵.۵ مفاهیم همراه

| واژه | معنی |
|------|------|
| Latency | تأخیر رفت‌وبرگشت شبکه |
| Bandwidth | ظرفیت انتقال داده |
| Ingress / Egress | ورود داده به Cloud / خروج داده (خروج اغلب گران‌تر است) |
| Data Residency | داده از نظر قانونی کجا باید بماند |
| Sovereignty | کنترل حاکمیتی روی داده و پردازش |
| Failover | جابه‌جایی خودکار/دستی به ظرفیت سالم |

## ۵.۶ الگوی استقرار از ساده تا مقاوم

1. **Single AZ:** ارزان و ساده؛ مناسب Dev/Test؛ برای Production حساس ضعیف است.
2. **Multi-AZ در یک Region:** استاندارد رایج Production.
3. **Multi-Region:** برای DR جغرافیایی یا کاربران جهانی؛ پیچیده‌تر (Replication داده، Conflict، هزینه).

هر پله هزینه و پیچیدگی را بالا می‌برد. از همان اول Multi-Region نسازید مگر نیاز واقعی دارید.

## ۵.۷ آزمایش فکری

اپ بانک با الزام نگهداری داده در یک کشور خاص و کاربران همان کشور:

- Region خارج از کشور؟ معمولاً رد.
- یک AZ کافی است؟ برای Production جدی معمولاً خیر.
- CDN برای صفحهٔ ورود؟ بله برای Static؛ دادهٔ حساب کاربری روی Edge عمومی؟ خیر.

## ۵.۸ جمع‌بندی سطح Foundations

تا اینجا باید بتوانید بگویید:

- Cloud اجارهٔ On-Demand است، نه لزوماً غیرمتمرکز؛
- On-Prem و Cloud هر کدام Trade-off دارند؛
- IaaS/PaaS/SaaS طیف کنترل‌اند؛
- Public/Private/Hybrid جای استقرار را مشخص می‌کنند؛
- Region/AZ نقشهٔ فیزیکی تحمل خرابی و Latencyاند.

---

**قبلی:** [۴. مدل‌های استقرار](04-deployment-models.md) · **بعدی:** [۶. حساب و Billing](06-accounts-billing-and-cost-mindset.md)
