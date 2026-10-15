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

# ۱۴. الگوریتم‌های GC: از Serial تا G1، ZGC و Shenandoah

**هدف یادگیری:** مدل ذهنی هر خانوادهٔ Collector را بدانید و انتخاب اولیهٔ معقول برای سرویس خودتان بکنید.

**پیش‌نیاز:** [فصل ۱۳](13-memory-leaks-heap-dumps-and-common-patterns.md) و [فصل ۹](09-gc-for-practitioners-generations-pauses-metrics.md)

**خروجی پایان فصل:** تفاوت Throughput Collector با Low-Pause را بگویید، نقش Region در G1 را شرح دهید، و محدودیت‌های ZGC/Shenandoah را نام ببرید.

---

## ۱۴.۱ واژگان مشترک

- **Stop-The-World (STW):** همهٔ Threadهای اپ در Safepoint متوقف می‌شوند.
- **Concurrent:** کار GC همزمان با اپ (هنوز معمولاً کمی STW دارد).
- **Mark:** زنده را علامت بزن.
- **Compact / Relocate:** حافظه را فشرده کن تا Fragmentation کم شود.
- **Remembered Set:** ردیابی ارجاع از Old به Young (یا بین Regionها).

## ۱۴.۲ Serial GC

تک‌Thread، ساده، STW. مناسب:

- Heap خیلی کوچک
- Containerهای تک‌هسته‌ای با حافظهٔ کم
- ابزار و Client کوتاه‌عمر

`-XX:+UseSerialGC`

## ۱۴.۳ Parallel GC (Throughput)

Young/Old را با چند Thread جمع می‌کند؛ تمرکز روی Throughput. Pauseها می‌توانند برای API تعاملی بلند باشند.

`-XX:+UseParallelGC`

هنوز برای Batch مفید است.

## ۱۴.۴ G1 (Garbage First) — پیش‌فرض رایج

ایده: Heap به **Region**های هم‌اندازه تقسیم می‌شود. G1 Regionهایی را اولویت می‌دهد که بیشترین زباله را دارند.

ویژگی‌ها:

- هدف Pause قابل تنظیم تقریبی: `-XX:MaxGCPauseMillis`
- Mixed GC برای جمع Old به‌صورت تکه‌تکه
- مناسب Heapهای متوسط تا بزرگ و بیشتر سرویس‌های عمومی

`-XX:+UseG1GC` (در بسیاری از نسخه‌های LTS پیش‌فرض)

Tuning عاقلانه معمولاً با اندازه‌گیری شروع می‌شود: Occupancy، Pause p99، Humongous Allocation (Object بزرگ‌تر از Region).

## ۱۴.۵ ZGC

هدف: Pauseهای بسیار کوتاه (اغلب زیر میلی‌ثانیه تا چند میلی‌ثانیه) حتی با Heapهای خیلی بزرگ، با Load Barrier و رنگ‌گذاری Reference.

- Concurrent سنگین‌تر روی CPU
- عالی برای Latency-sensitive با هستهٔ کافی
- `-XX:+UseZGC`

جزئیات Exact نسل‌به‌نسل OpenJDK بهتر شده (Generational ZGC در نسخه‌های جدیدتر).

## ۱۴.۶ Shenandoah

خانوادهٔ Low-Pause مشابه با رویکرد Concurrent Compaction؛ در توزیع‌های Red Hat / برخی Buildهای OpenJDK پررنگ‌تر بوده است.

`-XX:+UseShenandoahGC`

انتخاب بین ZGC و Shenandoah: با بنچمارک روی همان Workload، نه شعار.

## ۱۴.۷ جدول انتخاب اولیه

| سناریو | شروع پیشنهادی |
|--------|----------------|
| سرویس وب عمومی، Heap ۲–۱۶GB | G1 |
| Batch / حداکثر Throughput | Parallel |
| Latency خیلی حساس، CPU کافی، Heap بزرگ | ZGC (یا Shenandoah) |
| حافظه و CPU خیلی کم | Serial |

## ۱۴.۸ دام Tuning

- کپی صد فلگ از اینترنت
- فراموش کردن اینکه Allocation زیاد مشکل طراحی است نه فقط GC
- نادیده گرفتن Humongous Objects در G1 (آرایه‌های خیلی بزرگ)
- مقایسه بدون Warm-up یکسان و بار یکسان

## ۱۴.۹ لاگ و تأیید Collector

```bash
java -Xlog:gc* -XX:+UseG1GC -version
jcmd <pid> GC.heap_info
```

در خروجی استارت یا `VM.flags` ببینید واقعاً همان Collector فعال است.

---

**قبلی:** [۱۳. نشت حافظه](13-memory-leaks-heap-dumps-and-common-patterns.md)  
**بعدی:** [۱۵. Java Memory Model](15-java-memory-model-and-happens-before.md)
