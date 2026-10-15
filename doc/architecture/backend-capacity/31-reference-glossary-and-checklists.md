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

# ۳۱. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

**هدف یادگیری:** مرور سریع هنگام طراحی یا حادثه، بدون ورق زدن همهٔ فصل‌ها.

**پیش‌نیاز:** هیچ؛ لینک‌ها به فصل کامل برمی‌گردند.

**خروجی پایان فصل:** فرمول‌های جیبی، واژه‌نامه، و چک‌لیست جلسهٔ سایز / حادثه را کنار دست دارید.

**قبلی:** [فصل ۳۰](30-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)

---

## ۱. فرمول‌های جیبی

```text
RPS_avg_day     ≈ Request_روز / 86400
RPS_busy        ≈ سهم_ساعات_گرم × Request_روز / ثانیه_گرم
C               ≈ λ × W          # Little's Law
QPS             ≈ Σ RPS_e × queries_e
vCPU_cpuBound   ≈ (RPS × T_cpu) / 0.7
pool            ≈ RPS × T_hold × 1.5..2
Mbps            ≈ RPS × KB × 8 / 1000
RAM_app         ≈ (Baseline + Live×C + Cache_cap) × Headroom
IO_read         ≈ QPS_read × pages × (1 − hit_ratio)
```

جزئیات: [۵](05-units-rps-qps-iops-and-concurrency.md)، [۷](07-sizing-ram-first-practical-method.md)، [۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)، [۲۷](27-littles-law-queues-and-p99.md).

## ۲. واژه‌نامه

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| Request | یک کار ورود به API | [۱](01-mental-model-request-meets-hardware.md) |
| RPS | Request در ثانیه | [۵](05-units-rps-qps-iops-and-concurrency.md) |
| QPS | Query در ثانیه به DB | [۵](05-units-rps-qps-iops-and-concurrency.md)، [۱۵](15-database-load-qps-working-set-indexes.md) |
| Concurrency (L) | کار زندهٔ تمام‌نشده | [۵](05-units-rps-qps-iops-and-concurrency.md)، [۲۷](27-littles-law-queues-and-p99.md) |
| Latency (W) | زمان ماندن کار | [۴](04-latency-throughput-utilization.md) |
| Throughput (λ) | کار تمام‌شده در واحد زمان | [۴](04-latency-throughput-utilization.md) |
| Utilization (ρ) | کسر مشغول بودن منبع | [۴](04-latency-throughput-utilization.md) |
| Saturation | طول صف پشت منبع | [۴](04-latency-throughput-utilization.md)، [۲۶](26-finding-the-bottleneck.md) |
| RSS / Working Set | RAM فیزیکی Process | [۳](03-process-virtual-memory-and-what-ram-means.md) |
| Heap | حافظهٔ Objectهای Runtime | [۳](03-process-virtual-memory-and-what-ram-means.md)، [۱۷](17-runtime-memory-heap-gc-os-cache.md) |
| Page Cache | Cache فایل در OS | [۳](03-process-virtual-memory-and-what-ram-means.md) |
| Working Set (DB) | صفحات گرم جدول/Index | [۱۵](15-database-load-qps-working-set-indexes.md) |
| IOPS | عملیات Disk در ثانیه | [۹](09-disk-iops-storage-and-logs.md) |
| WAL | لاگ نوشتن ماندگار تراکنش | [۹](09-disk-iops-storage-and-logs.md)، [۱۱](11-database-as-hardware-consumer.md) |
| RTT | زمان رفت‌وبرگشت شبکه | [۱۰](10-network-bandwidth-payload-and-connections.md) |
| Headroom | فاصله تا نقطهٔ شکست SLO | [۲۰](20-capacity-planning-slo-headroom-growth.md) |
| SLO | هدف خدمت قابل‌اندازه | [۲۰](20-capacity-planning-slo-headroom-growth.md) |
| Peak | اوج بار طراحی | [۱۴](14-estimating-traffic-dau-peak-rps.md) |
| CCU | کاربر متصل، نه RPS | [۱۴](14-estimating-traffic-dau-peak-rps.md) |
| Connection Pool | سقف اتصال به DB | [۱۶](16-thread-pool-and-connection-pool-sizing.md) |
| Steal Time | CPU دزدیده‌شده توسط Hypervisor | [۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md) |
| Burst | ظرفیت کوتاه بالاتر از Baseline | [۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md) |
| Bottleneck | منبع/صف محدودکننده | [۲۶](26-finding-the-bottleneck.md) |
| N+1 | Query اضافه به‌ازای هر سطر | [۶](06-anatomy-of-a-backend-request.md) |
| T_hold | مدت اشغال Connection | [۱۶](16-thread-pool-and-connection-pool-sizing.md) |
| p99 | صدک ۹۹ Latency | [۴](04-latency-throughput-utilization.md) |

