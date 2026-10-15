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

# ۲۳. ظرفیت دیتابیس: رشد Storage، Replication و Vacuum

**هدف یادگیری:** ظرفیت دیتابیس را در زمان ببینید: فضا، Replication، نگهداری، و اثرشان روی IOPS و RAM — نه فقط QPS امروز.

**پیش‌نیاز:** [فصل ۱۵](15-database-load-qps-working-set-indexes.md) و [فصل ۹](09-disk-iops-storage-and-logs.md)

**خروجی پایان فصل:** برای ۱۲ ماه یک مدل رشد فضا و یک تصمیم Replica/نگهداری می‌نویسید که با OLTP رقابت نکند.

**قبلی:** [فصل ۲۲](22-scaling-vertical-horizontal-saturation.md) | **بعدی:** [فصل ۲۴ — چند Process](24-multi-process-machines-and-shared-resources.md)

---

## ۲۳.۱ فضا یک منبع Peak نیست ولی شما را می‌کشد

Disk پر = توقف نوشتن. این شکست ظرفیت است، حتی اگر CPU ۲۰٪ باشد.

مدل ۱۲ ماه:

```text
data_now × (1 + growth_rate)^months
  + index_ratio
  + bloat (جدول‌های به‌روزرسانی‌زیاد)
  + WAL retention برای Replica/Backup
  + نسخهٔ Backup محلی
  + Temp بدترین گزارش
```

`growth_rate` را از رشد سطر واقعی بگیرید. Bloat را در PostgreSQL با Vacuum/Autovacuum، در InnoDB با Purge جدی بگیرید: جدول «۵۰GB دادهٔ منطقی» ممکن است ۱۲۰GB فایل باشد.

هشدار روی ۸۰٪ فضا + نرخ GB/روز، نه فقط پر شدن ناگهانی.

## ۲۳.۲ WAL، Archive و Replica

هر Commit روی Primary به WAL می‌رود. Replica همان جریان را می‌خواند: Network + Disk Replica + CPU Apply.

اگر Replica عقب بماند:

- Disk روی Primary برای WAL نگه‌داشته‌شده پر می‌شود؛
- Failover دروغین (دادهٔ کهنه).

ظرفیت Replication: پهنای نوشتن Peak × ضریب (شبکه، چند Replica). سه Replica یعنی سه بار نوشتن شبکه، نه رایگان بودن خواندن.

Replica خواندنی Working Set خودش را می‌خواهد: RAM جدا. «Replica برای گزارش» یعنی ماشین گزارش، نه فقط یک Flag.

## ۲۳.۳ Backup با OLTP رقابت می‌کند

Backup کامل از Primary: IOPS خواندن + CPU فشرده‌سازی + Network. در Peak نگذارید مگر Snapshot ذخیره‌سازی جدا.

RPO/RTO را در جلسهٔ ظرفیت بگویید: Backup روزانه ≠ RAM. WAL archive برای RPO کوتاه Disk و شبکه می‌خواهد.

Restore را یک‌بار زمان بگیرید؛ فضای Restore جدا لازم است (گاهی ۲×).

## ۲۳.۴ Vacuum، Analyze، Reindex

نگهداری:

- CPU و IO پس‌زمینه؛
- قفل کوتاه یا طولانی بسته به عملیات؛
- بدون آن، آمار بد → Plan بد → Scan → «ناگهان سخت‌افزار کم».

Autovacuum را در Load Test ببینید. خاموش کردنش برای سبز شدن Test، Production را بعداً می‌کشد.

جدول‌های صف (Job، Outbox) Update زیاد دارند؛ Bloat و Index آن‌ها را جدا پایش کنید.

## ۲۳.۵ Connection و حافظه در رشد ترافیک

رشد RPS بدون تغییر T_hold یعنی Pool و `max_connections` و RAM Session. هر سال فقط Disk را بزرگ کردن و فراموش کردن Connection، الگوی شکست است.

`work_mem × connection` می‌تواند از RAM ماشین بیشتر شود در گزارش هم‌زمان. سقف Concurrent گزارش را نگه دارید.

## ۲۳.۶ پارتیشن و Archive داده

وقتی Working Set از RAM خارج شد، دو راه:

1. RAM/دیسک بیشتر (عمودی)؛
2. دادهٔ سرد را جدا کنید (پارتیشن زمانی، Archive، انبار داده).

راه ۲ اغلب ارزان‌تر از نگه داشتن ۱۰ سال تراکنش روی OLTP است. این تصمیم معماری است ([فصل ۲۹](29-architecture-choices-that-change-hardware.md)) با اثر مستقیم گیگابایت و IOPS.

## ۲۳.۷ چک‌لیست سالانه دیتابیس

- رشد GB/ماه و تاریخ پر شدن؛
- hit_ratio Peak امسال در برابر پارسال؛
- بیشترین جدول از نظر Bloat و Scan؛
- تأخیر Replica در Peak نوشتن؛
- مدت Backup و اثر روی p99؛
- جمع Pool اپ‌ها در برابر `max_connections`.

---

**جمع‌بندی:** ظرفیت دیتابیس = QPS امروز + فضا و Bloat فردا + هزینهٔ Replica/Backup/Vacuum روی همان Disk. Replica RAM و IO جدا می‌خواهد. نگهداری را در Test ببینید. دادهٔ سرد را از OLTP جدا کنید قبل از اینکه Working Set ماشین را تعریف کند.

**قبلی:** [فصل ۲۲](22-scaling-vertical-horizontal-saturation.md) | **بعدی:** [فصل ۲۴ — چند Process](24-multi-process-machines-and-shared-resources.md)
