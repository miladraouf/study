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

# ۸. CPU: Core، Thread، کار CPU-bound در برابر I/O-bound

**هدف یادگیری:** بفهمید چند Core لازم است، چرا هزار Thread روی ۴ Core معقول یا فاجعه است، و سایز CPU را از روی نوع کار بسازید نه از روی تعداد Endpoint.

**پیش‌نیاز:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md) و [فصل ۵](05-units-rps-qps-iops-and-concurrency.md). Thread در جاوا: [java-threads — فصل ۱](../../java/java-threads/01-prerequisites-process-core-concurrency-vs-parallelism.md).

**خروجی پایان فصل:** یک سرویس را CPU-bound یا I/O-bound طبقه‌بندی می‌کنید و برای Peak یک بازهٔ vCPU پیشنهاد می‌دهید.

**قبلی:** [فصل ۷](07-sizing-ram-first-practical-method.md) | **بعدی:** [فصل ۹ — Disk](09-disk-iops-storage-and-logs.md)

---

## ۸.۱ Core کار موازی واقعی است

هر Core منطقی در یک لحظه یک جریان دستور را جلو می‌برد. ۸ vCPU یعنی حداکثر حدود ۸ کار **محاسباتی** هم‌زمان.

Thread برنامه واحد زمان‌بندی است. اگر ۸۰ Thread همه مشغول JSON سنگین باشند، OS آن‌ها را روی ۸ Core نوبتی می‌کند: Context Switch، Cache کثیف، Latency بدتر — نه ۸ برابر سرعت.

قانون:

```text
Threadهای CPU-bound مفید ≈ تعداد vCPU (یا کمی بیشتر)
Threadهای I/O-bound مفید ≈ Concurrency انتظار (تا سقف معقول)
```

## ۸.۲ تست یک‌خطی: منتظر است یا حساب می‌کند؟

زمان خدمت Request را دو تکه کنید:

- **T_cpu** — Parse، رمز، فشرده‌سازی، بیزنس بدون IO؛
- **T_wait** — دیتابیس، HTTP خارجی، Disk، صف.

اگر `T_wait ≫ T_cpu` کار I/O-bound است. اگر برعکس، CPU-bound.

ابزار حس: در Peak، CPU برنامه زیر ۲۰٪ و Latency بالا → I/O یا قفل. CPU بالای ۸۰٪ → محاسبه یا GC.

Profiler (JFR، `perf`، py-spy) حدس را به تابع می‌چسباند.

## ۸.۳ فرمول اولیه برای کار CPU-bound

```text
vCPU_min ≈ (Peak_RPS × T_cpu_seconds) / Target_utilization
```

`Target_utilization` را ۰.۷ بگذارید تا Spike و GC جا داشته باشد.

مثال: ۲۰۰ RPS، هر Request ۱۵ms CPU خالص:

```text
کار CPU در ثانیه = 200 × 0.015 = 3.0 Core-second / second
vCPU_min ≈ 3.0 / 0.7 ≈ 4.3  →  از 6 vCPU شروع کنید
```

اگر GC یا TLS سنگین است، T_cpu را از اندازه‌گیری بگیرید نه از حدس IDE.

## ۸.۴ کار I/O-bound: Core کم، هم‌زمانی زیاد

همان ۲۰۰ RPS، T_cpu برابر ۲ms، T_wait برابر ۸۰ms:

```text
vCPU_min ≈ (200 × 0.002) / 0.7 ≈ 0.6  →  2 vCPU اغلب کافی است
C ≈ 200 × 0.082 ≈ 16 Request زنده
```

اینجا ۲ vCPU و ۱۶ تا ۳۲ Thread (یا Virtual Thread) منطقی است. ۴۸ vCPU خریدن CPU را بیکار می‌گذارد؛ پول باید به دیتابیس یا کاهش T_wait برود.