## ۳. چک‌لیست جلسهٔ سایز (نسخهٔ ۰)

1. سناریوی کار مشخص است (نه «کل سیستم»)؟
2. Peak RPS از DAU یا رویداد آمده، نه از میانگین ۲۴h تنها؟
3. Query/Request شمرده یا برچسب حدس دارد؟
4. Baseline RSS اندازه گرفته شده؟
5. Heap/Native از RAM ماشین کوچک‌تر است؟
6. Working Set گرم DB تخمین زده شده، نه حجم Backup؟
7. جمع Pool Instanceها < `max_connections`؟
8. Disk: فضا **و** IOPS پایدار (نه فقط Burst)؟
9. Headroom و تاریخ بازبینی؟
10. فرض‌هایی که باید با Test بمیرند نوشته شده؟

برگه: [۱۲](12-first-sizing-worksheet-small-api.md). فرآیند: [۲۰](20-capacity-planning-slo-headroom-growth.md).

## ۴. چک‌لیست حادثهٔ «کند / Down»

1. Kill/OOM/Swap؟ → RAM/Limit.
2. p99 و Error کدام Endpoint؟
3. CPU برنامه در برابر Wall wait.
4. Pool pending / acquire time.
5. DB: CPU، قفل، slow query، `iowait`.
6. Disk پر، WAL، Volume Burst.
7. Steal، NIC، Downstream Timeout.
8. آیا Pool را همین حالا بزرگ کنم؟ فقط اگر DB CPU/قفل آزاد است.
9. یک تغییر، بعد اندازه.

درخت: [۲۶](26-finding-the-bottleneck.md). دام‌ها: [۱۹](19-everyday-sizing-mistakes.md).

## ۵. چک‌لیست Load Test

- سناریو و دادهٔ شبیه Production؛
- Generator گلوگاه نیست؛
- Ramp + Hold چند دقیقه (Burst را لو بده)؛
- موفقیت = SLO نه میانگین؛
- خروجی: RPS شکست + نام منبع.

[۲۱](21-load-testing-and-reading-results.md).

## ۶. چه وقت کدام فصل

| سؤال | فصل |
|------|-----|
| اصلاً سخت‌افزار کجای Request است؟ | [۱](01-mental-model-request-meets-hardware.md)–[۲](02-four-resources-cpu-ram-disk-network.md) |
| چقدر RAM برای برنامه‌ام؟ | [۷](07-sizing-ram-first-practical-method.md)، [۱۷](17-runtime-memory-heap-gc-os-cache.md) |
| حجم درخواست DB؟ | [۱۱](11-database-as-hardware-consumer.md)، [۱۵](15-database-load-qps-working-set-indexes.md) |
| چند Core؟ | [۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) |
| Pool چند؟ | [۱۶](16-thread-pool-and-connection-pool-sizing.md)، [۲۷](27-littles-law-queues-and-p99.md) |
| از کاربر به RPS؟ | [۱۴](14-estimating-traffic-dau-peak-rps.md) |
| Flavor Cloud دروغ می‌گوید؟ | [۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md) |
| پرداخت در برابر گزارش؟ | [۲۸](28-worked-examples-payment-report-chat.md) |

## ۷. ارتباط سریع با مجموعه‌های دیگر

| نیاز | مجموعه |
|------|--------|
| CPU/RAM/شبکه از دید ماشین | [computers-networks](../../network/computers-networks/00-README.md) |
| Heap و GC JVM | [java-internals](../../java/java-internals/00-README.md) |
| Thread Pool | [java-threads](../../java/java-threads/00-README.md) |
| حد کانتینر | [docker](../../devops/docker/00-README.md) |

---

**جمع‌بندی:** ظرفیت یعنی Peak، منبع نام‌برده، Headroom و فرض قابل‌کشت. فرمول‌ها نقطهٔ شروع‌اند؛ نمودار و Test آن‌ها را عوض می‌کنند. این فصل را در جلسه باز کنید، بقیه را برای عمق.

**قبلی:** [فصل ۳۰](30-hands-on-labs-and-expert-projects.md) | **بعدی:** [فهرست مجموعه](00-README.md)
