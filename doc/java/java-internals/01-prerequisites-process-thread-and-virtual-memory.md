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

# ۱. پیش‌نیازها: Process، Thread و حافظهٔ مجازی از دید OS

**هدف یادگیری:** مدل ذهنی سیستم‌عامل را طوری بسازید که بعداً Heap، Stack و Thread جاوا «جادو» به نظر نرسند.

**پیش‌نیاز:** آشنایی روزمره با ترمینال و مفهوم برنامهٔ در حال اجرا. سینتکس جاوا لازم است؛ دانش عمیق OS لازم نیست.

**خروجی پایان فصل:** بتوانید بگویید JVM یک Process است، هر Java Thread معمولاً به چه چیزی در OS نگاشت می‌شود، و Virtual Memory با «رم فیزیکی» چه فرقی دارد.

---

## ۱.۱ چرا این فصل برای جاوا لازم است؟

وقتی می‌گویید «حافظهٔ جاوا پر شد»، سه لایه ممکن است درگیر باشد:

1. **Heap داخل JVM** — جایی که Objectهای مدیریت‌شده زندگی می‌کنند.
2. **Native Memory فرایند** — Metaspace، Thread Stack، Direct Buffer، کد JIT، Libraryهای C.
3. **محدودیت Container / OS** — cgroup memory limit، OOM Killer، Swap.

بدون جدا کردن این لایه‌ها، Tuning بی‌هدف می‌شود. JVM روی همان قواعدی سوار است که هر Process دیگری: Address Space، Page، Scheduling.

## ۱.۲ Process در برابر Thread

**Process (فرایند):** یک برنامهٔ در حال اجرا با Address Space جدا، Handle فایل، و حداقل یک Thread. وقتی `java -jar app.jar` می‌زنید، OS یک Process جدید می‌سازد؛ آن Process میزبان JVM است.

**Thread (نخ):** واحد زمان‌بندی داخل Process. Threadهای یک Process حافظهٔ مشترک دارند؛ برای همین race condition معنا پیدا می‌کند.

در HotSpot کلاسیک (قبل از Virtual Threadهای Project Loom):

- هر `java.lang.Thread` معمولاً به یک **OS Thread** (پلتفرم) نگاشت می‌شود.
- ساختن هزاران Thread واقعی هزینهٔ Stack و Scheduling دارد.

با **Virtual Thread** (جاوا ۲۱+): تعداد زیاد Task منطقی روی تعداد کم Carrier Thread اجرا می‌شود. جزئیات عملی در [فصل ۱۰](10-threads-from-jvm-view-states-dumps-deadlocks.md) و ارتباط با Blocking در فصل‌های بعدی می‌آید؛ فعلاً کافی است بدانید «Thread جاوا ≠ همیشه یک هستهٔ CPU اختصاصی».

## ۱.۳ Virtual Memory (حافظهٔ مجازی)

هر Process یک فضای آدرس منطقی بزرگ می‌بیند (مثلاً ده‌ها گیگابایت روی ۶۴ بیت). OS این آدرس‌ها را به Pageهای فیزیکی یا Swap نگاشت می‌کند.

مفاهیم کلیدی:

| مفهوم | معنی عملی برای جاوا |
|--------|---------------------|
| Virtual Address | چیزی که Pointer/Reference در سطح ماشین به آن نزدیک است |
| Resident Set (RSS) | صفحاتی که الان در RAM فیزیکی هستند |
| Commit / Reserved | حافظه‌ای که رزرو یا تعهد شده؛ در Container مهم است |
| Page Fault | دسترسی به صفحه‌ای که در RAM نیست → کندی ناگهانی |

`-Xmx` سقف **Heap** را مشخص می‌کند، نه کل حافظهٔ Process. یک JVM با `-Xmx2g` ممکن است ۳ گیگابایت RSS داشته باشد (Metaspace + Threadها + Direct + Code Cache).

## ۱.۴ Stack در سطح OS و ارتباط با جاوا

هر OS Thread یک **Call Stack** دارد: Frameهای تو در تو برای فراخوانی توابع Native و (در JVM) نگه‌داری Frameهای جاوا.

- عمق Recursion زیاد → `StackOverflowError`
- اندازهٔ Stack هر Thread با `-Xss` تنظیم می‌شود (مثلاً ۱ مگابایت)
- هزار Thread × ۱MB ≈ یک گیگابایت فقط برای Stack — قبل از اینکه Heap را لمس کنید

Heap جاوا روی همین Address Space Process قرار دارد، اما مدیریت تخصیص/آزادسازی‌اش با GC است، نه `malloc` مستقیم برنامه‌نویس.

## ۱.۵ CPU، هسته و زمان‌بندی

- **Parallelism:** چند هسته هم‌زمان کار واقعی انجام می‌دهند.
- **Concurrency:** پیشرفت در هم تنیدهٔ چند Task، حتی روی یک هسته.

GC Parallel، Thread Pool اپلیکیشن، و JIT Compiler Threadها همگی برای CPU رقابت می‌کنند. اگر `availableProcessors()` داخل Container عدد میزبان را ببیند (نسخه‌های قدیمی یا تنظیم نادرست)، Thread Pool و GC ممکن است بیش‌ازحد Thread بسازند. در نسخه‌های جدیدتر، آگاهی از cgroup بهتر شده است — جزئیات در [فصل ۲۱](21-production-ops-containers-cds-aot-native-image.md).

## ۱.۶ آزمایش فکری کوتاه

فرض کنید سرویس شما با `-Xmx512m` در Docker با `--memory=512m` اجرا می‌شود:

1. Heap تا ۵۱۲MB رشد می‌کند.
2. Metaspace و Thread Stack و Direct Buffer هم حافظه می‌خواهند.
3. مجموع از سقف Container رد می‌شود → **OOM Killer** فرایند را می‌کشد؛ لزوماً `OutOfMemoryError` جاوا نمی‌بینید.

نتیجه: محدودیت حافظه را همیشه «Heap + سرانهٔ Native» ببینید، نه فقط `-Xmx`.

## ۱.۷ چک‌لیست پیش‌نیاز

- [ ] می‌دانم JVM داخل یک OS Process زندگی می‌کند.
- [ ] تفاوت RSS و `-Xmx` را می‌فهمم.
- [ ] می‌دانم Thread زیاد یعنی Stack زیاد و هزینهٔ Scheduling.
- [ ] OOM سیستم‌عامل را از `OutOfMemoryError` جاوا جدا می‌کنم.

---

**قبلی:** [فهرست مجموعه](00-README.md)  
**بعدی:** [۲. JDK، JRE، JVM و مدل ذهنی HotSpot](02-jdk-jre-jvm-and-hotspot-mental-model.md)
