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

# راهنمای ارتباط سخت‌افزار و بک‌اند؛ از صفر تا Capacity Planning سطح Expert

این مجموعه برای برنامه‌نویس بک‌اندی است که API می‌نویسد، Query می‌زند و سرویس را Deploy می‌کند، اما وقتی از او می‌پرسند «چقدر RAM لازم است؟» یا «این دیتابیس چند درخواست در ثانیه را تحمل می‌کند؟» جوابی جز حدس ندارد.

سؤال درست این نیست که «سرور چند گیگ باید باشد». سؤال درست این است:

> این نرم‌افزار در هر ثانیه **چه کاری** روی CPU، RAM، Disk و Network می‌گذارد، و آن کار را با چه **هم‌زمانی** و چه **تأخیری** باید تمام کند؟

سخت‌افزار چهار منبع کمیاب می‌فروشد. برنامهٔ بک‌اند همان چهار منبع را مصرف می‌کند. Capacity Planning (برنامه‌ریزی ظرفیت) یعنی این مصرف را اندازه بگیرید، به عدد تبدیل کنید، و ماشین را با Headroom (ذخیرهٔ اطمینان) بخرید — نه از روی کاتالوگ، و نه از روی ترس.

> یک Request (درخواست) جادو نیست. از Socket وارد می‌شود، روی یک Thread یا Coroutine می‌نشیند، چند بایت در RAM نگه می‌دارد، چند دور به Database می‌رود، و روی Disk یا Network جواب می‌دهد. هر کدام از این قدم‌ها یک منبع را اشغال می‌کند.

## ۱. موضوع در یک نگاه

سه لایه که باید همیشه جدا بمانند:

1. **کار** — یک HTTP Request، یک Job، یک Query؛ واحدی که کاربر حس می‌کند.
2. **منبع** — CPU، RAM، Disk I/O، Network؛ چیزی که ماشین واقعاً دارد.
3. **محدودیت نرم‌افزاری** — Thread Pool، Connection Pool، قفل، صف؛ چیزی که قبل از تمام شدن سخت‌افزار شما را خفه می‌کند.

جریان ذهنی روزمره:

```text
کار را تعریف کنید (RPS، اندازهٔ Payload، چند Query در هر Request)
  → بگویید CPU-bound است یا I/O-bound
  → هم‌زمانی را با Little's Law تخمین بزنید
  → RAM را از Working Set + Heap/Buffer + Cache بسازید
  → Disk و Network را از IOPS و Bandwidth چک کنید
  → Poolها را به گلوگاه واقعی وصل کنید، نه به عدد شانسی
  → با Load Test و Metric حدس را باطل یا تأیید کنید
```

سه پرسش قبل از هر خرید سرور:

- **گلوگاه کدام منبع است؟** RAM کم، CPU پر، Disk منتظر، یا Connection Pool ته کشیده؟
- **اوج بار کی است و چند برابر میانگین است؟** ظرفیت را برای Peak می‌خرید، نه برای میانگین روزانه.
- **شکست یعنی چه؟** p99 بالای ۵۰۰ms، Timeout، OOM، یا صف پیام که هرگز خالی نمی‌شود؟

## ۲. دامنه و مرز مجموعه

داخل دامنه:

- مدل ذهنی مسیر یک Request از کاربر تا Disk و برگشت؛
- چهار منبع: CPU، RAM، Disk، Network و واحدهای اندازه‌گیری‌شان؛
- Process، Virtual Memory، RSS در برابر Heap، و معنی واقعی «مصرف RAM»؛
- Latency، Throughput، Utilization و رابطهٔ صف؛
- تخمین ترافیک: DAU، Peak RPS، Concurrency؛
- روش عملی برای سایز کردن RAM برنامه و RAM دیتابیس؛
- بار دیتابیس: QPS، Working Set، Index، IOPS، Connection؛
- اندازهٔ Thread Pool و Connection Pool؛
- Cache، صف پیام، و اثرشان روی سخت‌افزار؛
- Capacity Planning با SLO، Headroom و رشد؛
- Load Test، پیدا کردن Bottleneck، Scale عمودی و افقی؛
- تفاوت Cloud و On-Prem در vCPU، Burstable و Noisy Neighbor؛
- Little's Law، صف، p99 و چند سناریوی کارشده؛
- آزمایشگاه عملی، واژه‌نامه و چک‌لیست.

عمداً خارج از دامنه (جز ارجاع کوتاه):

