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

# ۱۱. دیتابیس به‌عنوان مصرف‌کنندهٔ سخت‌افزار

**هدف یادگیری:** دیتابیس را یک Process جدا با چهار منبع خودش ببینید و حجم درخواست به آن را از RPS برنامه مشتق کنید.

**پیش‌نیاز:** [فصل ۶](06-anatomy-of-a-backend-request.md) تا [فصل ۱۰](10-network-bandwidth-payload-and-connections.md)

**خروجی پایان فصل:** برای یک API می‌نویسید QPS تقریبی، تعداد Connection، و اینکه RAM دیتابیس برای چیست (نه «هرچه بیشتر بهتر»).

**قبلی:** [فصل ۱۰](10-network-bandwidth-payload-and-connections.md) | **بعدی:** [فصل ۱۲ — برگهٔ سایز](12-first-sizing-worksheet-small-api.md)

---

## ۱۱.۱ دیتابیس برنامهٔ دیگری است

PostgreSQL، MySQL، SQL Server، Mongo: هرکدام Process (یا مجموعهٔ Process) روی CPU، RAM، Disk، Network.

اشتباه معماری رایج: API را روی ۱۶GB گذاشتن و دیتابیس را روی همان ماشین با «بقیهٔ RAM». دیتابیس معمولاً **حریص‌ترین** مصرف‌کننده است چون Working Set و WAL دارد.

مدل:

```text
کلاینت → API (CPU/RAM کم تا متوسط)
         → DB  (RAM برای Cache صفحات، CPU برای Query، Disk برای Miss و Commit)
```

اگر این دو روی یک جعبه باشند، رقابت مستقیم است ([فصل ۲۴](24-multi-process-machines-and-shared-resources.md)).

## ۱۱.۲ از RPS به حجم درخواست دیتابیس

سه عدد بسازید:

```text
QPS_total   ≈ Σ (RPS_endpoint × queries_per_request)
QPS_write   ≈ سهم INSERT/UPDATE/DELETE
QPS_read    ≈ سهم SELECT
```

`queries_per_request` را از لاگ، Proxy دیتابیس، یا `pg_stat_statements` بگیرید — نه از روی خوش‌بینی. ORM با Lazy Load ضریب را در Production عوض می‌کند.

مثال فروشگاه:

| Endpoint | Peak RPS | Query/Request | QPS |
|----------|----------|---------------|-----|
| لیست کالا | ۱۲۰ | ۲ | ۲۴۰ |
| سبد | ۴۰ | ۴ | ۱۶۰ |
| Checkout | ۱۰ | ۸ (نوشتن) | ۸۰ |
| جمع | ۱۷۰ | | ۴۸۰ |

۴۸۰ QPS یعنی دیتابیس حدود ۴۸۰ Statement در ثانیه در اوج. اگر Checkout قفل موجودی بگیرد، Throughput نوشتن ممکن است خیلی قبل از ۴۸۰ به سقف قفل برسد — سقف سخت‌افزار نیست، سقف سریال‌سازی است.

## ۱۱.۳ Connection یعنی RAM و کارگر

هر Connection روی دیتابیس:

- حافظهٔ Session (گاهی چند MB با Sort)؛
- یک Backend Process در PostgreSQL (مدل Process-per-connection)؛
- سقف `max_connections`.

پس:

```text
Connectionهای مفید ≈ Concurrency تراکنش‌های باز
                 ≈ RPS × مدت‌اشغال_Connection
```

۱۰۰۰ Connection باز بیکار: RAM را می‌خورد، QPS نمی‌سازد. Pool در API باید **کوچک‌تر** از `max_connections` باشد و جمع Pool همهٔ سرویس‌ها از سقف DB کمتر. [فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md).

عدد شروع عملی برای OLTP کوچک: Pool برابر ۲۰ تا ۵۰ برای یک API، نه ۵۰۰.

## ۱۱.۴ RAM دیتابیس برای چیست؟

اولویت خرج RAM:

