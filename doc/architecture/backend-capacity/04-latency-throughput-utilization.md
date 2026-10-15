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

# ۴. Latency، Throughput و Utilization

**هدف یادگیری:** سه عدد اصلی عملکرد را از هم جدا کنید؛ بفهمید چرا ماشین «۷۰٪ بیکار» می‌تواند از نظر کاربر مرده باشد، و چرا Throughput بالا با Latency بد هم‌زمان رخ می‌دهد.

**پیش‌نیاز:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md)

**خروجی پایان فصل:** برای یک API می‌گویید کدام را گارانتی می‌کنید (Latency یا Throughput)، Utilization را چطور می‌خوانید، و چرا میانگین دروغ می‌گوید.

**قبلی:** [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) | **بعدی:** [فصل ۵ — واحدها](05-units-rps-qps-iops-and-concurrency.md)

---

## ۴.۱ سه سؤال مختلف

| مفهوم | سؤال | واحد نمونه |
|--------|------|------------|
| **Latency** (تأخیر) | این یک کار چقدر طول کشید؟ | ms برای یک Request |
| **Throughput** (توان عملیاتی) | در یک ثانیه چند کار تمام شد؟ | RPS، QPS، MB/s |
| **Utilization** (بهره‌برداری) | چه کسری از منبع مشغول بود؟ | درصد CPU، درصد IOPS |

کاربر Latency را حس می‌کند. مدیر محصول Throughput را می‌خواهد («چند سفارش در دقیقه»). شما Utilization را می‌بینید تا بفهمید جا دارید یا نه. قاطی کردن این سه، علت سایز غلط است.

## ۴.۲ مثال عددی کوچک

یک Core، هر Request برابر ۱۰ms کار CPU خالص، بدون انتظار:

- Latency حداقل ≈ ۱۰ms؛
- Throughput سقف ≈ ۱۰۰۰ / ۱۰ = ۱۰۰ RPS روی آن Core؛
- اگر ۵۰ RPS بیاید، Utilization CPU ≈ ۵۰٪.

حالا همان Request، ۱۰ms CPU و ۹۰ms انتظار دیتابیس:

- Latency ≈ ۱۰۰ms (اگر صف نباشد)؛
- Throughput دیگر با آن یک Core محدود نیست؛ می‌توانید هم‌زمان چند Request منتظر داشته باشید؛
- CPU Utilization ممکن است ۱۰٪ بماند در حالی که کاربر ۱۰۰ms صبر می‌کند.

این همان تمایز CPU-bound و I/O-bound است که در [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) ابزار سایز می‌شود.

## ۴.۳ صف: جایی که Latency ناگهان می‌ترکد

تا وقتی نرخ ورود ≤ نرخ خدمت، Latency تقریباً برابر زمان خدمت است. وقتی ورود از خدمت بیشتر شود، صف ساخته می‌شود و Latency از «زمان کار» به «زمان کار + انتظار» تبدیل می‌شود.

```text
Latency ≈ زمان خدمت + زمان صف
```

Utilization نزدیک ۱۰۰٪ یعنی صف ناپایدار می‌شود: یک Spike کوچک، انتظار را چند برابر می‌کند. برای همین در Capacity Planning هدف Utilization صد در صد نیست. قانون سرانگشتی صف در [فصل ۲۷](27-littles-law-queues-and-p99.md).

حس عملی: دیتابیسی که میانگین Query برابر ۵ms است، در ۸۰٪ Utilization هنوز خوب است؛ در ۹۸٪ ممکن است p99 برابر ۲۰۰ms شود بدون اینکه Queryها «سنگین‌تر» شده باشند.

## ۴.۴ میانگین دروغ می‌گوید؛ صدک راست‌تر است

اگر ۹۹ Request برابر ۲۰ms و ۱ Request برابر ۲ ثانیه باشد:

- میانگین ≈ ۴۰ms (هنوز «خوب» به نظر می‌رسد)؛
- p50 (میانه) ≈ ۲۰ms؛
- p99 ≈ ۲s.

