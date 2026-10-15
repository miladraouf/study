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

# ۱۳. قبل از حدس اندازه بگیرید: Metricهای لازم

**هدف یادگیری:** مجموعهٔ حداقلی نمودار را بشناسید که هر خانهٔ برگهٔ سایز را از حدس به عدد تبدیل می‌کند.

**پیش‌نیاز:** [فصل ۱۲](12-first-sizing-worksheet-small-api.md) و [فصل ۴](04-latency-throughput-utilization.md)

**خروجی پایان فصل:** یک داشبورد «ظرفیت» با متریک طلایی، منبع و دیتابیس تعریف می‌کنید؛ می‌دانید بدون کدام‌ها نباید ماشین بخرید.

**قبلی:** [فصل ۱۲](12-first-sizing-worksheet-small-api.md) | **بعدی:** [فصل ۱۴ — تخمین ترافیک](14-estimating-traffic-dau-peak-rps.md)

---

## ۱۳.۱ اندازه جایگزین حدس است نه مخالف مدل

مدل فصل‌های قبل می‌گوید چه را اندازه بگیرید. متریک بدون مدل کوه داده است. ترتیب درست:

```text
فرض روی کاغذ → متریک همان فرض → اصلاح برگه → دوباره Test
```

اگر فقط نمودار CPU دارید، RAM و QPS را هنوز حدس می‌زنید.

## ۱۳.۲ چهار لایهٔ متریک

| لایه | نمونه | برای چه خانه‌ای |
|------|--------|------------------|
| **طلایی کسب‌وکار** | RPS، Latency p50/p99، Error rate | ترافیک و SLO |
| **Runtime برنامه** | RSS، Heap، GC، Thread، Pool wait | RAM و CPU برنامه |
| **دیتابیس** | QPS، زمان Query، Connection، Cache hit، IOPS | برگهٔ DB |
| **ماشین / کانتینر** | CPU، Steal، Disk await، Network، Swap | سقف سخت‌افزار |

هر لایه بدون لایهٔ پایین‌تر «چرا کند شد» را جواب نمی‌دهد؛ بدون لایهٔ بالا «آیا کاربر فهمید» را نمی‌فهمید.

## ۱۳.۳ حداقل مجموعهٔ روز اول

اگر هیچ چیز ندارید، همین‌ها را روشن کنید:

1. RPS و Latency صدک‌دار روی Ingress یا APM؛
2. CPU و RSS کانتینر/Process؛
3. تعداد Connection فعال و زمان انتظار Pool؛
4. QPS و p95 Query (حتی از لاگ آهسته)؛
5. Swap و Disk پر بودن.

با این پنج گروه می‌توان Bottleneck را طبقه‌بندی کرد ([فصل ۲۶](26-finding-the-bottleneck.md)). بقیه (GC pause، Buffer hit ratio، NIC drop) هفتهٔ دوم است.

## ۱۳.۴ برچسب و پنجره

متریک بدون Label Endpoint، Instance و کد وضعیت میانگین دروغ می‌سازد. Health Check را جدا کنید.

پنجره: میانگین ۱ ساعته Peak پنج‌دقیقه‌ای را می‌شوید. برای ظرفیت، نمودار Peak با Resolution ۱ دقیقه یا بهتر لازم است.

Alert روی Utilization خام CPU کمتر از Saturation صف ارزش دارد. «CPU > ۹۰٪ برای ۱۰ دقیقه» مفید است؛ «CPU > ۵۰٪» نویز است.

## ۱۳.۵ منبع دادهٔ رایج

- **برنامه:** Micrometer، OpenTelemetry، Actuator، StatsD؛
- **ماشین:** Node exporter، CloudWatch، Azure Monitor، `vmstat`؛
- **دیتابیس:** `pg_stat_statements`، Performance Schema، slow query log؛
- **Load:** خروجی `k6` / JMeter در Test، نه به‌جای Production.

در JVM: Heap Used، GC pause، Thread count را از اول داشته باشید؛ RSS را از OS. هر دو لازم‌اند ([فصل ۳](03-process-virtual-memory-and-what-ram-means.md)).

## ۱۳.۶ همبستگی زمانی

وقتی p99 می‌پرد، همان دقیقه را در چهار لایه ببینید. اگر CPU آرام، Pool wait بالا، و `iowait` دیتابیس بالا است، RAM API را دو برابر نکنید.

این عادت از هر فرمول این مجموعه مهم‌تر است.

## ۱۳.۷ چیزی که نباید اندازه بگیرید به‌عنوان ظرفیت

- تعداد خط کد؛
- تعداد جدول؛
- «کاربر ثبت‌نام‌شده» بدون نرخ فعالیت؛
- CPU لپ‌تاپ Developer.

این‌ها ورودی محصول‌اند نه متریک ظرفیت.

---

**جمع‌بندی:** پنج گروه متریک روز اول: طلایی، RSS/CPU، Pool، QPS/زمان Query، Swap/Disk. مدل می‌گوید چه را ببینید؛ نمودار همان فرض را می‌کشد. بدون صدک و بدون Peak دقیق، هنوز در حال حدس‌اید.

**قبلی:** [فصل ۱۲](12-first-sizing-worksheet-small-api.md) | **بعدی:** [فصل ۱۴ — تخمین ترافیک](14-estimating-traffic-dau-peak-rps.md)