1. **Working Set گرم** — صفحات جدول/Index که مدام خوانده می‌شوند باید در حافظه بمانند؛
2. **Shared Buffer / Buffer Pool** موتور؛
3. **باقی برای Page Cache OS** (بسته به موتور)؛
4. **هر Connection** مقدار اضافه.

قانون خیلی خشن شروع:

```text
اگر Working Set خواندنی در RAM جا شود، Disk خواندن آرام می‌گیرد.
اگر جا نشود، IOPS خواندن ≈ نرخ Miss × صفحات در Query.
```

جدول ۲۰۰GB به معنی نیاز به ۲۰۰GB RAM نیست. اگر ۹۵٪ Query روی ۱۰GB دادهٔ اخیر است، ۱۶–۳۲GB RAM با SSD مناسب ممکن است کافی باشد. روش Working Set در [فصل ۱۵](15-database-load-qps-working-set-indexes.md).

`shared_buffers` را برابر تمام RAM نگذارید؛ OS و Connection هم می‌خواهند.

## ۱۱.۵ CPU دیتابیس

CPU می‌رود برای:

- Parse و Planner (Prepared Statement کمک می‌کند)؛
- اجرای Index در برابر Seq Scan؛
- Sort/Hash اگر RAM کم باشد به Disk می‌افتد (دو منبع)؛
- فشرده‌سازی، WAL، Replication.

Seq Scan روی جدول بزرگ هم CPU است هم IOPS. Index درست CPU را کم می‌کند. اضافه کردن vCPU بدون Index، Scan را موازی می‌کند ولی صورت‌حساب را درست نمی‌کند.

## ۱۱.۶ نوشتن: WAL و قفل

هر Commit باید ماندگار شود. دیسک کند = Latency Commit بالا = Connection بیشتر اشغال = Pool زود پر.

قفل ردیف: دو Checkout روی یک کالا سریالی می‌شوند. سخت‌افزار ۱۶ Core آن را موازی نمی‌کند. طراحی موجودی/صف در [فصل ۲۹](29-architecture-choices-that-change-hardware.md).

Replication: هر نوشتن روی شبکه و Disk Replica هم می‌نشیند. ظرفیت نوشتن را با «یک ماشین» حساب نکنید اگر همزمان Replica همگام دارید.

## ۱۱.۷ حجم درخواست را چطور «در نظر بگیریم» — چک‌لیست عملی

1. Endpointهای Peak را لیست کنید ([فصل ۱۴](14-estimating-traffic-dau-peak-rps.md)).
2. برای هرکدام Query/Request واقعی را بشمارید.
3. QPS خواندن/نوشتن جدا.
4. p50/p99 زمان Query را اندازه بگیرید.
5. `C ≈ QPS × t_query` برای حس Connection.
6. بپرسید Working Set در RAM می‌گنجد؟
7. نوشتن را با IOPS و `fsync` چک کنید نه فقط با QPS.
8. سقف قفل و Unique Index را جدا از سخت‌افزار در نظر بگیرید.

اگر قدم ۲ را نکنید، هر عدد RAM دیتابیس جادو است.

## ۱۱.۸ جدا کردن یا روی یک ماشین؟

| وضعیت | جهت |
|--------|------|
| Prototype، ترافیک کم | یک ماشین ممکن است؛ RAM را بین API و DB تقسیم کنید |
| OLTP با Peak واقعی | DB جدا؛ Disk و RAM اختصاصی |
| گزارش سنگین | Replica خواندنی؛ روی Primary نگذارید |

همین تصمیم اغلب بیشتر از «دو برابر کردن RAM API» اثر دارد.

---

**جمع‌بندی:** حجم درخواست دیتابیس = RPS × Query به‌ازای Request. Connection از Concurrency تراکنش می‌آید نه از تعداد کاربر. RAM دیتابیس برای Working Set گرم است نه لزوماً کل دیسک. نوشتن را با WAL و قفل بسنجید. دیتابیس را برنامهٔ دوم روی همان منابع ببینید.

**قبلی:** [فصل ۱۰](10-network-bandwidth-payload-and-connections.md) | **بعدی:** [فصل ۱۲ — برگهٔ سایز](12-first-sizing-worksheet-small-api.md)
