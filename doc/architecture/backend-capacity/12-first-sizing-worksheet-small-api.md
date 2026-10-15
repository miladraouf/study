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

# ۱۲. برگهٔ سایز اولیه برای یک API کوچک

**هدف یادگیری:** همهٔ فصل‌های Daily Use را در یک برگهٔ یک‌صفحه‌ای جمع کنید تا برای سرویس واقعی عدد اولیه بدهید.

**پیش‌نیاز:** فصل‌های [۶](06-anatomy-of-a-backend-request.md) تا [۱۱](11-database-as-hardware-consumer.md)

**خروجی پایان فصل:** یک Worksheet پرشده برای نمونهٔ «API سفارش کوچک» دارید که می‌توانید برای پروژهٔ خودتان کپی کنید.

**قبلی:** [فصل ۱۱](11-database-as-hardware-consumer.md) | **بعدی:** [فصل ۱۳ — Metric](13-measure-before-guess-metrics.md)

---

## ۱۲.۱ این برگه چیست و چه نیست

هست: تخمین نسخهٔ ۰ برای خرید یا انتخاب Flavor ماشین، قبل از Production.

نیست: تضمین SLO، جایگزین Load Test، یا عدد نهایی دیتابیس سازمانی.

بعد از پر کردن: [فصل ۱۳](13-measure-before-guess-metrics.md) به بعد را برای باطل کردن حدس بخوانید.

## ۱۲.۲ قالب خالی

کپی کنید و پر کنید.

```text
نام سرویس:
افق Peak (الان / ۶ ماه):
سناریوی غالب:  [ ] خواندن  [ ] نوشتن تراکنشی  [ ] گزارش  [ ] مخلوط

--- ترافیک ---
DAU یا درخواست/روز:
ضریب Peak نسبت به میانگین:
Peak RPS کل:
Latency هدف p99 (ms):
Concurrency ≈ RPS × Latency_s:

--- برنامه ---
زبان / Runtime:
Baseline RSS بعد از Warmup:
Heap Max (اگر JVM):
Cache داخل Process (سقف):
vCPU از RPS × T_cpu / 0.7:
Thread Pool:
Connection Pool به DB:

--- دیتابیس ---
Query/Request متوسط:
QPS read / write:
مدت اشغال Connection:
Working Set گرم تخمینی:
Disk رشد ۱۲ ماه:
IOPS نوشتن حساس؟ بله/خیر

--- شبکه ---
اندازهٔ Request / Response:
Mbps تقریبی:
RTT به DB:

--- ماشین پیشنهادی (نسخهٔ ۰) ---
API:  vCPU / RAM / Disk
DB:   vCPU / RAM / Disk نوع
Headroom CPU و RAM نوشته شد؟
فرض‌هایی که باید با Test بمیرد:
```

## ۱۲.۳ نمونهٔ پرشده: API سفارش کوچک

فرض محصول: فروشگاه داخلی، حدود ۵۰۰۰ کاربر روز، اوج ظهر.

**ترافیک** (روش کامل [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md)):

- ۱۵٬۰۰۰ Request API در روز کاری؛
- روز ≈ ۲۸۸۰۰ ثانیه مفید اگر فقط ۸ ساعت گرم باشد → میانگین ≈ ۰.۵ RPS در ساعت خاموش و بالاتر در ساعت کار؛
- اوج ظهر ۴× میانگین ساعت کار. ساعت کار ۸h با ۸۰٪ ترافیک: میانگین ساعت کار ≈ ۱۵۰۰۰ / (۸×۳۶۰۰) ≈ ۰.۵۲؛ این خیلی کم است — پس فرض را واقعی‌تر کنیم.

فرض بهتر از محصول: در اوج ۵۰۰ نفر فعال، هر کدام هر ۱۰ ثانیه یک API → ۵۰ RPS. ضریب ایمنی ۲ → **Peak طراحی = ۱۰۰ RPS**.

