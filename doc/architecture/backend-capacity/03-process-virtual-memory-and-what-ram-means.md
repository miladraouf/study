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

# ۳. Process، حافظهٔ مجازی و معنی واقعی مصرف RAM

**هدف یادگیری:** عدد RAM در Task Manager / `htop` / داشبورد Cloud را به اجزایش بشکنید تا «برنامه‌ام چقدر حافظه می‌خواهد» دیگر یک عدد مبهم نباشد.

**پیش‌نیاز:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md). عمق OS در [computers-networks — فصل ۲۰](../../network/computers-networks/20-virtual-memory-and-process-address-space.md).

**خروجی پایان فصل:** تفاوت Virtual Size، RSS، Heap و Page Cache را می‌گویید و می‌دانید کدام را برای خرید RAM جمع می‌کنید.

**قبلی:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md) | **بعدی:** [فصل ۴ — Latency و Throughput](04-latency-throughput-utilization.md)

---

## ۳.۱ Process یعنی قرارداد با سیستم‌عامل

وقتی بک‌اند را اجرا می‌کنید، OS یک Process می‌سازد: فضای آدرس مجازی، حداقل یک Thread، جدول فایل‌های باز، و حق استفاده از CPU.

برنامه «همهٔ RAM ماشین» را نمی‌بیند. یک فضای آدرس مجازی می‌بیند که ممکن است بزرگ‌تر از RAM فیزیکی باشد. OS صفحات را به RAM واقعی، به Disk (Swap)، یا به هیچ‌جا (هنوز تخصیص داده نشده) نگاشت می‌کند.

پس «من ۸ گیگ به JVM دادم» با «ماشین ۸ گیگ RAM دارد» یکی نیست. JVM ممکن است ۸ گیگ Heap بخواهد به‌علاوهٔ Metaspace، Thread Stack، Direct Buffer و کد JIT — و OS هنوز Page Cache جدا می‌خواهد.

## ۳.۲ چهار عدد که همیشه قاطی می‌شوند

| عدد | یعنی چه | برای خرید RAM؟ |
|-----|---------|----------------|
| **Virtual Size / VIRT / Commit** | فضای آدرس رزروشده؛ خیلی از آن هنوز در RAM نیست | خیر؛ معمولاً گمراه‌کننده است |
| **RSS / Working Set** | صفحات الان در RAM فیزیکی | بله؛ نزدیک‌ترین عدد «این Process چقدر جا گرفته» |
| **Heap Used** (JVM و مشابه) | Objectهای زنده داخل Heap | بخشی از RSS؛ نه همه |
| **Heap Max (`-Xmx`)** | سقف Heap؛ ممکن است تا اینجا رشد کند | باید در ماشین جا شود، حتی اگر الان Used کمتر است |

در لینوکس `top`: ستون `VIRT` را برای سایز نخوانید؛ `RES` را بخوانید. در ویندوز Working Set تقریباً معادل RSS است. در Docker، Limit حافظه روی RSS+Cache کانتینر اعمال می‌شود نه روی Heap Alone.

## ۳.۳ چرا Heap کوچک‌تر از RSS است

یک Process جاوا با `-Xmx=2g` ممکن است RSS برابر ۳.۲g نشان بدهد. بقیه از کجاست؟

```text
RSS ≈
  Heap (Used تا Max، بسته به GC)
  + Metaspace / کلاس‌ها
  + Code Cache (JIT)
  + Thread Stackها (هر Thread چند صد KB تا ۱MB)
  + Direct ByteBuffer / Native
  + کتابخانه‌های .so/.dll
  + حافظهٔ Allocator بومی
```

اگر ۲۰۰ Thread داشته باشید و هر Stack برابر ۱MB رزرو شود، فقط Stack حدود ۲۰۰MB است. Connectionهای TLS هم Buffer بومی می‌گیرند. جزئیات JVM در [java-internals](../../java/java-internals/00-README.md)؛ جمع عملی برای سایز در [فصل ۷](07-sizing-ram-first-practical-method.md) و [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md).

در پایتون/Node داستان نام‌ها عوض می‌شود، منطق یکی است: Heap زبان + Stack + بافر بومی + کتابخانه.

## ۳.۴ Page Cache: حافظه‌ای که «مال برنامه» نیست ولی حیاتی است

