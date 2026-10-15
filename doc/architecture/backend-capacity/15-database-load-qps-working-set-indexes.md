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

# ۱۵. بار دیتابیس: QPS، Working Set، Index و IOPS

**هدف یادگیری:** بار دیتابیس را کمی کنید: چند Query، چه مخلوط خواندن/نوشتن، چه دادهٔ گرمی در RAM باید بماند، و Disk کی وارد می‌شود.

**پیش‌نیاز:** [فصل ۱۱](11-database-as-hardware-consumer.md) و [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md)

**خروجی پایان فصل:** برای Peak یک پروفایل QPS می‌نویسید، Working Set را تخمین می‌زنید، و می‌گویید RAM دیتابیس از روی کل جدول آمده یا از روی دادهٔ گرم.

**قبلی:** [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md) | **بعدی:** [فصل ۱۶ — Poolها](16-thread-pool-and-connection-pool-sizing.md)

---

## ۱۵.۱ پروفایل QPS

از Peak RPS هر Endpoint:

```text
QPS_e = RPS_e × (query_count_e + n1_penalty_e)
```

`n1_penalty` را از APM یا شمارش SQL در یک Request واقعی بگیرید.

سپس ماتریس:

| کلاس | سهم | اثر سخت‌افزار |
|------|-----|----------------|
| Point read با Index | اغلب غالب | CPU کم، RAM Cache |
| Range / جست‌وجو | متوسط | CPU و IO بیشتر |
| Write تک‌ردیفی | کم تا متوسط | WAL، قفل |
| گزارش / Scan | کم‌تعداد، گران | IOPS، Temp، CPU |
| DDL / Vacuum / Backup | پس‌زمینه | رقابت با OLTP |

جمع QPS خام بدون کلاس، برای خرید RAM بی‌فایده است.

## ۱۵.۲ Cache Hit یعنی Disk نیست

```text
IO_read ≈ QPS_read × pages_per_query × (1 − hit_ratio)
```

اگر hit_ratio برابر ۰.۹۹ و pages_per_query برابر ۴ باشد، ۱۰۰۰ QPS read ≈ ۴۰ صفحهٔ Disk در ثانیه — ناچیز.

اگر hit_ratio برابر ۰.۶ روی همان، ۴۰۰ صفحه/ثانیه. با صفحهٔ ۸KB هنوز Throughput کوچک است، ولی IOPS و Latency تصادفی مهم می‌شود.

پس سؤال ظرفیت خواندن: **آیا Working Set در RAM می‌گنجد؟** نه «جدول چند گیگ است».

## ۱۵.۳ تخمین Working Set

Working Set = صفحاتی که در پنجرهٔ Peak مکرر لمس می‌شوند.

روش‌های عملی، از ضعیف به قوی:

1. **حجم منطقی:** «۹۰٪ خواندن روی سفارش ۳۰ روز اخیر است» × اندازهٔ متوسط سطر × تعداد × Index مربوط؛
2. **متریک موتور:** Buffer hit ratio در طول Peak؛ اگر زیر حدود ۹۹٪ برای OLTP کوچک/متوسط است، RAM یا Index کم است (عدد دامنه-وابسته است)؛
3. **`pg_statio` / InnoDB buffer pool stats:** صفحات خوانده‌شده از Disk در برابر از Buffer.

مثال: ۱۰ میلیون کالا، ولی صفحهٔ اصلی فقط ۱۰٬۰۰۰ کالای داغ + موجودی‌شان:

```text
گرم ≈ 10000 × (2KB سطر + 1KB index) ≈ 30MB
```

کل کاتالوگ ۵۰GB ممکن است روی Disk بماند. RAM ۳۲GB برای «کل کاتالوگ» لازم نیست؛ برای Joinهای بی‌نظم و گزارش شاید لازم شود.

گزارش «همهٔ تاریخ» Working Set را به کل جدول نزدیک می‌کند. آن را روی Replica ببرید تا RAM Primary را تعریف نکند.

## ۱۵.۴ Index: خرید CPU و IO در برابر هزینهٔ نوشتن

Index خوب pages_per_query را از هزار به ۳ می‌رساند. بدون آن، فرمول IO منفجر می‌شود و هیچ SSDی در Peak دوام نمی‌آورد.

هر Index اضافی:

- فضا ([فصل ۹](09-disk-iops-storage-and-logs.md))؛
- IOPS نوشتن بیشتر در هر INSERT/UPDATE؛
- RAM بیشتر اگر گرم باشد.

Index مرده (استفاده‌نشده) فقط مالیات سخت‌افزار است. آمار استفاده را دوره‌ای ببینید.

## ۱۵.۵ نوشتن و IOPS

تقریب مهندسی:

```text
IOPS_wal ≈ f(QPS_write, group_commit, اندازهٔ تراکنش)
```

Group Commit چند تراکنش را در یک `fsync` جمع می‌کند؛ بنابراین ۴۰ QPS write ≠ ۴۰ fsync. با این حال دیسک با Latency بالا همه را صف می‌کند.

Checkpoint ناگهانی IOPS نوشتن داده را Spike می‌دهد. تنظیم Checkpoint بخشی از ظرفیت است؛ جزئیات محصول را در مستند موتور ببینید، اصل این است: Spike را در Load Test ببینید نه در جمعه شب.

## ۱۵.۶ Sort و Hash روی Disk

Query با `ORDER BY` / `GROUP BY` بزرگ اگر `work_mem` (یا معادل) کم باشد، فایل موقت می‌سازد: CPU + IOPS + Latency. افزایش RAM Session یا بازنویسی Query ممکن است از افزودن vCPU مؤثرتر باشد.

این مصرف در RSS دیتابیس و در `/tmp` دیده می‌شود.

## ۱۵.۷ از پروفایل تا ماشین — جمع‌بندی عددی

فرض: Peak QPS read برابر ۸۰۰، write برابر ۴۰، hit هدف ۰.۹۹، Working Set گرم ۱۲GB، Index مفید ۴GB.

```text
RAM_DB شروع ≈ (12+4) × 1.3 Headroom + shared/OS/connection
           ≈ 25–32GB کلاس
vCPU: Planner+اجرا؛ شروع 4 و با CPU متریک در Test اصلاح
Disk: SSD؛ ظرفیت داده+index+WAL+رشد؛ IOPS نوشتن پایدار نه Burst تنها
Connection: از فصل ۱۶
```

اگر بعد از Test hit_ratio پایین ماند، اول Query/Index، بعد RAM. دیسک گران‌تر از Index غلط است.

## ۱۵.۸ دام‌ها

- سایز کردن RAM برابر حجم Backup؛
- QPS را از RPS بدون ضریب N+1؛
- یک Job شبانهٔ Scan را در میانگین QPS دیدن ولی در Peak هم‌زمان اجرا کردنش؛
- فکر کردن که Read Replica Working Set Primary را کوچک می‌کند (فقط اگر ترافیک خواندن واقعاً جابه‌جا شود).

---

**جمع‌بندی:** QPS را کلاس‌بندی کنید. خواندن با Working Set در RAM ارزان است. Index صفحات را کم و نوشتن را گران می‌کند. IOPS نوشتن از WAL و Checkpoint می‌آید. RAM دیتابیس را از دادهٔ گرم بسازید نه از حجم کل Disk.

**قبلی:** [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md) | **بعدی:** [فصل ۱۶ — Poolها](16-thread-pool-and-connection-pool-sizing.md)