p99 هدف ۳۰۰ms؛ برای Concurrency از p50 فرضی ۱۰۰ms استفاده کنید نه از p99 (وگرنه Pool را بیش‌ازحد باد می‌کنید):

```text
C ≈ 100 × 0.10 = 10
```

**برنامه:** Spring Boot.

- Baseline بعد از Warmup اندازه‌گیری‌نشده → حدس ۰.۸GB، باید اندازه گرفته شود؛
- Cache سقف ۰.۲GB؛
- Live ناچیز؛
- RAM_app ≈ (0.8+0.2)×1.4 ≈ 1.4GB → کانتینر **۲GiB**؛
- `-Xmx=1g`؛
- T_cpu حدس ۳ms: vCPU ≈ (100×0.003)/0.7 ≈ 0.4 → **۲ vCPU** (حداقل عملی).

**دیتابیس:**

- Query/Request ≈ ۴ → QPS ≈ ۴۰۰؛
- ۱۰٪ نوشتن → ۴۰ QPS write؛
- T_hold ≈ ۵۰ms → C_db ≈ ۱۰۰×۰.۰۵ = ۵ → Pool **۲۰** (Headroom + چند Instance)؛
- Working Set گرم: کاتالوگ و سفارش‌های اخیر ≈ ۸GB → RAM دیتابیس **۱۶GB** شروع (Buffer + OS + Headroom)؛
- SSD با IOPS پایدار چند هزار؛ WAL محلی.

**شبکه:** Response متوسط ۸KB → ۱۰۰×۸×۸/۱۰۰۰ ≈ ۶Mbps — لینک مسئله نیست.

**ماشین نسخهٔ ۰:**

| نقش | Flavor |
|-----|--------|
| API (یک Instance) | 2 vCPU، 2GiB RAM، دیسک کوچک |
| PostgreSQL جدا | 4 vCPU، 16GiB، SSD |
| اگر بودجه یکی است | ۸ vCPU / ۲۴GiB با تقسیم صریح؛ DB را گرسنه نگذارید |

فرضی که باید بمیرد: Query/Request واقعاً ۴ است نه ۴۰؛ Working Set ۸GB است نه ۸۰GB؛ Peak ۱۰۰ RPS است نه ۸۰۰ در کمپین.

## ۱۲.۴ اگر همه چیز روی لپ‌تاپ/یک VM است

برای Development: ۱–۲ vCPU و ۲–۴GiB کل کافی است چون Peak واقعی نیست.

برای Demo با ۱۰ کاربر همزمان: هنوز برگه را پر کنید؛ اعداد کوچک می‌مانند. خطر وقتی است که Demo را به Production بدون عوض کردن فرض Peak ببرید.

## ۱۲.۵ خطاهای پر کردن برگه

- Peak را برابر میانگین روز گذاشتن؛
- Latency هدف p99 را در Little's Law به‌جای میانگین مؤثر گذاشتن بدون فهم صف؛
- جمع کردن RAM API و DB و فراموش کردن OS؛
- Pool برابر ۵۰۰ «برای احتیاط» — دیتابیس را می‌کشد؛
- ننوشتن فرض‌هایی که باید با متریک عوض شوند.

## ۱۲.۶ قدم بعدی

برگه را کنار دست بگذارید. [فصل ۱۳](13-measure-before-guess-metrics.md) می‌گوید کدام نمودار هر خانه را جایگزین می‌کند. تا آن نمودار نباشد، عدد را با مداد بنویسید.

---

**جمع‌بندی:** سایز اولیه یعنی ترافیک Peak، بودجهٔ هر Request، RAM جمع‌پذیر، vCPU از T_cpu، QPS و Pool از Concurrency، Working Set برای RAM دیتابیس. نمونهٔ سفارش: API کوچک، دیتابیس با RAM بیشتر. بدون اندازه‌گیری، نسخهٔ ۰ است.

**قبلی:** [فصل ۱۱](11-database-as-hardware-consumer.md) | **بعدی:** [فصل ۱۳ — Metric](13-measure-before-guess-metrics.md)