- الکترونیک CPU و طراحی مدار (→ [computers-networks](../../network/computers-networks/00-README.md) برای مدل لایه‌ای سخت‌افزار)؛
- جزئیات کامل GC و JIT به‌عنوان موضوع اصلی (→ [java-internals](../../java/java-internals/00-README.md))؛
- طراحی کامل Schema، Isolation Level و قفل ردیف به‌عنوان دورهٔ دیتابیس؛ اینجا فقط اثرشان روی سخت‌افزار است؛
- Kubernetes کامل، Terraform، یا خرید سازمانی Datacenter؛
- نوشتن Exploit، حمله به سرویس، یا دور زدن محدودیت امنیتی.

پیش‌فرض مخاطب: می‌توانید یک API ساده و یک Query بنویسید. فرض نمی‌کنیم Sysadmin یا DBA هستید. مثال‌ها زبان‌آگنوستیک‌اند؛ جاوا/JVM جایی که اعداد حافظه دقیق‌تر می‌شوند پررنگ‌تر است، چون در این Workspace مسیر جاوا از قبل وجود دارد.

## ۳. نقشهٔ کامل فصل‌ها

### سطح اول: Foundations (مبانی)

1. [مدل ذهنی: وقتی کاربر کلیک می‌کند، سخت‌افزار چه می‌کند](01-mental-model-request-meets-hardware.md)
2. [چهار منبع: CPU، RAM، Disk و Network](02-four-resources-cpu-ram-disk-network.md)
3. [Process، حافظهٔ مجازی و معنی واقعی مصرف RAM](03-process-virtual-memory-and-what-ram-means.md)
4. [Latency، Throughput و Utilization](04-latency-throughput-utilization.md)
5. [واحدها: RPS، QPS، IOPS، Bandwidth و Concurrency](05-units-rps-qps-iops-and-concurrency.md)

خروجی این سطح: می‌توانید یک Request را روی کاغذ به چهار منبع بشکنید، فرق Latency با Throughput را بگویید، و وقتی کسی می‌گوید «۲ گیگ RAM کم است» بپرسید منظورش RSS است، Heap است، یا احساس Task Manager.

### سطح دوم: Daily Use (تخمین روزمره)

6. [آناتومی یک Request بک‌اند](06-anatomy-of-a-backend-request.md)
7. [اولین روش عملی برای سایز کردن RAM برنامه](07-sizing-ram-first-practical-method.md)
8. [CPU: Core، Thread، کار CPU-bound در برابر I/O-bound](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)
9. [Disk: IOPS، Storage، Log و WAL](09-disk-iops-storage-and-logs.md)
10. [Network: Bandwidth، اندازهٔ Payload و Connection](10-network-bandwidth-payload-and-connections.md)
11. [دیتابیس به‌عنوان مصرف‌کنندهٔ سخت‌افزار](11-database-as-hardware-consumer.md)
12. [برگهٔ سایز اولیه برای یک API کوچک](12-first-sizing-worksheet-small-api.md)

خروجی این سطح: برای یک CRUD ساده عدد اولیهٔ RAM، Core، Connection Pool و تخمین Query در ثانیه می‌نویسید؛ می‌دانید این عدد حدسِ قابل‌آزمایش است نه حقیقت.

### سطح سوم: Intermediate (اندازه و پیکربندی واقعی)

13. [قبل از حدس اندازه بگیرید: Metricهای لازم](13-measure-before-guess-metrics.md)
14. [تخمین ترافیک: DAU، Peak RPS و الگوی روزانه](14-estimating-traffic-dau-peak-rps.md)
15. [بار دیتابیس: QPS، Working Set، Index و IOPS](15-database-load-qps-working-set-indexes.md)
16. [سایز Thread Pool و Connection Pool](16-thread-pool-and-connection-pool-sizing.md)
17. [حافظهٔ Runtime: Heap، GC، Off-Heap و OS Cache](17-runtime-memory-heap-gc-os-cache.md)
18. [Cache، صف و ضریب‌های سخت‌افزاری](18-caching-queues-and-hardware-multipliers.md)
19. [اشتباهات رایج سایزبندی](19-everyday-sizing-mistakes.md)

خروجی این سطح: ترافیک را از کاربر به Peak RPS می‌رسانید، QPS دیتابیس را از الگوی Query می‌سازید، Pool را به گلوگاه وصل می‌کنید، و دام «RAM بیشتر = سریع‌تر» را تشخیص می‌دهید.

