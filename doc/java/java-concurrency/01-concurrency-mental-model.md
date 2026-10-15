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

# ۱. مدل ذهنی همزمانی: Concurrency در برابر Parallelism

**هدف یادگیری:** بفهمید همزمانی چه مسئله‌ای را حل می‌کند، با Parallelism چه فرقی دارد، و چرا «چند Thread بیشتر» لزوماً برنامه را سریع‌تر نمی‌کند.

**پیش‌نیاز:** اجرای یک برنامهٔ جاوا با `main`، آشنایی با متد و شیء. مجموعه را از [فهرست](00-README.md) شروع کرده‌اید.

**خروجی پایان فصل:** می‌توانید برای یک سناریوی واقعی بگویید هدف Concurrency است یا Parallelism، و سه دلیل رایج برای ورود Thread را نام ببرید.

---

## ۱. یک برنامهٔ تک‌نخی چه شکلی است؟

در ساده‌ترین مدل، JVM یک Thread اپلیکیشن می‌سازد و `main` را روی آن اجرا می‌کند. دستورها **یکی‌یکی** پیش می‌روند: اگر متد ۱۰ ثانیه I/O (ورودی/خروجی) بکند، تا تمام نشود کار بعدی شروع نمی‌شود.

این مدل ذهنی درست و ارزشمند است. پیچیدگی وقتی شروع می‌شود که **بیش از یک مسیر اجرا** همزمان «در حال پیشرفت» باشند.

## ۲. Concurrency یعنی چه؟

**Concurrency (همزمانی)** یعنی ساختار برنامه طوری باشد که چند Task بتوانند **در هم پیش بروند** — حتی روی یک Core. زمان‌بند OS تکه‌تکه به هر Task CPU می‌دهد (Preemption). از دید شما، چند کار «هم‌زمان» جلو می‌روند؛ از دید یک Core در هر لحظه معمولاً یکی در حال اجرای Instruction است.

مثال: وب‌سرور روی یک CPU هم Request کاربر A را می‌خواند، هم وقتی A منتظر دیسک است Request کاربر B را پردازش می‌کند.

## ۳. Parallelism یعنی چه؟

**Parallelism (توازی)** یعنی چند کار **واقعاً در یک لحظه** روی چند Core / چند Hardware Thread اجرا شوند. هدف معمولاً Throughput یا کوتاه کردن زمان یک کارِ قابل‌تقسیم است (مثلاً ضرب ماتریس).

رابطه:

- Concurrency یک ویژگی **طراحی** است: «چند کار در هم».
- Parallelism یک ویژگی **اجرا** است: «چند کار در یک لحظه روی سخت‌افزار».
- می‌توان Concurrent بود بدون Parallel (یک Core، چند Task).
- می‌توان Parallel بود روی داده‌های کاملاً جدا بدون درگیری قفل.

قفل‌ها بیشتر وقتی لازم می‌شوند که Concurrency با **Shared Mutable State** ترکیب شود. جزئیات در [فصل ۳](03-shared-mutable-state-races-and-critical-section.md).

## ۴. سه دلیل درست برای همزمانی در جاوا

| دلیل | مثال | اشتباه رایج |
|------|------|-------------|
| هم‌پوشانی I/O | خواندن شبکه در حالی که CPU آزاد است | ساخت هزار Thread برای I/O بدون Pool |
| پاسخ‌گویی | UI یا Accept اتصال در حالی که کار سنگین جداست | کار سنگین روی همان Thread که باید پاسخ بدهد |
| استفاده از چند Core | پردازش CPU-bound قابل‌تقسیم | قفل سراسری که همه را دوباره سری می‌کند |

دلیل **نادرست**: «با Thread بیشتر حتماً سریع‌تر می‌شود». اگر کار سریال است، یا همه منتظر یک قفل/یک دیسک‌اند، Thread اضافه فقط Context Switch و حافظه می‌خورد.

## ۵. Throughput، Latency و Utilization

سه متریک که نباید قاطی شوند:

- **Latency:** چقدر طول می‌کشد یک کار تمام شود (از دید یک Request).
- **Throughput:** چند کار در واحد زمان تمام می‌شود.
- **Utilization:** چند درصد CPU/دیسک واقعاً کار می‌کند.

افزایش Thread گاهی Throughput را بالا می‌برد و Latency را خراب می‌کند (صف انتظار، Contention). طراحی خوب مشخص می‌کند کدام متریک هدف است.

## ۶. Task در برابر Thread

**Task (کار)** واحد منطقی کار است: «این سفارش را پردازش کن».  
**Thread** کارگر OS/JVM است که Task را اجرا می‌کند.

از Java 5 به بعد الگوی درست معمولاً این است: Task را به `ExecutorService` بدهید، نه اینکه برای هر کار `new Thread` بسازید. جزئیات در [فصل ۱۳](13-executorservice-submitting-tasks.md). Virtual Thread (جاوا ۲۱) هزینهٔ Thread را خیلی کم می‌کند، ولی مدل ذهنی Task هنوز معتبر است — [فصل ۲۵](25-virtual-threads-pinning-structured-concurrency.md).

## ۷. آزمایش فکری

یک APIی پرداخت دارید:

1. اعتبارسنجی ورودی (CPU کوتاه)
2. فراخوانی بانک (I/O حدود ۲۰۰ms)
3. نوشتن در دیتابیس (I/O)
4. تولید PDF رسید (CPU متوسط)

کجا Concurrency مفید است؟ هم‌پوشانی مرحلهٔ ۲ و ۳ برای *Requestهای مختلف*، نه لزوماً موازی کردن مرحلهٔ ۱ یک Request. اگر همهٔ Threadها روی یک `synchronized` دور موجودی حساب قفل شوند، Parallelism سخت‌افزار هدر می‌رود.

## ۸. جمع‌بندی

- Concurrency = چند کار در هم؛ Parallelism = چند کار در یک لحظه روی چند Core.
- Thread ابزار است، نه هدف.
- قبل از قفل بپرسید: آیا اصلاً State مشترک لازم است؟

---

**قبلی:** [فهرست مجموعه](00-README.md) · **بعدی:** [۲. Process، Thread و Core](02-process-thread-core-and-scheduling.md)