حد Thread: هر Platform Thread چند صد KB تا ۱MB Stack و هزینهٔ زمان‌بندی دارد. هزاران Platform Thread روی چند Core برای I/O کلاسیک رایج بوده؛ امروز Virtual Thread / Goroutine همان ایده را ارزان‌تر می‌کنند. Pool را در [فصل ۱۶](16-thread-pool-and-connection-pool-sizing.md) به Connection دیتابیس وصل کنید — وگرنه ۱۰۰۰۰ Thread با ۲۰ Connection فقط صف محلی می‌سازند.

## ۸.۵ SMT، vCPU و دروغ Cloud

در بسیاری از Cloudها ۱ vCPU = یک Hardware Thread. دو vCPU روی یک Core فیزیکی با SMT، دو برابر Core کامل نیستند.

Burstable (T-class و مشابه): CPU Credit تمام که شد Utilization «مجاز» شما به کسری از Core می‌افتد. Load Test کوتاه سبز، Production ظهر قرمز. [فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md).

Steal Time بالا یعنی همسایه در Hypervisor سهم شما را می‌خورد؛ متریک CPU مهمان دروغ می‌گوید.

## ۸.۶ GC و فشرده‌سازی: CPU پنهان

در JVM، GC روی همان vCPUها اجرا می‌شود. Heap بزرگ + تخصیص زیاد در هر Request = درصد قابل توجه CPU که در Profiler اپلیکیشن دیده نمی‌شود مگر متریک GC.

فشرده‌سازی HTTP، رمز JWT سنگین در هر Request، تبدیل تصویر، تولید PDF: این‌ها T_cpu را از ۲ms به ۲۰–۲۰۰ms می‌برند و فرمول ۸.۳ را عوض می‌کنند. گاهی بهتر است این کار به Worker جدا با CPU اختصاصی برود تا Latency API را خراب نکند.

## ۸.۷ چند هسته برای شروع؟ جدول تصمیم

| الگوی غالب | نقطهٔ شروع |
|------------|------------|
| CRUD با دیتابیس، JSON کوچک | ۲ تا ۴ vCPU برای API؛ بودجهٔ اصلی دیتابیس |
| JSON/CPU متوسط، ۱۰۰–۳۰۰ RPS | ۴ تا ۸ vCPU؛ با فرمول ۸.۳ چک کنید |
| گزارش، PDF، رمز حجیم | جدا کردن Worker؛ ۸+ روی همان جعبه اغلب اشتباه معماری است |
| Fan-out به ۱۰ سرویس | معمولاً I/O؛ Core کم، Timeout و Pool مهم‌تر |

همیشه یک Core برای OS و sidecar در ماشین مشترک رزرو ذهنی کنید.

## ۸.۸ آزمایش فکری

سرویس Hash رمز عبور با bcrypt در Request ثبت‌نام (مثلاً ۱۰۰ms CPU روی یک Core). Peak برابر ۲۰ ثبت‌نام در ثانیه:

```text
vCPU ≈ (20 × 0.1) / 0.7 ≈ 2.9
```

اگر این کار را داخل همان API عمومی بگذارید، ۲۰ RPS ثبت‌نام می‌تواند ۳ Core را بگیرد و Checkout را خفه کند. راه‌حل سخت‌افزار ۱۶ Core نیست؛ جدا کردن صف و محدود کردن نرخ است ([فصل ۲۹](29-architecture-choices-that-change-hardware.md)).

---

**جمع‌بندی:** vCPU را از `RPS × T_cpu / 0.7` بسازید. اگر T_wait غالب است، Core نخرید — انتظار را کم کنید یا Pool را درست کنید. Thread زیاد برای I/O است نه برای معجزهٔ موازی. Cloud vCPU را با Core فیزیکی یکی نگیرید.

**قبلی:** [فصل ۷](07-sizing-ram-first-practical-method.md) | **بعدی:** [فصل ۹ — Disk](09-disk-iops-storage-and-logs.md)