سیستم‌عامل فایل‌های خوانده‌شده را در RAM نگه می‌دارد. این **Page Cache** است. اگر دیتابیس ۱۰۰ گیگ فایل دارد و ماشین ۱۲۸ گیگ RAM، بخش بزرگی از RAM ممکن است Cache همان فایل‌ها باشد.

این حافظه:

- در RSS فرآیند دیتابیس به‌طور کامل دیده نمی‌شود (بستگی به موتور؛ PostgreSQL Shared Buffer جداست، بقیه اغلب Cache OS است)؛
- وقتی برنامهٔ دیگر RAM بخواهد، OS Cache را پس می‌گیرد؛
- اگر Cache گرم باشد، Disk خوانده نمی‌شود.

پس داشبوردی که می‌گوید «RAM ۹۰٪ پر است» روی یک سرور دیتابیس لزوماً خطر نیست؛ ممکن است Cache سالم باشد. خطر وقتی است که RSS خود Process + حداقل Cache لازم برای Working Set از RAM بیشتر شود و Swap شروع شود.

## ۳.۵ Swap: RAM تقلبی با قیمت Disk

وقتی RAM کم است، OS صفحات سرد را به Disk می‌نویسد. از نظر برنامه حافظه هنوز «هست»، از نظر Latency فاجعه است: دسترسی‌ای که باید نانوثانیه باشد، میلی‌ثانیه می‌شود.

برای بک‌اند Latency-حساس (API، دیتابیس OLTP):

- Swap را به‌عنوان ظرفیت حساب نکنید؛
- اگر Swap فعال و در حال استفاده است، شما از قبل RAM کم آورده‌اید؛
- در کانتینر، Limit حافظه بدون Swap مشخص یعنی OOM Kill به‌جای کند شدن بی‌صدا.

برای Job شبانهٔ Batch گاهی Swap قابل‌تحمل است؛ برای Checkout فروشگاه خیر.

## ۳.۶ Overcommit و دروغ رزرو

لینوکس ممکن است به چند Process اجازه بدهد بیشتر از RAM واقعی «وعده» حافظه بدهند (Overcommit). وعده تا وقتی صفحه لمس نشود ارزان است. وقتی همه هم‌زمان لمس کنند، OOM می‌آید.

اثر عملی: `VIRT` بزرگ وحشتناک نیست؛ رشد RSS در Peak وحشتناک است. تست ظرفیت باید Peak واقعی را لمس کند، نه Startup. Load Test در [فصل ۲۱](21-load-testing-and-reading-results.md).

## ۳.۷ چند Process روی یک ماشین

اگر API و PostgreSQL و Redis روی یک VM هشت گیگی باشند:

```text
RAM ماشین
  − Kernel و OS (حداقل چند صد MB)
  − RSS برنامه
  − RSS دیتابیس (Shared Buffer + فرآیندها)
  − RSS ردیس
  − Page Cache که می‌خواهید گرم بماند
  − Headroom (Spike، GC، آنتی‌ویروس، Agent مانیتورینگ)
  = باقی‌ماندهٔ واقعی
```

جمع سقف‌ها (`-Xmx` + `shared_buffers` + `maxmemory` ردیس) باید **کمتر** از RAM ماشین باشد، نه مساوی. overlap و Headroom در [فصل ۲۴](24-multi-process-machines-and-shared-resources.md).

## ۳.۸ Mini-lab: عدد را از ماشین خودتان بخوانید

روی لینوکس / WSL:

```bash
ps -o pid,rss,vsz,comm -p <PID>
# RSS و VSZ به کیلوبایت
```

روی ویندوز PowerShell:

```powershell
Get-Process -Id <PID> | Select-Object WorkingSet64, VirtualMemorySize64, PagedMemorySize64
```

برای جاوا، کنارش:

```bash
jcmd <PID> VM.native_memory summary
# یا
jstat -gc <PID>
```

سه عدد را کنار هم بگذارید: Working Set OS، Heap Used، Heap Max. اگر Working Set خیلی بزرگ‌تر از Heap Max است، Native/Thread/Cache را دنبال کنید نه «JSON بزرگ».

---

**جمع‌بندی:** RAM خریدنی، RAM فیزیکی است. عدد مفید RSS / Working Set در Peak است، به‌علاوهٔ Page Cache لازم و Headroom. VIRT و «حس پر بودن RAM» روی سرور دیتابیس اغلب دروغ می‌گویند. Heap فقط یک تکه از داستان است.

**قبلی:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md) | **بعدی:** [فصل ۴ — Latency و Throughput](04-latency-throughput-utilization.md)
