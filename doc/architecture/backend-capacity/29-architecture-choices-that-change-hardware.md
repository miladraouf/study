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

# ۲۹. تصمیم معماری که سخت‌افزار را عوض می‌کند

**هدف یادگیری:** ببینید انتخاب‌های طراحی (همگام/ناهمگام، مونولیت/سرویس، Cache، مکان داده) ضریب منبع را عوض می‌کنند — اغلب بیشتر از یک Flavor بالاتر.

**پیش‌نیاز:** [فصل ۱۸](18-caching-queues-and-hardware-multipliers.md)، [فصل ۲۲](22-scaling-vertical-horizontal-saturation.md)، [فصل ۲۸](28-worked-examples-payment-report-chat.md)

**خروجی پایان فصل:** قبل از خرید، لیست تصمیم‌های معماری با اثر CPU/RAM/QPS/RTT را برای سیستم خودتان پر می‌کنید.

**قبلی:** [فصل ۲۸](28-worked-examples-payment-report-chat.md) | **بعدی:** [فصل ۳۰ — آزمایشگاه](30-hands-on-labs-and-expert-projects.md)

---

## ۲۹.۱ سخت‌افزار معلول معماری است

دو سیستم با RPS برابر می‌توانند ۱۰× منبع مختلف بخواهند. قبل از Procurement، این تصمیم‌ها را قفل کنید. جزئیات تجزیهٔ سرویس: [microservices](../microservices/00-README.md).

## ۲۹.۲ همزمانی مرز تراکنش

کار خارجی داخل تراکنش: T_hold و قفل و L دیتابیس بالا. Outbox + Worker: WAL کمی بیشتر، Pool کوچک، SLO کاربر با پیام «در حال پردازش» عوض می‌شود.

اثر ظرفیت: اغلب کاهش شدید Connection و قفل، افزایش Disk صف. برای پرداخت (۲۸.۱) این تصمیم از افزودن Core مهم‌تر است.

## ۲۹.۳ چت‌چت در برابر دادهٔ محلی

یک Request که ۸ سرویس را سریالی با RTT برابر ۵ms صدا می‌زند: ۴۰ms کف شبکه + ۸× شکست‌پذیری. Concurrency API بالا، CPU هر سرویس پایین.

جایگزین: Join در DB، BFF، یا موازی‌سازی با سقف. اثر: کمتر L، کمتر ماشین، بیشتر وابستگی داده.

میکروسرویس بدون بودجهٔ RTT یعنی خرید RAM برای Threadهای منتظر.

## ۲۹.۴ همگام در برابر صف برای Spike

همگام: ماشین را برای Peak رویداد می‌خرید. صف: ماشین Worker را برای نرخ پایدار می‌خرید؛ Disk Broker برای عمق.

اگر کسب‌وکار تأخیر را می‌پذیرد، صف ارزان‌ترین Scale افقی است. اگر نه (موجودی لحظه‌ای)، باید Peak را بخرید یا طراحی موجودی را عوض کنید.

## ۲۹.۵ جایی که داده می‌نشیند

| تصمیم | اثر |
|--------|------|
| API و DB یک AZ | RTT کم، Pool کوچک |
| DB آن‌ور قاره‌ | T_wait و L زیاد |
| فایل از API | NIC و RAM |
| فایل از Object Storage | API لاغر |
| ۱۰ سال داده روی OLTP | Working Set و Vacuum |
| Archive سرد | RAM DB کوچک‌تر |

مکان داده تصمیم ظرفیت است.

## ۲۹.۶ Cache به‌عنوان معماری نه وصله

Cache بعد از فروپاشی اضافه کردن، Stampede می‌سازد. Cache از روز اول با سقف و Invalidation، QPS را جابه‌جا می‌کند و یک ماشین Redis وارد بودجه می‌کند. بدون Invalidate، صحت می‌شکند — ظرفیت بی‌معنی می‌شود.

## ۲۹.۷ یک Writer در برابر Shard

یک Primary: ساده‌تر، سقف عمودی. Shard روی کلید: Throughput نوشتن، پیچیدگی Query و RAM چند‌تکه.

تا وقتی قفل و WAL روی یک ماشین با Headroom جا می‌شود، Shard نکنید تا «آینده». Shard زود یعنی چند Working Set و چند Backup برای ترافیک کم.

## ۲۹.۸ Monolith ماژولار در برابر سرویس‌های زیاد

یک Process: یک Heap، یک Pool، یک داشبورد ظرفیت. چند سرویس: جمع Pool روی DB، تکرار Baseline RAM (هر JVM ۵۰۰MB+)، شبکه داخلی.

برای تیم کوچک، Monolith اغلب **کم‌منبع‌تر** است. سرویس را وقتی مرز بار یا تیم اجباری است جدا کنید نه برای مد.

## ۲۹.۹ Idempotency و Retry

بدون Idempotency، Retry موبایل QPS نوشتن را در اختلال چند برابر می‌کند — همان لحظه‌ای که DB ضعیف است. کلید Idempotent ظرفیت دفاعی است.

Timeout کوتاه: L را کران می‌کند. Timeout ۳۰s: یک Downstream کند کل RAM را پر می‌کند.

## ۲۹.۱۰ چک‌لیست قبل از خرید Flavor بعدی

1. N+1 و Payload چاق حذف شده؟
2. کار خارجی داخل تراکنش نیست؟
3. گزارش روی Primary نیست؟
4. RTT به DB حداقل معقول است؟
5. جمع Poolها روی کاغذ است؟
6. Spike می‌تواند صف شود یا باید همگام بماند؟
7. فایل بزرگ از API رد نمی‌شود؟

اگر یکی از این‌ها قرمز است، خرید CPU همان را گران‌تر تکرار می‌کند.

---

**جمع‌بندی:** معماری ضریب λ، S و L را عوض می‌کند. تراکنش کوتاه، کمتر چت‌چت، صف آگاهانه، مکان داده، و سقف Retry اغلب بیشتر از یک سایز ماشین اثر دارند. سرویس زیاد Baseline RAM و Pool را ضرب می‌کند. اول کار را ارزان کنید، بعد منبع بخرید.

**قبلی:** [فصل ۲۸](28-worked-examples-payment-report-chat.md) | **بعدی:** [فصل ۳۰ — آزمایشگاه](30-hands-on-labs-and-expert-projects.md)
