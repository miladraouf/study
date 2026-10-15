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

# ۲۰. فرآیند Capacity Planning: SLO، Headroom و رشد

**هدف یادگیری:** سایزبندی را از یک برگهٔ یک‌باره به چرخهٔ قابل‌تکرار با هدف خدمت (SLO)، ذخیرهٔ اطمینان و پیش‌بینی رشد تبدیل کنید.

**پیش‌نیاز:** [فصل ۱۳](13-measure-before-guess-metrics.md) و [فصل ۱۹](19-everyday-sizing-mistakes.md)

**خروجی پایان فصل:** برای یک سرویس SLO ظرفیتی می‌نویسید، Headroom را عدد می‌کنید، و تقویم بازبینی ظرفیت دارید.

**قبلی:** [فصل ۱۹](19-everyday-sizing-mistakes.md) | **بعدی:** [فصل ۲۱ — Load Test](21-load-testing-and-reading-results.md)

---

## ۲۰.۱ ظرفیت بدون هدف، خرید است نه مهندسی

جملهٔ کامل:

> خدمت X در سناریوی Y، در Peak برابر R، باید SLOی S را با Error Budget E نگه دارد؛ منابع فعلی با Headroom H تا افق T کافی‌اند یا نیستند.

بدون SLO، «کافی» یعنی حس Dashboard.

## ۲۰.۲ SLO مرتبط با ظرفیت

نمونه‌های مفید:

- p99 Latency `POST /checkout` < ۴۰۰ms در ماه، به‌جز نگهداری اعلام‌شده؛
- نرخ ۵xx < ۰.۱٪ Request؛
- Lag صف سفارش < ۶۰s در ۹۹٪ دقایق.

SLOی «CPU < ۷۰٪» هدف کاربر نیست؛ **شاخص داخلی** است. از آن برای هشدار ظرفیت استفاده کنید، نه به‌جای SLO.

Error Budget می‌گوید چقدر حق دارید در رویداد از SLO خارج شوید. اگر بودجه صفر است، باید برای رویداد سخت‌افزار یا صف از قبل رزرو کنید.

## ۲۰.۳ Headroom یعنی چه

Headroom فاصلهٔ Peak واقعی تا سقف درد است (جایی که SLO می‌شکند، نه ۱۰۰٪ CPU).

منابع Headroom:

- Spike کوتاه بالاتر از Peak مدل؛
- GC، Checkpoint، Deploy، Backup؛
- کرالر، Retry، Incident Downstream؛
- رشد تا بازهٔ خرید بعدی.

ضریب رایج روی Peak مدل: **۱.۳ تا ۱.۵** برای سرویس بالغ با متریک خوب؛ **۱.۵ تا ۲** برای محصول جدید با فرض ضعیف. عدد را دینی نکنید؛ از نزدیکی به نقطهٔ شکست در Load Test بخوانید ([فصل ۲۱](21-load-testing-and-reading-results.md)).

Utilization هدف ۷۰٪ CPU در Peak مدل یعنی حدود ۳۰٪ Headroom روی آن منبع — اگر رابطهٔ Latency هنوز خطی باشد. نزدیک اشباع، ۳۰٪ Utilization باقی‌مانده دیگر ۳۰٪ RPS نیست ([فصل ۲۷](27-littles-law-queues-and-p99.md)).

## ۲۰.۴ چرخهٔ فصلی

```text
1. فرض ترافیک و سناریو (فصل ۱۴)
2. مدل منبع (برگهٔ ۱۲ + ۱۵ و ۱۶)
3. اندازه‌گیری Production
4. Load Test تا نقطهٔ شکست
5. مقایسه با SLO و Headroom
6. خرید / Scale / بهینه‌سازی کد
7. بازبینی در تقویم یا بعد از رشد داده
```

بهینه‌سازی کد (Index، N+1) را قبل از خرید بزرگ انجام دهید اگر ارزان‌تر است. خرید را وقتی نقطهٔ شکست نزدیک SLO است انجام دهید نه وقتی نمودار «زشت» است.

## ۲۰.۵ رشد را جدا مدل کنید

دو رشد مختلف:

| نوع | اثر | مثال |
|-----|-----|------|
| ترافیک | RPS و QPS | کمپین، کاربر جدید |
| داده | Working Set، Disk، Backup | تاریخچهٔ سفارش |

ممکن است RPS ثابت بماند و دیتابیس به‌خاطر جدول ۲ برابر سنگین شود (Index بزرگ‌تر، Vacuum، گزارش). ظرفیت Disk و RAM دیتابیس را روی تقویم داده بگذارید نه فقط روی ترافیک ([فصل ۲۳](23-database-capacity-storage-replication-iops.md)).

افق: «تا کی این Flavor کافی است؟» را با نرخ رشد ماهانه بنویسید: مثلاً داده +۸٪/ماه → RAM Working Set را سه ماه دیگر بازبینی کن.

## ۲۰.۶ تصمیم سه‌راهی وقتی فاصله کم است

1. **کاهش کار** — Query، Payload، Cache، حذف N+1؛
2. **Scale منبع گلوگاه** — فقط همان ([فصل ۲۲](22-scaling-vertical-horizontal-saturation.md))؛
3. **شل کردن SLO یا پذیرش صف** — تصمیم محصول، نه پنهان.

ترکیب ۱ و ۲ رایج است. ۳ را بدون ثبت در SLO عوض نکنید.

## ۲۰.۷ خروجی جلسهٔ ظرفیت

یک صفحه:

- SLO و Peak هدف؛
- نقطهٔ شکست آخرین Test (RPS و منبع)؛
- Headroom فعلی؛
- تاریخ بازبینی؛
- فرض‌های در حال انقضا (مثلاً hit_ratio).

این صفحه را کنار برگهٔ فصل ۱۲ بگذارید.

---

**جمع‌بندی:** Capacity Planning چرخه است: SLO، مدل، اندازه‌گیری، Test تا شکست، Headroom، رشد ترافیک در برابر رشد داده. CPU٪ هدف کاربر نیست. وقتی فاصله کم است اول کار را کم کنید، بعد منبع درست را بزرگ کنید.

**قبلی:** [فصل ۱۹](19-everyday-sizing-mistakes.md) | **بعدی:** [فصل ۲۱ — Load Test](21-load-testing-and-reading-results.md)
