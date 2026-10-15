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

# ۱۹. اشتباهات رایج سایزبندی

**هدف یادگیری:** دام‌هایی را بشناسید که برگهٔ درست را در عمل خراب می‌کنند؛ قبل از Advanced، مسیر غلط را ببندید.

**پیش‌نیاز:** فصل‌های [۱۲](12-first-sizing-worksheet-small-api.md) تا [۱۸](18-caching-queues-and-hardware-multipliers.md)

**خروجی پایان فصل:** برای هر دام یک علامت تشخیص و یک حرکت اصلاحی می‌گویید.

**قبلی:** [فصل ۱۸](18-caching-queues-and-hardware-multipliers.md) | **بعدی:** [فصل ۲۰ — فرآیند Capacity Planning](20-capacity-planning-slo-headroom-growth.md)

---

## ۱۹.۱ سایز از روی میانگین روز

علامت: شب آرام، ظهر Timeout. اصلاح: Peak ساعت گرم و سناریوی رویداد ([فصل ۱۴](14-estimating-traffic-dau-peak-rps.md)).

## ۱۹.۲ RAM بیشتر برای Query بدون Index

علامت: CPU و IOPS دیتابیس بالا، hit_ratio پایین روی Scan. اصلاح: طرح Query؛ RAM فقط اگر Working Set واقعاً بزرگ و مفید است.

## ۱۹.۳ `-Xmx` برابر RAM ماشین یا Limit کانتینر

علامت: OOM Killer با Heap نه پر. اصلاح: Native + OS ([فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md)).

## ۱۹.۴ Connection Pool برابر تعداد کاربر

علامت: هزار Connection، CPU دیتابیس ۱۰۰٪، p99 بد. اصلاح: Little's Law، سقف جمع Instanceها ([فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md)).

## ۱۹.۵ API و DB روی یک جعبه بدون بودجهٔ جدا

علامت: GC جاوا، ناگهان IO دیتابیس. اصلاح: تقسیم صریح یا جداسازی ([فصل ۲۴](24-multi-process-machines-and-shared-resources.md)).

## ۱۹.۶ Load Test با GET سلامت

علامت: Test سبز، Production قرمز روی Checkout. اصلاح: سناریوی واقعی Endpoint و Payload ([فصل ۲۱](21-load-testing-and-reading-results.md)).

## ۱۹.۷ اعتماد به Burst دیسک/CPU کلود

علامت: ۱۰ دقیقه عالی، بعد پایدار بد. اصلاح: سقف Baseline نه Credit ([فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)).

## ۱۹.۸ لاگ Debug در Production

علامت: Disk و CPU هم‌زمان با ترافیک. اصلاح: سطح لاگ و Retention ([فصل ۹](09-disk-iops-storage-and-logs.md)).

## ۱۹.۹ Cache بدون سقف و بدون سناریوی Miss

علامت: رشد RSS یا سقوط دیتابیس بعد از Flush. اصلاح: سقف، TTL، Warmup ([فصل ۱۸](18-caching-queues-and-hardware-multipliers.md)).

## ۱۹.۱۰ Timeout بلند + Retry بی‌سقف

علامت: حادثهٔ Downstream، RAM و Thread خودتان تمام. اصلاح: Timeout کوتاه، backoff، سقف Retry.

## ۱۹.۱۱ گزارش روی Primary در ظهر

علامت: OLTP ناگهان Scan. اصلاح: Replica، زمان‌بندی، محدودیت Pool گزارش.

## ۱۹.۱۲ «کاربر همزمان» به‌جای RPS

علامت: جلسهٔ فروش ۵۰۰۰ کاربر، ماشین برای ۵۰۰۰ Thread. اصلاح: نرخ کلیک × Latency ([فصل ۵](05-units-rps-qps-iops-and-concurrency.md)).

## ۱۹.۱۳ Headroom صفر

علامت: Utilization ۷۰٪ در Test، ۹۵٪ در واقعیت با کرالر و Backup. اصلاح: ضریب ۲۰–۵۰٪ و دیدن Jobهای پس‌زمینه.

## ۱۹.۱۴ یک عدد برای همیشه

علامت: رشد داده ۱۲ ماه، همان VM سال قبل. اصلاح: فرآیند دوره‌ای ([فصل ۲۰](20-capacity-planning-slo-headroom-growth.md)).

## ۱۹.۱۵ جدول جیبی

| اگر این را شنیدید | بپرسید |
|-------------------|--------|
| ۱۶ گیگ بگذار | RSS کدام Process در Peak؟ |
| دیتابیس ضعیف است | QPS، p99 Query، hit_ratio، قفل؟ |
| Scale کنیم | کدام منبع Saturation دارد؟ |
| Pool را زیاد کنیم | DB CPU آزاد است یا قفل؟ |
| Redis می‌گذاریم | hit در رویداد و اندازهٔ RAM Redis؟ |

---

**جمع‌بندی:** بیشتر شکست‌های ظرفیت، سخت‌افزار کم نیست — واحد غلط، Pool بی‌سقف، Test غیرواقعی، یا منبع اشتباه است. قبل از خرید، دام این فصل را روی برگه تیک بزنید.

**قبلی:** [فصل ۱۸](18-caching-queues-and-hardware-multipliers.md) | **بعدی:** [فصل ۲۰ — فرآیند Capacity Planning](20-capacity-planning-slo-headroom-growth.md)
