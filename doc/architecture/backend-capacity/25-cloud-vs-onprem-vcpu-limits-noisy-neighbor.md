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

# ۲۵. Cloud در برابر On-Prem: vCPU، Limit و Noisy Neighbor

**هدف یادگیری:** عددهای کاتالوگ Cloud را به منبع واقعی ترجمه کنید و دام Burst، Steal و سقف پنهان را در برگهٔ ظرفیت بگذارید.

**پیش‌نیاز:** [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) و [فصل ۲۱](21-load-testing-and-reading-results.md)

**خروجی پایان فصل:** برای یک Flavor ابری می‌گویید کدام عدد تضمینی است، کدام Burst است، و Test را چقدر باید نگه دارید تا دروغ نگوید.

**قبلی:** [فصل ۲۴](24-multi-process-machines-and-shared-resources.md) | **بعدی:** [فصل ۲۶ — Bottleneck](26-finding-the-bottleneck.md)

---

## ۲۵.۱ کاتالوگ ≠ سخت‌افزار روی میز

در On-Prem معمولاً Core فیزیکی، RAM و کنترلر دیسک را می‌شناسید. در Cloud:

- **vCPU** ممکن است Hyper-Thread باشد؛
- RAM ممکن است reserved برای Hypervisor کم شود؛
- دیسک اغلب شبکه‌ای است با IOPS و Throughput سقف‌دار؛
- همسایهٔ فیزیکی (Noisy Neighbor) Steal می‌سازد.

برگهٔ فصل ۱۲ را با ستون «تضمین / Burst / نامشخص» پر کنید.

## ۲۵.۲ CPU Credit و کلاس Burstable

کلاس‌های T و مشابه: پایهٔ CPU کسری از vCPU است؛ Credit برای Spike. Test پنج‌دقیقه‌ای عالی، خدمت دوساعتهٔ ظهر مرده.

برای ظرفیت پایدار: Flavor غیر Burstable، یا مدل را روی **Baseline** بگذارید نه روی Turbo لحظه‌ای.

متریک Credit و Steal را در داشبورد ظرفیت داشته باشید.

## ۲۵.۳ دیسک ابری: gp، io، IOPS جداگانه

اغلب:

- IOPS و MB/s سقف جدا دارند و به اندازهٔ Volume وابسته‌اند؛
- Burst روی حجم کوچک؛
- Latency بالاتر از NVMe محلی؛ `fsync` Commit را گران می‌کند.

WAL روی Volume با Latency بد = Pool بزرگ‌تر لازم ([فصل ۱۰](10-network-bandwidth-payload-and-connections.md) و [۱۱](11-database-as-hardware-consumer.md)). گاهی پول Flavor CPU را باید به کلاس دیسک داد.

Snapshot و Backup ذخیره‌سازی ممکن است IO پنهان بگذارند؛ زمان‌بندی مهم است.

## ۲۵.۴ شبکه و NAT Gateway

Bandwidth Instance سقف دارد. ترافیک بین AZ هزینه و RTT دارد. NAT، Load Balancer و اتصال Private Link هرکدام حد Connection/PPS دارند.

خروجی بزرگ به اینترنت (دانلود) قبض و سقف NIC را با هم می‌زند. Object Storage مستقیم از کلاینت، API را از لوله خارج می‌کند.

## ۲۵.۵ Limitهای حساب، نه فقط ماشین

Quota: تعداد Instance، IOPS کل منطقه، IP، Load Balancer. Auto-scale به سقف حساب می‌خورد نه به فیزیک. این را در رویداد [فصل ۱۴](14-estimating-traffic-dau-peak-rps.md) از قبل بالا ببرید.

## ۲۵.۶ Noisy Neighbor و Dedicated

Steal Time پایدار بالا یعنی همسایه. حرکت: جابه‌جایی Host، کلاس Dedicated، یا منطقهٔ دیگر. On-Prem معادل: VMهای دیگر روی همان Hypervisor — همان جدول بودجهٔ [فصل ۲۴](24-multi-process-machines-and-shared-resources.md) در لایهٔ بالاتر.

## ۲۵.۷ کانتینر مدیریت‌شده و «بی‌سرور»

FaaS: CPU/RAM کوتاه، Cold Start، سقف Concurrency حساب. ظرفیت را با ماشین ۸GiB مقایسه نکنید؛ با محدودیت Invocation و Downstream DB مقایسه کنید. Connection Pool per Instance در Scale به صفر و صد، دیتابیس را می‌شکند مگر Proxy اتصال (RDS Proxy و مشابه).

## ۲۵.۸ On-Prem چه چیزی را ساده‌تر می‌کند؟

پیش‌بینی Latency دیسک محلی، نبود Burst پنهان، کنترل همسایه. سخت‌تر: خرید طولانی، خرابی سخت‌افزار، ظرفیت مازاد خریده‌شده.

هیبرید: DB حساس به IO روی فلز/دیسک محلی؛ API افقی روی Cloud. تصمیم معماری با اثر ظرفیت ([فصل ۲۹](29-architecture-choices-that-change-hardware.md)).

## ۲۵.۹ چک‌لیست Flavor

- Burstable است؟ Test ≥ ۳۰–۶۰ دقیقه؛
- IOPS Volume در Peak پایدار چیست؟
- سقف Network Instance؟
- Steal در همان ساعت شلوغ هفته؟
- Quota حساب برای رویداد؟
- RTT به DB اگر چند AZ است؟

---

**جمع‌بندی:** در Cloud ظرفیت را با سقف تضمینی بخوانید نه با اوج تبلیغاتی. Burst CPU/دیسک Test کوتاه را فریب می‌دهد. دیسک شبکه‌ای Latency Commit را عوض می‌کند. Quota و Proxy اتصال بخشی از برگه‌اند. Steal یعنی همسایه، نه کد شما.

**قبلی:** [فصل ۲۴](24-multi-process-machines-and-shared-resources.md) | **بعدی:** [فصل ۲۶ — Bottleneck](26-finding-the-bottleneck.md)
