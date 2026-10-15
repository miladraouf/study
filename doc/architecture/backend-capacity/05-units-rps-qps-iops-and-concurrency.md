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

# ۵. واحدها: RPS، QPS، IOPS، Bandwidth و Concurrency

**هدف یادگیری:** واحدهایی را که در سایزبندی تکرار می‌شوند یک‌بار دقیق یاد بگیرید تا برگه‌های بعدی با یک زبان نوشته شوند.

**پیش‌نیاز:** [فصل ۴](04-latency-throughput-utilization.md)

**خروجی پایان فصل:** RPS را از QPS جدا می‌کنید، Concurrency را از تعداد کاربر آنلاین جدا می‌کنید، و IOPS را با MB/s قاطی نمی‌کنید.

**قبلی:** [فصل ۴](04-latency-throughput-utilization.md) | **بعدی:** [فصل ۶ — آناتومی Request](06-anatomy-of-a-backend-request.md)

---

## ۵.۱ RPS و RPM: نرخ ورود به برنامه

**RPS** (Request Per Second) تعداد HTTP Request تمام‌شده یا رسیده‌شده در یک ثانیه است. گاهی RPM (در دقیقه) از لاگ روزانه راحت‌تر به‌دست می‌آید:

```text
RPS میانگین = تعداد Request روز / 86400
Peak RPS ≠ میانگین؛ اغلب ۳ تا ۱۰ برابر است
```

دقت:

- یک صفحهٔ وب ممکن است ۱۰ Request بزند (HTML، API، Asset). بک‌اند شما معمولاً فقط API را می‌شمارد؛
- WebSocket یک Connection طولانی است نه هزاران RPS؛ پیام‌ها را جدا بشمارید؛
- Health Check را از RPS کسب‌وکار جدا کنید وگرنه نمودار دروغ می‌گوید.

تخمین از کاربر در [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md).

## ۵.۲ QPS: نرخ ورود به دیتابیس

**QPS** (Query Per Second) تعداد Statementهایی است که به دیتابیس می‌رسد. ربطش به RPS یک ضریب است:

```text
QPS ≈ RPS × (تعداد Query متوسط در هر Request)
```

اگر هر «گرفتن پروفایل» ۳ SELECT و گاهی ۱ UPDATE باشد، ضریب حدود ۳ تا ۴ است. N+1 در ORM این ضریب را به ۳۰ می‌رساند بدون اینکه RPS عوض شود — سخت‌افزار دیتابیس ناگهان ۳۰ برابر کار می‌کند.

QPS خواندن و نوشتن را جدا نگه دارید: نوشتن WAL و قفل می‌سازد؛ خواندن بیشتر CPU و Buffer است. عمق در [فصل ۱۵](15-database-load-qps-working-set-indexes.md).

## ۵.۳ Concurrency: کار زنده، نه «کاربر آنلاین»

**Concurrency** تعداد کارهایی است که **همین الان** تمام نشده‌اند.

```text
Concurrency ≈ RPS × Latency میانگین   (Little's Law؛ فصل ۲۷)
```

۱۰۰۰ کاربر آنلاین که هر کدام هر ۳۰ ثانیه یک کلیک می‌زنند، ممکن است فقط ۲۰ RPS بسازند. اگر Latency برابر ۲۰۰ms باشد، Concurrency برنامه ≈ ۴.

این عدد اندازهٔ Thread Pool و Connection Pool را محدود می‌کند: Pool باید حداقل به اندازهٔ Concurrency مفید در آن لایه باشد، وگرنه صف نرم‌افزاری می‌سازید. [فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md).

«۵۰۰۰ کاربر همزمان» در جلسهٔ فروش معمولاً یعنی CCU (کاربر متصل)، نه Concurrency روی CPU.

## ۵.۴ IOPS در برابر Throughput دیسک

**IOPS** تعداد عملیات ورودی/خروجی در ثانیه است. **Throughput دیسک** بایت در ثانیه است.

```text
Throughput تقریبی ≈ IOPS × اندازهٔ میانگین IO
```

۱۰٬۰۰۰ IOPS با IO برابر ۴KB ≈ ۴۰MB/s. همان ۱۰٬۰۰۰ IOPS با IO برابر ۱۲۸KB ≈ ۱.۲۵GB/s — اگر دستگاه اصلاً آن را بدهد.

دیتابیس OLTP معمولاً IOPS-محدود است (صفحات ۸KB، WAL). گزارش و Backup معمولاً Throughput-محدودند (خواندن پشت‌سرهم). SSD را با هر دو عدد بخوانید نه با «۵۰۰MB/s» روی جعبه. [فصل ۹](09-disk-iops-storage-and-logs.md).

