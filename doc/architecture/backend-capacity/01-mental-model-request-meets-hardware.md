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

# ۱. مدل ذهنی: وقتی کاربر کلیک می‌کند، سخت‌افزار چه می‌کند

**هدف یادگیری:** یک Request (درخواست) را از کلیک کاربر تا پاسخ، روی سخت‌افزار واقعی دنبال کنید تا «برنامه» و «سرور» دیگر دو دنیای جدا نباشند.

**پیش‌نیاز:** هیچ؛ اگر CPU و RAM را فقط به‌عنوان نام می‌شناسید، [computers-networks — فصل ۴](../../network/computers-networks/04-cpu-ram-storage-and-bus.md) کمک می‌کند ولی برای شروع لازم نیست.

**خروجی پایان فصل:** مسیر یک Request را در شش ایستگاه نام می‌برید و برای هر ایستگاه می‌گویید کدام منبع سخت‌افزاری درگیر است.

**قبلی:** [فهرست](00-README.md) | **بعدی:** [فصل ۲ — چهار منبع](02-four-resources-cpu-ram-disk-network.md)

---

## ۱.۱ برنامه روی هوا اجرا نمی‌شود

بک‌اند یک فایل روی Disk است. سیستم‌عامل آن را به Process (فرایند) تبدیل می‌کند. Process روی CPU دستور اجرا می‌کند، بایت‌ها را در RAM نگه می‌دارد، در صورت نیاز از Disk می‌خواند، و از NIC (کارت شبکه) Packet می‌فرستد.

اگر این چهار کار را نبینید، تصمیم‌هایی مثل «۱۶ گیگ RAM بخر» یا «دیتابیس ضعیف است» فقط برچسب‌اند.

مدل کوتاه:

```text
کاربر
  → شبکه (Packet، Bandwidth، Latency)
  → Process بک‌اند (CPU + RAM)
  → شبکه داخلی
  → Process دیتابیس (CPU + RAM + Disk)
  → برگشت همان مسیر
```

هر فلش یک صف و یک منبع اشغال‌شده است. برنامهٔ شما فقط یکی از این Processهاست.

## ۱.۲ شش ایستگاه یک Request معمولی

فرض کنید کاربر دکمهٔ «موجودی حساب» را می‌زند. Endpoint چیزی شبیه `GET /accounts/42/balance` است.

### ایستگاه ۱ — دستگاه کاربر و اینترنت

مرورگر یک HTTP Request می‌سازد. بایت‌ها از موبایل یا لپ‌تاپ به اینترنت می‌روند. این بخش معمولاً خارج از کنترل شماست، ولی Latency شبکهٔ کاربر را به p99 شما اضافه می‌کند. جزئیات Packet در [computers-networks — فصل ۱۲](../../network/computers-networks/12-network-mental-model-packets-and-layers.md).

### ایستگاه ۲ — ورود به ماشین شما

Packet به NIC سرور می‌رسد. Kernel آن را در Buffer شبکه می‌گذارد، به Socket برنامه تحویل می‌دهد. اگر Connectionهای نیمه‌باز زیاد باشند، این Buffer پر می‌شود — قبل از اینکه کد شما حتی اجرا شود.

منبع درگیر: Network و کمی CPU کرنل.

### ایستگاه ۳ — پذیرش در برنامه

یک Thread، Worker یا Event Loop بیدار می‌شود، Header را می‌خواند، Body را در RAM کپی می‌کند، Routing می‌کند. تا همین‌جا چند کیلوبایت تا چند مگابایت RAM برای این Request زنده است.

منبع درگیر: RAM (بافر درخواست) و یک واحد اجرا (Thread/CPU).

### ایستگاه ۴ — کار دامنه

ممکن است JSON Parse شود، یک Object در Heap ساخته شود، Cache چک شود، یا دو Query به دیتابیس برود. اگر Cache Hit باشد، Disk دیتابیس درگیر نمی‌شود. اگر Miss باشد، مسیر ادامه دارد.

منبع درگیر: CPU برای Parse/منطق؛ RAM برای Objectها؛ Network به سمت دیتابیس.

### ایستگاه ۵ — دیتابیس

دیتابیس خودش یک برنامه است با RAM و Disk خودش. Query را Parse می‌کند، از Buffer Cache (اگر صفحه در RAM باشد) یا از Disk می‌خواند، قفل می‌گیرد، نتیجه را برمی‌گرداند. عمق این ایستگاه در [فصل ۱۱](11-database-as-hardware-consumer.md) و [فصل ۱۵](15-database-load-qps-working-set-indexes.md).

