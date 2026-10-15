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

# ۹. Disk: IOPS، Storage، Log و WAL

**هدف یادگیری:** ظرفیت دیسک را از سرعت دیسک جدا کنید و بفهمید بک‌اند و دیتابیس دقیقاً چه IOی روی ماشین می‌گذارند.

**پیش‌نیاز:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md) و [فصل ۵](05-units-rps-qps-iops-and-concurrency.md)

**خروجی پایان فصل:** برای یک سرویس می‌گویید فضای ذخیره‌سازی از کجا رشد می‌کند، و آیا گلوگاه IOPS است یا ظرفیت گیگابایت.

**قبلی:** [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) | **بعدی:** [فصل ۱۰ — Network](10-network-bandwidth-payload-and-connections.md)

---

## ۹.۱ دو سؤال جدا که همیشه قاطی می‌شوند

1. **جا داریم؟** جدول + Index + WAL + Backup + لاگ برنامه + رشد ۱۲ ماه.
2. **می‌رسیم بنویسیم/بخوانیم؟** IOPS و Throughput در Peak.

دیسک ۲ ترابایتی HDD ممکن است از نظر جا عالی و از نظر OLTP مرده باشد. NVMe کوچک‌تر با IOPS بالا برای تراکنش درست‌تر است. رشد فضا در [فصل ۲۳](23-database-capacity-storage-replication-iops.md).

## ۹.۲ بک‌اند معمولاً CPU/RAM است؛ Disk را کی می‌بیند؟

Process API به Disk می‌زند برای:

- لاگ فایل (هر Request یک خط، یا Debug کامل Body)؛
- فایل آپلود و دانلود؛
- Writeahead موقت، Outbox روی فایل؛
- Heap Dump و GC log در بحران.

اگر لاگ سطح Debug در Production با Payload باشد، Disk و CPU هر دو ناگهان گلوگاه می‌شوند. چرخش لاگ (`logrotate`، اندازهٔ سقف) بخشی از Capacity است نه «کار Ops بعدی».

آپلود: Bandwidth شبکه + IOPS نوشتن + فضای رشد. API را مجبور به نگه داشتن کل فایل در RAM نکنید؛ Stream به Object Storage اغلب سخت‌افزار سرور را از بازی خارج می‌کند.

## ۹.۳ دیتابیس: خواندن صفحه، نوشتن WAL

موتورهای رایج (PostgreSQL، InnoDB):

- **خواندن:** صفحهٔ جدول/Index (اغلب ۸KB). اگر صفحه در Buffer/Cache باشد، Disk صفر است.
- **نوشتن تراکنش:** اول WAL/Redo ماندگار شود، بعد Commit برگردد. این مسیر به `fsync` حساس است.
- **Checkpoint / Flush:** صفحات کثیف دوره‌ای به فایل داده.

پس QPS نوشتن تقریباً همیشه IOPS نوشتن می‌سازد؛ QPS خواندن فقط برای Cache Miss به Disk می‌رود. Working Set در [فصل ۱۵](15-database-load-qps-working-set-indexes.md).

تخمین خیلی خشن برای نوشتن:

```text
IOPS_write ≈ QPS_write × (1 تا چند IO برای WAL)
             + checkpoint در پس‌زمینه
```

SSD محلی یا دیسک Cloud با IOPS تضمینی این عدد را محدود می‌کند. Burst کوتاه سبز، پایدار قرمز — دام Cloud در [فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md).

## ۹.۴ HDD، SSD، NVMe، شبکهٔ ذخیره‌سازی

| نوع | Random کوچک | Sequential بزرگ | نکته برای بک‌اند |
|-----|-------------|-----------------|------------------|
| HDD | ضعیف (صدها IOPS) | قابل قبول | WAL و OLTP مناسب نیست |
| SSD SATA | هزاران تا دهها هزار | خوب | نقطهٔ شروع رایج |
| NVMe | بسیار بالاتر | عالی | دیتابیس گرم |
| دیسک شبکه‌ای Cloud | وابسته به کلاس و Burst | وابسته | Latency اضافه + سقف IOPS |

Latency یک `fsync` روی دیسک کند می‌تواند Commit را از ۱ms به ۲۰ms ببرد و طبق Little's Law Connection Pool را چند برابر کند — بدون تغییر کد.

## ۹.۵ لاگ برنامه را جدی بگیرید

فرض: ۵۰۰ RPS، هر لاگ ۲KB، سه خط به ازای Request:

```text
نوشتن ≈ 500 × 3 × 2KB = 3MB/s
در روز ≈ 260GB
```

هم Throughput و هم ظرفیت. اگر لاگ JSON با Stacktrace باشد، چند برابر شود. بودجه:

- Retention چند روز؟
- روی همان دیسک دیتابیس است؟ (رقابت IOPS — جدا کنید)
- سطح لاگ در Peak قابل کاهش است؟

## ۹.۶ فضای دیتابیس فقط جدول نیست

```text
Storage ≈
    دادهٔ خام
  + Indexها (اغلب ۳۰٪ تا ۱۵۰٪ داده، بسته به طرح)
  + WAL / Redo (تا Checkpoint و Replication)
  + Temporary برای Sort/Hash بزرگ
  + Backup محلی اگر می‌گیرید
  + رشد (سطر/ماه × ۱۲ × ضریب ایمنی)
```

Index «رایگان» نیست: نوشتن را کند و فضا را پر می‌کند. Scan بدون Index IOPS خواندن را منفجر می‌کند. هر دو طرف را در [فصل ۱۵](15-database-load-qps-working-set-indexes.md) می‌بینید.

## ۹.۷ tmp، صف محلی و «دیسک پر شد»

خطاهای Production که سخت‌افزار «کافی» را بی‌اثر می‌کنند:

- `/tmp` پر از فایل Sort دیتابیس؛
- حجم Docker log؛
- WAL archive که Consumer ندارد؛
- اینود تمام (میلیون‌ها فایل کوچک آپلود).

مانیتورینگ ظرفیت باید درصد پر بودن **و** اینود **و** نرخ رشد را داشته باشد، نه فقط گیگابایت کل.

## ۹.۸ تصمیم روزمره

| نیاز | جهت |
|-----|------|
| API بدون فایل، لاگ کنترل‌شده | دیسک کوچک سریع؛ بودجه روی RAM/CPU |
| دیتابیس OLTP | SSD با IOPS مشخص؛ WAL روی حجم با Latency کم |
| آرشیو و Backup | حجم ارزان Sequential؛ جدا از مسیر تراکنش |
| گزارش شبانه روی همان OLTP | IOPS را با Job همزمان نکنید؛ زمان‌بندی یا Replica |

---

**جمع‌بندی:** گیگابایت خالی بودن Disk به معنی سریع بودن آن نیست. OLTP با IOPS و `fsync` زنده است؛ خواندن با Cache در RAM. لاگ و WAL را در برگهٔ ظرفیت بنویسید. Backup و Index را فراموش نکنید.

**قبلی:** [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) | **بعدی:** [فصل ۱۰ — Network](10-network-bandwidth-payload-and-connections.md)