### سطح چهارم: Advanced و Expert

20. [فرآیند Capacity Planning: SLO، Headroom و رشد](20-capacity-planning-slo-headroom-growth.md)
21. [Load Test و خواندن نتیجه](21-load-testing-and-reading-results.md)
22. [Scale عمودی و افقی؛ اشباع هر منبع](22-scaling-vertical-horizontal-saturation.md)
23. [ظرفیت دیتابیس: رشد Storage، Replication و Vacuum](23-database-capacity-storage-replication-iops.md)
24. [چند Process روی یک ماشین و منبع مشترک](24-multi-process-machines-and-shared-resources.md)
25. [Cloud در برابر On-Prem: vCPU، Limit و Noisy Neighbor](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)
26. [پیدا کردن Bottleneck](26-finding-the-bottleneck.md)
27. [Little's Law، صف و p99](27-littles-law-queues-and-p99.md)
28. [سناریوهای کارشده: پرداخت، گزارش، چت](28-worked-examples-payment-report-chat.md)
29. [تصمیم معماری که سخت‌افزار را عوض می‌کند](29-architecture-choices-that-change-hardware.md)
30. [آزمایشگاه عملی و پروژه‌های Expert](30-hands-on-labs-and-expert-projects.md)
31. [مرجع فشرده، واژه‌نامه و چک‌لیست‌ها](31-reference-glossary-and-checklists.md)

خروجی این سطح: یک سرویس را با SLO سایز می‌کنید، Load Test را تفسیر می‌کنید، Bottleneck را از روی Metric نام می‌برید، و برای پرداخت/گزارش/چت برگهٔ ظرفیت می‌نویسید نه حدس بازاری.

## ۴. نحوهٔ استفاده از این مجموعه

1. اگر هیچ مدل ذهنی از سخت‌افزار ندارید: از فصل ۱ شروع کنید؛ تا ۵ را جا نیندازید.
2. اگر همین هفته باید برای یک سرویس کوچک سرور بخرید: ۶ تا ۱۲، بعد ۱۹.
3. اگر سرویس زنده دارید و «گاهی کند می‌شود»: ۱۳، ۱۵، ۱۶، ۲۱، ۲۶.
4. اگر Capacity Planning رسمی یا مهاجرت Cloud می‌کنید: ۲۰ تا ۲۵ و ۲۷ تا ۲۹.
5. فصل ۳۱ را کنار دست بگذارید؛ واژه‌نامه و چک‌لیست برای جلسهٔ سایز و حادثه است.

هر فصل شامل هدف یادگیری، پیش‌نیاز، خروجی پایان فصل، و لینک قبلی/بعدی است.

## ۵. ارتباط با مجموعه‌های دیگر

| موضوع | کجا بروید |
|--------|-----------|
| CPU، RAM، Disk و شبکه از دید ماشین | [computers-networks](../../network/computers-networks/00-README.md) |
| Heap، GC، RSS داخل JVM | [java-internals](../../java/java-internals/00-README.md) |
| Thread Pool، Virtual Thread، Contention | [java-threads](../../java/java-threads/00-README.md) |
| Container و حد حافظه/CPU | [docker](../../devops/docker/00-README.md) |
| تجزیهٔ سرویس و اثرش روی ماشین | [microservices](../microservices/00-README.md) |

این مجموعه **مسیر مهندس بک‌اند** است: از Request تا خرید منبع. computers-networks مسیر **ماشین و شبکه** است؛ java-internals مسیر **داخل Runtime**. جزئیات سخت‌افزار خام آنجا، تبدیل‌شان به عدد ظرفیت اینجا.

## ۶. محیط پیشنهادی برای تمرین

- یک ماشین یا VM با دسترسی به CPU/RAM/Disk Metric (`Task Manager`، `htop`، یا معادل Cloud)
- یک API کوچک با یک Database (PostgreSQL یا معادل)
- ابزار Load: `k6`، `wrk`، یا JMeter — هر کدام یک‌بار کافی است
- اختیاری: Prometheus + Grafana، یا Actuator/Micrometer برای JVM

عددهای نمونهٔ این مجموعه **نقطهٔ شروع**اند نه قانون فیزیک. سخت‌افزار شما، Query شما، و Payload شما عدد را عوض می‌کنند. مسیر درست همیشه: مدل → تخمین → اندازه‌گیری → اصلاح است.

شروع پیشنهادی: [فصل ۱ — مدل ذهنی](01-mental-model-request-meets-hardware.md).
