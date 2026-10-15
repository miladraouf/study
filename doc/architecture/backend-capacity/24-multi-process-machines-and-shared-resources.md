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

# ۲۴. چند Process روی یک ماشین و منبع مشترک

**هدف یادگیری:** بودجهٔ یک VM یا لپ‌تاپ سرور را بین API، دیتابیس، Redis، Agent و OS چنان تقسیم کنید که GC یکی، IO دیگری را نکشد.

**پیش‌نیاز:** [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) و [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md)

**خروجی پایان فصل:** برای یک ماشین مشترک جدول سقف می‌نویسید (RAM/CPU/Disk) و قانون «جمع سقف‌ها < ظرفیت» را اعمال می‌کنید.

**قبلی:** [فصل ۲۳](23-database-capacity-storage-replication-iops.md) | **بعدی:** [فصل ۲۵ — Cloud و On-Prem](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)

---

## ۲۴.۱ یک ماشین، چند دهان

همه از همان چهار منبع می‌خورند. cgroup/Docker حد می‌گذارد؛ بدون حد، Linux تا OOM جلو می‌رود و معمولاً **فرآیند بزرگ** را می‌کشد — گاهی دیتابیس.

قانون طلایی:

```text
Σ سقف_RAM_آگاهانه + OS + Headroom ≤ RAM_ماشین
Σ سقف_CPU_سهم ≤ vCPU  (در Peak هم‌زمان)
Diskهای حساس IOPS را جدا کنید یا QoS بگذارید
```

«آگاهانه» یعنی `-Xmx`، `shared_buffers`، `maxmemory` ردیس، نه RSS فعلی صبح جمعه.

## ۲۴.۲ مثال تقسیم ۲۴GiB و ۸ vCPU

| سهم | RAM | vCPU در Peak |
|-----|-----|----------------|
| OS + Agent + SSH | ۲GiB | ۰.۵ |
| PostgreSQL | ۱۴GiB | ۴ |
| Redis | ۲GiB سقف | ۰.۵ |
| API جاوا | ۴GiB Limit، Xmx ۲.۵ | ۲ |
| Headroom / Page Cache | ۲GiB | ۱ |

جمع RAM بودجه‌شده ۲۲ + ۲ Headroom. اگر API را ۸GiB Heap بدهید، جدول دروغ است و Cache دیتابیس می‌میرد.

CPU: دیتابیس در Peak ۴ Core می‌خواهد؛ Job Backup را همزمان با Peak نگذارید روی همان ۴.

## ۲۴.۳ تداخل‌های کلاسیک

- **Heap جاوا در برابر Page Cache DB**؛
- **Checkpoint DB در برابر لاگ API روی یک Volume**؛
- **Antivirus اسکن روی Data Dir**؛
- **متریک Agent با Profiler سنگین**؛
- **Docker overlay log** روی همان Disk WAL.

Volume جدا برای WAL/Data و لاگ، ارزان‌ترین جداسازی است اگر هنوز یک ماشین‌اید.

## ۲۴.۴ کانتینر بدون Limit

چند کانتینر بدون Memory Limit = همان جنگ OS. Limit بگذارید **و** داخل آن Heap را کوچک‌تر. CPU Share/Quota جلوی یک Process را از بلعیدن همهٔ Core می‌گیرد ولی Latency آن Process بد می‌شود — آگاهانه.

در Kubernetes، Request/Limit همان بودجه است؛ Burst CPU بدون Request مناسب، Noisy Neighbor داخلی می‌سازد.

## ۲۴.۵ Niceness، اولویت IO، و «همه مهم‌اند»

اگر همه Realtime باشند، هیچ‌کس نیست. OLTP را بر Batch اولویت دهید: زمان‌بندی Job، `ionice`، صف جدا. این‌ها ابزار Capacityاند.

## ۲۴.۶ کی جدا کردن ماشین اجباری است؟

- Peak واقعی و SLO سخت؛
- دیتابیس Working Set بزرگ؛
- نیاز به دیسک با IOPS تضمینی فقط برای DB؛
- تیم جدا برای Incident (blast radius).

تا قبل از آن، جدول بودجه بهتر از دو VM گرسنه است. Prototype روی یک جعبه قابل قبول است اگر جدول وجود داشته باشد.

## ۲۴.۷ Mini-lab

روی ماشین Dev خودتان سه Process (API + DB + یک Stress حافظه) راه بیندازید؛ بدون حد، RSS را ببینید تا Kill. با حد Docker تکرار کنید. همان درس Production است با مقیاس کوچک. جزئیات Lab در [فصل ۳۰](30-hands-on-labs-and-expert-projects.md).

---

**جمع‌بندی:** جمع سقف‌های حافظه و سهم CPU باید زیر ظرفیت ماشین با Headroom باشد. بدون Limit، OOM قربانی را انتخاب می‌کند. Disk حساس را جدا کنید. کانتینر جنگ را حذف نمی‌کند؛ بودجه را قابل‌اعمال می‌کند.

**قبلی:** [فصل ۲۳](23-database-capacity-storage-replication-iops.md) | **بعدی:** [فصل ۲۵ — Cloud و On-Prem](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)