منبع درگیر: CPU دیتابیس، RAM (Working Set)، Disk IOPS، Connection (که خودش RAM و فایل است).

### ایستگاه ۶ — پاسخ و آزادسازی

JSON ساخته می‌شود، روی Socket نوشته می‌شود، Thread آزاد می‌شود، Objectها بعداً توسط GC یا Allocator پس گرفته می‌شوند. اگر پاسخ را در RAM نگه دارید (مثلاً لاگ کامل Body)، منبع دیرتر آزاد می‌شود.

منبع درگیر: CPU سریالایز، Network خروجی، RAM تا پایان GC/آزادسازی.

## ۱.۳ چرا «کند بودن» یک تشخیص نیست

کاربر می‌گوید سیستم کند است. این جمله چهار معنی کاملاً متفاوت دارد:

| حس کاربر | معنی سخت‌افزاری محتمل |
|----------|------------------------|
| دکمه دیر جواب می‌دهد | Latency بالا: صف، قفل دیتابیس، Disk، یا شبکه |
| گاهی Timeout می‌شود | اشباع: Pool پر، CPU ۱۰۰٪، یا Connection تمام |
| بعد از چند ساعت می‌میرد | نشت RAM یا رشد Disk (Log/WAL) |
| فقط ظهر خراب است | Peak ترافیک؛ ظرفیت برای میانگین خریده شده |

بدون مدل ایستگاهی، هر چهار مورد را با «RAM اضافه کن» درمان می‌کنید. گاهی جواب است؛ خیلی وقت‌ها فقط صورت‌حساب را بزرگ می‌کند. تشخیص روشمند در [فصل ۲۶](26-finding-the-bottleneck.md).

## ۱.۴ برنامه، Runtime و سیستم‌عامل سه لایهٔ مصرف‌اند

وقتی می‌گویید «برنامه‌ام ۲ گیگ RAM می‌گیرد»، معمولاً سه چیز مخلوط شده:

1. **کد و دادهٔ شما** — Objectها، Cache داخلی، Buffer درخواست.
2. **Runtime** — JVM Heap و Metaspace، یا Interpreter پایتون، یا Node Heap؛ به‌علاوهٔ Thread Stack.
3. **سیستم‌عامل** — Page Cache فایل‌ها، Buffer سوکت، کتابخانه‌های Shared.

دیتابیس لایهٔ چهارمی هم دارد: صفحات جدول در Shared Buffer خودش، و Page Cache سیستم‌عامل روی همان فایل‌ها. دو بار شمردن این حافظه دام رایجی است؛ در [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) و [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md) جدا می‌شود.

## ۱.۵ یک آزمایش فکری

یک سرویس با این فرض‌ها:

- ۱۰۰ درخواست در ثانیه؛
- هر درخواست ۲۰ms روی CPU برنامه و ۸۰ms منتظر دیتابیس؛
- هر درخواست در مدت زندگی‌اش حدود ۲MB در RAM برنامه نگه می‌دارد.

سؤال: چند کار هم‌زمان در برنامه زنده است؟ اگر میانگین سرویس ۱۰۰ms باشد، طبق Little's Law (جزئیات در [فصل ۲۷](27-littles-law-queues-and-p99.md)):

```text
Concurrency ≈ 100 Request/s × 0.1 s = 10 Request زنده
RAM حدودی این بخش ≈ 10 × 2MB = 20MB
```

۲۰MB برای Payload زنده کوچک است. پس اگر این سرویس ۸ گیگ RAM می‌خورد، علت جای دیگری است: Heap بزرگ، Cache، Connection، یا Runtime. مدل ذهنی همین کار را می‌کند: عدد را به ایستگاه می‌چسباند.

## ۱.۶ مرز این فصل

این فصل سخت‌افزار را طراحی نمی‌کند و فرمول خرید سرور نمی‌دهد. فقط نقشه است. از [فصل ۲](02-four-resources-cpu-ram-disk-network.md) هر منبع جداگانه تعریف می‌شود؛ از [فصل ۷](07-sizing-ram-first-practical-method.md) عدد RAM ساخته می‌شود؛ از [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md) ترافیک به RPS تبدیل می‌شود.

---

**جمع‌بندی:** بک‌اند یعنی Process روی ماشین. هر Request چند ایستگاه را طی می‌کند و در هر ایستگاه CPU، RAM، Disk یا Network را اشغال می‌کند. «کند» و «کم‌بود RAM» تشخیص نیستند؛ باید بگویید کدام ایستگاه و کدام منبع.

**قبلی:** [فهرست](00-README.md) | **بعدی:** [فصل ۲ — چهار منبع](02-four-resources-cpu-ram-disk-network.md)