کاربر ناراضی همان یک درصد است — و در ترافیک واقعی اغلب همان مسیر Checkout، گزارش، یا قفل است. SLO را روی p95 یا p99 می‌نویسند نه روی میانگین. فرآیند در [فصل ۲۰](20-capacity-planning-slo-headroom-growth.md).

همیشه بپرسید: میانگین کدام پنجره؟ یک دقیقه؟ یک روز؟ میانگین یک روز Peak ظهر را می‌شوید.

## ۴.۵ Throughput را بدون تعریف کار نسنجید

«سیستم ۲۰۰۰ RPS می‌دهد» بی‌معنی است مگر کار مشخص باشد:

- GET سلامت با پاسخ ۱KB با POST پرداخت با ۶ Query فرق دارد؛
- Keep-Alive و TLS Handshake Throughput را عوض می‌کنند؛
- Payload ۱۰KB با ۱MB سقف Network را جابه‌جا می‌کند.

Throughput را همیشه با **سناریو** گزارش کنید: کدام Endpoint، کدام اندازه، کدام نسبت خواندن/نوشتن. برگهٔ سایز در [فصل ۱۲](12-first-sizing-worksheet-small-api.md) همین سناریو را اجباری می‌کند.

## ۴.۶ Utilization منبع به منبع

| منبع | Utilization مفید | دام |
|------|------------------|-----|
| CPU | درصد زمان غیر Idle؛ در VM به Steal نگاه کنید | ۱۰۰٪ یعنی صف Thread؛ برای I/O-bound ممکن است پایین باشد و باز سیستم بد باشد |
| RAM | RSS / ظرفیت؛ فشار Cache | پر بودن به‌خاطر Page Cache ≠ تمام شدن |
| Disk | IOPS یا Bandwidth نسبت به سقف دستگاه | فضای خالی زیاد با IOPS کم هم‌زمان ممکن است |
| Network | بیت در ثانیه نسبت به لینک | لینک خالی با RTT بد (فاصلهٔ جغرافیایی) |

Utilization پایین همهٔ منابع یعنی گلوگاه نرم‌افزاری است: Pool، قفل، Downstream، یا خود کد سریالی. این حالت در [فصل ۲۶](26-finding-the-bottleneck.md) جدا تشخیص داده می‌شود.

## ۴.۷ Saturation در برابر Utilization

Utilization می‌گوید چه کسری مشغول است. **Saturation** می‌گوید چقدر کار منتظر مانده (طول صف).

CPU برابر ۷۰٪ با صف صفر سالم است. CPU برابر ۷۰٪ با صف Runnable برابر ۵۰ یعنی زمان‌بندی در هم رفته. برای Disk، `avgqu-sz` یا await مهم‌تر از درصد Busy خام است.

ابزارها: `vmstat`، `iostat`، `ss`، متریک صف Application. خواندن عملی در [فصل ۱۳](13-measure-before-guess-metrics.md).

## ۴.۸ هدف طراحی را صریح کنید

قبل از خرید سخت‌افزار یک جمله بنویسید:

> در Peak برابر X RPS از سناریوی Y، p99 Latency کمتر از Z میلی‌ثانیه بماند، با Utilization CPU زیر ۷۰٪ و بدون Swap.

این جمله سه مفهوم این فصل را قفل می‌کند. بدون آن، هر Load Test «موفق» یا «شکست» تفسیرپذیر نیست.

---

**جمع‌بندی:** Latency حس کاربر است، Throughput ظرفیت کسب‌وکار، Utilization فاصله تا سقف منبع. صف نزدیک اشباع Latency را غیرخطی می‌کند. میانگین را برای SLO استفاده نکنید. Throughput بدون سناریو عدد تبلیغاتی است.

**قبلی:** [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) | **بعدی:** [فصل ۵ — واحدها](05-units-rps-qps-iops-and-concurrency.md)
