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

# ۲۸. سناریوهای کارشده: پرداخت، گزارش، چت

**هدف یادگیری:** سه الگوی واقعی را از صفر روی برگهٔ ظرفیت پیاده کنید تا ببینید سخت‌افزار از نوع کار می‌آید نه از «نام شرکت».

**پیش‌نیاز:** [فصل ۱۲](12-first-sizing-worksheet-small-api.md) و [فصل ۲۷](27-littles-law-queues-and-p99.md)

**خروجی پایان فصل:** برای پرداخت، گزارش ماهانه، و پیام‌رسانی، Peak، منبع غالب و Flavor اولیه می‌نویسید و می‌دانید چرا شبیه هم نیستند.

**قبلی:** [فصل ۲۷](27-littles-law-queues-and-p99.md) | **بعدی:** [فصل ۲۹ — معماری و سخت‌افزار](29-architecture-choices-that-change-hardware.md)

---

## ۲۸.۱ پرداخت / Checkout

**کار:** نوشتن تراکنشی، قفل موجودی یا Idempotency، چند Query، وابستگی درگاه.

فرض محصول: ۱۲۰ سفارش در دقیقه در اوج = ۲ RPS موفق Checkout. قیف قبل از پرداخت (سبد، موجودی) ۲۰× → حدود ۴۰ RPS خواندن + ۲ RPS نوشتن سنگین. کمپین ۵× → نوشتن ۱۰ RPS.

بودجهٔ یک Checkout: ۸ Query، T_hold برابر ۱۵۰ms به‌خاطر درگاه اگر غلط داخل تراکنش باشد؛ اگر درگاه بیرون باشد T_hold برابر ۴۰ms.

با طراحی درست (درگاه بیرون):

```text
C_db ≈ 10 × 0.04 = 0.4  →  Pool کوچک کافی است اگر فقط Checkout بود
قیف خواندن: 200 RPS × 3 Query = 600 QPS read
Working Set: SKU داغ + سبد؛ چند GB نه کل تاریخ
```

منبع غالب: **صحت و قفل و WAL**، نه RAM API. RAM API طبق فصل ۷ کوچک است. دیتابیس SSD با fsync خوب؛ Headroom برای Retry درگاه.

اگر درگاه داخل تراکنش بماند:

```text
T_hold ≈ 1–3s  →  C_db ≈ 10–30 فقط برای 10 RPS
قفل موجودی طولانی = صف کسب‌وکار
```

سخت‌افزار ۱۶ Core این را حل نمی‌کند. معماری [فصل ۲۹](29-architecture-choices-that-change-hardware.md).

ماشین نسخهٔ ۰: API ۲–۴ vCPU / ۲–۴GiB (چند Instance برای HA)؛ DB ۴–۸ vCPU / ۱۶–۳۲GiB SSD بسته به کاتالوگ؛ Pool جمع زیر ۵۰ مگر T_hold خراب باشد.

SLO: p99 Checkout سخت؛ گزارش را از این مسیر جدا کنید.

## ۲۸.۲ گزارش ماهانه / Export

**کار:** RPS پایین، هر Request گران، Scan، CPU سریالایز، Response بزرگ.

فرض: ۵۰ مدیر، هر کدام چند گزارش در ساعت اوج → ۲ RPS کافی است تا ماشین را بکشد اگر هر گزارش Seq Scan ۲۰GB باشد.

```text
λ کوچک، S بزرگ (۱۰–۱۲۰s)
L ≈ 2 × 30s = 60 گزارش هم‌زمان اگر همه ظهر بزنند → فاجعه
```

کنترل: صف Job، Concurrency برابر ۲ روی Replica، Stream به فایل، نه ۶۰ Scan روی Primary.

منبع غالب: **IOPS/Throughput خواندن + CPU + RAM Sort** روی Replica. API فقط Job می‌سازد: ۱ vCPU کافی است.

شبکه: CSV ۲۰۰MB × ۲ هم‌زمان = پهنا؛ بهتر Object Storage و لینک دانلود.

نسخهٔ ۰: Primary را دست نزنید. یک Replica ۸ vCPU / ۳۲GiB / دیسک Throughput-محور. Pool گزارش = ۲.

اشتباه: گذاشتن این Endpoint روی همان Thread Pool پرداخت.

## ۲۸.۳ چت / پیام لحظه‌ای

**کار:** CCU بالا، RPS پیام متوسط، Connection طولانی، Fan-out.

فرض: ۲۰٬۰۰۰ CCU، هر پیام به میانگین ۵ دریافت‌کننده، ۱۰٪ کاربران هر دقیقه پیام می‌دهند:

```text
پیام/دقیقه ≈ 2000 → ≈ 33 msg/s publish
Fan-out تحویل ≈ 33 × 5 = 165 msg/s
```

اگر هر تحویل HTTP جدا باشد اشتباه است؛ اتصال پایدار (WS) با بافر.

منبع غالب: **RAM و FD برای Connection**، CPU برای Fan-out، شبکه. دیتابیس اگر هر پیام INSERT همزمان با Fan-out باشد، WAL و QPS نوشتن ۳۳/s معمولاً آسان است مگر Presence هر ثانیه برای ۲۰k کاربر (۲۰k QPS!) — آن را TTL در Redis کنید نه سطر DB.

```text
RAM_conn ≈ 20000 × (چند KB تا چند ده KB بافر)
         ≈ 0.4–2GB فقط اتصال، به‌علاوهٔ Runtime
```

نسخهٔ ۰: چند Instance sticky یا Pub/Sub مشترک (Redis/NATS). DB برای تاریخچهٔ Async. Vertical روی یک جعبهٔ ۸GiB برای ۲۰k ممکن است؛ برای ۲۰۰k افقی + Broker.

SLO: Latency تحویل پیام؛ با Checkout قاطی نشود.

## ۲۸.۴ جدول مقایسه

| | پرداخت | گزارش | چت |
|--|--------|--------|-----|
| λ | متوسط قیف، کم نوشتن | خیلی کم | پیام متوسط، CCU زیاد |
| S | کوتاه اگر طراحی درست | خیلی بلند | کوتاه per msg |
| RAM API | کم | کم (اگر Job) | زیاد با CCU |
| RAM DB | Working Set SKU | Scan/Replica | کم اگر Presence جدا |
| Disk | WAL حساس | خواندن Sequential | کم |
| Pool | کوچک، مقدس | جدا و خیلی کوچک | DB جدا از سوکت |
| Scale | HA افقی API؛ قفل را افقی نکنید | صف + Replica | افقی اتصال |

## ۲۸.۵ تمرین شما

محصول خودتان را در یکی از این سه قالب بگذارید. اگر «همه با هم» است، **سه برگه** بنویسید نه یک Flavor متوسط که هر سه را بد سرو می‌کند.

---

**جمع‌بندی:** پرداخت یعنی قفل و WAL و T_hold. گزارش یعنی Scan کنترل‌شده روی Replica. چت یعنی Connection و Fan-out، نه QPS دیتابیس برای Presence. یک ماشین متوسط برای هر سه الگوی هم‌زمان معمولاً هر سه را خراب می‌کند.

**قبلی:** [فصل ۲۷](27-littles-law-queues-and-p99.md) | **بعدی:** [فصل ۲۹ — معماری و سخت‌افزار](29-architecture-choices-that-change-hardware.md)