## ۵.۵ Bandwidth شبکه و PPS

**Bandwidth** ظرفیت لینک است: ۱ Gbps یعنی حدود ۱۲۵MB/s خالص نظری؛ در عمل با Header کمتر.

**PPS** (Packet Per Second) سقف کارت یا Hypervisor برای تعداد Packet است. پیام‌های کوچک زیاد ممکن است Bandwidth را خالی بگذارند و PPS را پر کنند.

واحدهای رایج:

| نوشته | معنی تقریبی |
|--------|-------------|
| 1 Gbps | ۱۲۵ MB/s نظری |
| 1 MB | ۱۰۲۴×۱۰۲۴ بایت در حافظه؛ در شبکه گاهی ۱۰^۶ |
| MTU 1500 | تقریباً هر Packet مفید ≈ ۱.۴KB |

برای تخمین خروجی API: `RPS × اندازهٔ Response`. [فصل ۱۰](10-network-bandwidth-payload-and-connections.md).

## ۵.۶ هسته، Thread سخت‌افزاری، Thread برنامه

- **Socket / CPU فیزیکی** — بستهٔ سیلیکون؛
- **Core** — واحد اجرای واقعی؛
- **Hardware Thread (SMT / Hyper-Threading)** — اغلب ۲ تا روی هر Core؛ vCPU کلود معمولاً همین است؛
- **Thread برنامه** — واحد زمان‌بندی OS داخل Process.

۸ vCPU یعنی حداکثر حدود ۸ کار CPU-bound موازی، نه ۸۰۰۰ Thread مفید. Thread اضافه برای I/O است، برای موازی‌سازی CPU نیست. [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md).

## ۵.۷ حافظه: KB، MB، GiB

فروشندهٔ دیسک گاهی GB اعشاری (۱۰^۹) می‌گوید؛ سیستم‌عامل GiB (۲^۳۰). اختلاف حدود ۷٪ در مقیاس ترابایت دیده می‌شود.

در این مجموعه:

- RAM را با GiB ذهنی حساب کنید (۸، ۱۶، ۳۲)؛
- Payload را با KB/MB؛
- از مخلوط کردن «۲ گیگ Heap» با «۲ گیگ ماشین» بدون Headroom پرهیز کنید ([فصل ۳](03-process-virtual-memory-and-what-ram-means.md)).

## ۵.۸ جدول تبدیل سریع که باید حفظ باشد

| از | به | رابطه |
|----|----|--------|
| RPM | RPS | تقسیم بر ۶۰ |
| Request در روز | RPS میانگین | تقسیم بر ۸۶۴۰۰ |
| RPS و Latency | Concurrency | ضرب |
| RPS و Query/Request | QPS | ضرب |
| QPS و صفحهٔ ۸KB تصادفی | IOPS خواندن (تقریبی، اگر Cache نخورده) | هر Miss ≈ ۱ IOPS یا بیشتر |
| RPS و اندازهٔ Body | Bandwidth | ضرب؛ ×۸ اگر bit/s می‌خواهید |

هیچ‌کدام جایگزین اندازه‌گیری نیستند؛ همه نقطهٔ شروع برگهٔ [فصل ۱۲](12-first-sizing-worksheet-small-api.md)اند.

## ۵.۹ دام واحد

- شمردن Row برگشتی به‌جای QPS (یک Query ممکن است ۱ میلیون Row باشد و CPU را بکشد)؛
- شمردن Connection باز به‌جای QPS (Connection بازِ بیکار کار نیست)؛
- RPS لودبالانسر شامل Health در برابر RPS اپلیکیشن؛
- IOPS Burst کلود که بعد از ۳۰ ثانیه به Baseline می‌افتد ([فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)).

اگر واحد را در جلسه یکی کنید، نصف دعواهای «سرور ضعیف است» تمام می‌شود.

---

**جمع‌بندی:** RPS کار ورود به API است، QPS کار ورود به دیتابیس، Concurrency کار زنده، IOPS ضربان Disk، Bandwidth لولهٔ شبکه. کاربر آنلاین هیچ‌کدام از این‌ها نیست تا ضربدر نرخ کلیک و Latency شود. برگه‌های بعدی فقط با این واحدها نوشته می‌شوند.

**قبلی:** [فصل ۴](04-latency-throughput-utilization.md) | **بعدی:** [فصل ۶ — آناتومی Request](06-anatomy-of-a-backend-request.md)
