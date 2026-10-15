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

# ۲۶. پیدا کردن Bottleneck

**هدف یادگیری:** یک روش لایه‌به‌لایه برای نام‌بردن منبع محدودکننده داشته باشید تا درمان با «RAM اضافه» شروع نشود.

**پیش‌نیاز:** [فصل ۴](04-latency-throughput-utilization.md)، [فصل ۱۳](13-measure-before-guess-metrics.md)، [فصل ۲۱](21-load-testing-and-reading-results.md)

**خروجی پایان فصل:** در یک حادثه یا Test، با درخت تصمیم به یکی از: CPU، RAM، Disk، Network، Pool/قفل، یا کار سریالی می‌رسید.

**قبلی:** [فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md) | **بعدی:** [فصل ۲۷ — Little's Law](27-littles-law-queues-and-p99.md)

---

## ۲۶.۱ اصل: یک گلوگاه در هر لحظه

سیستم اشباع‌شده معمولاً یک منبع اول تمام می‌کند؛ بقیه صف می‌شوند. درمان منبع دوم وقت تلف کردن است.

سؤال: «کار اضافه اگر وارد شود، کجا منتظر می‌ماند؟»

## ۲۶.۲ درخت تصمیم سریع

شروع از علائم کاربر: Latency / Error / Kill.

**الف) Process مرده، OOM، Restart**  
→ RAM یا Limit کانتینر. Heap در برابر RSS ([فصل ۳](03-process-virtual-memory-and-what-ram-means.md)). Swap؟

**ب) زنده است، p99 بالا، Error Timeout**

1. CPU برنامه بالا؟ → محاسبه، GC، فشرده‌سازی. Profiler.
2. CPU پایین، Thread/VT زیاد Block؟ → Wait: DB، HTTP، Disk.
3. Pool acquire بالا؟ → Downstream یا اندازهٔ Pool در برابر C.
4. دیتابیس: CPU، `iowait`، قفل، slow query؟ → [فصل ۱۵](15-database-load-qps-working-set-indexes.md).
5. همه آرام سمت سرور، بد سمت کلاینت؟ → شبکه، LB، خود Generator.

**ج) Throughput سقف، Latency هنوز قابل قبول**  
→ نزدیک ظرفیت مفید؛ Headroom کم. منبع را از Utilization+Saturation ببینید.

**د) همهٔ منابع زیر ۵۰٪، Latency بد**  
→ قفل منطقی، سریالی بودن کد، RTT چت‌چت، یا وابستگی خارجی. سخت‌افزار را لمس نکنید تا این رد شود.

## ۲۶.۳ Saturation را از Utilization جدا ببینید

CPU ۶۰٪ با صف Runnable صفر ممکن است سالم باشد. Disk Busy ۴۰٪ با await برابر ۵۰ms گلوگاه است. متریک صف: `Load Average` در لینوکس (با تعداد Core تفسیر شود)، `await`، `pool.pending`، lag صف پیام.

Load Average برابر ۴۰ روی ۴ Core یعنی صف CPU؛ روی ۴۰ Core یعنی بیکار.

## ۲۶.۴ پروفایل کوتاه، نه بازنویسی از روی حس

- برنامه: JFR، pprof، py-spy — CPU در برابر Wall time (اگر Wall ≫ CPU، Wait است)؛
- DB: `EXPLAIN ANALYZE`، قفل، `pg_stat_activity`؛
- سیستم: `vmstat 1`، `iostat -xz 1`، `ss -s`.

Wall-clock بدون CPU یعنی I/O یا قفل. CPU بدون Throughput یعنی کار بیهوده (Scan، JSON چاق).

## ۲۶.۵ تغییر یک متغیر

بعد از فرض، **یک** چیز عوض کنید: Index، اندازهٔ Pool، Payload، Flavor دیسک. دوباره همان Test. دو تغییر هم‌زمان یادگیری را می‌کشد.

## ۲۶.۶ جدول درمان متناظر (نه نسخه)

| گلوگاه | حرکت اول | حرکت نکنید |
|--------|----------|------------|
| N+1 | کم کردن Query | ۱۶ Core برای API |
| Working Set بیرون RAM | RAM DB یا Archive سرد | Cache بی‌سقف در Heap API |
| WAL کند | دیسک بهتر | Thread Pool×۱۰ |
| قفل ردیف | مدت قفل و طراحی | Replica نوشتن |
| GC | تخصیص و Heap درست | Disable GC |
| NIC پر | Payload / CDN | vCPU بیشتر |
| Pool پر، DB بیکار | باگ T_hold / اتصال نشتی | max_connections=5000 |

## ۲۶.۷ بعد از نام‌بردن

به [فصل ۲۲](22-scaling-vertical-horizontal-saturation.md) بروید فقط اگر حرکت اول «منبع درست را بزرگ کن» باشد. خیلی وقت‌ها حرکت اول کار را کم کردن است ([فصل ۲۰](20-capacity-planning-slo-headroom-growth.md)).

---

**جمع‌بندی:** Bottleneck جایی است که کار اضافه صف می‌شود. درخت: OOM جدا، بعد CPU در برابر Wait، بعد Pool، بعد DB، بعد شبکه. Utilization بدون صف کافی نیست. یک متغیر را عوض کنید. قفل منطقی را با Flavor اشتباه نگیرید.

**قبلی:** [فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md) | **بعدی:** [فصل ۲۷ — Little's Law](27-littles-law-queues-and-p99.md)
