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

# ۲. چهار منبع: CPU، RAM، Disk و Network

**هدف یادگیری:** بفهمید ماشین واقعاً چه می‌فروشد، هر منبع با چه واحدی تمام می‌شود، و چرا اضافه کردن یکی کمبود دیگری را درست نمی‌کند.

**پیش‌نیاز:** [فصل ۱](01-mental-model-request-meets-hardware.md)

**خروجی پایان فصل:** برای یک سناریوی کند، حدس می‌زنید کدام منبع مشکوک است و با چه Metricی آن را رد یا تأیید می‌کنید.

**قبلی:** [فصل ۱](01-mental-model-request-meets-hardware.md) | **بعدی:** [فصل ۳ — معنی RAM](03-process-virtual-memory-and-what-ram-means.md)

---

## ۲.۱ ماشین چهار شیر آب دارد

سخت‌افزار سرور در عمل چهار منبع کمیاب است. بقیه (GPU، FPGA، FPGA شبکه) در بک‌اند معمولی حاشیه است.

| منبع | چه می‌فروشد | وقتی تمام شود چه حس می‌شود |
|------|-------------|------------------------------|
| **CPU** | زمان اجرا در واحد ثانیه × تعداد Core | Latency محاسبه بالا می‌رود؛ صف Thread؛ Load بالای ۱ |
| **RAM** | بایتِ فوری برای کد، داده، بافر، Cache | OOM، Kill، Swap و «هنگ» ناگهانی |
| **Disk** | خواندن/نوشتن ماندگار (IOPS و Throughput) | Query منتظر IO؛ Checkpoint کند؛ Log پر |
| **Network** | جابه‌جایی بایت بین ماشین‌ها | Timeout، Connection Reset، صف NIC |

هر Request ترکیبی از این چهار تا مصرف می‌کند. Capacity یعنی در Peak، هیچ‌کدام به سقف نرسند — یا حداقل منبعی که به سقف می‌رسد همان باشد که آگاهانه انتخاب کرده‌اید.

## ۲.۲ CPU: زمان محاسبه، نه «قدرت»

CPU در هر لحظه روی هر Core منطقی تقریباً یک جریان دستور را جلو می‌برد. واحد مفید برای بک‌اند:

- **Core / vCPU** — چند کار CPU-bound واقعاً موازی؛
- **Utilization** — درصد زمانی که Core بیکار نبوده؛
- **Steal Time** (در Cloud) — زمانی که Hypervisor CPU را به همسایه داده.

CPU برای JSON Parse، فشرده‌سازی، Hash، رمز، Regex سنگین، و اجرای Query بدون IO مصرف می‌شود. منتظر ماندن روی دیتابیس CPU کمی می‌گیرد؛ Thread خواب است.

اشتباه رایج: ۸ Core خریدن برای سرویسی که ۹۵٪ وقتش را در `SELECT` منتظر است. آنجا باید Latency دیتابیس و اندازهٔ Pool را ببینید، نه تعداد Core برنامه. جزئیات در [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md).

## ۲.۳ RAM: میز کار، نه انبار

RAM جایی است که Process زنده داده را **الان** می‌گذارد. Disk انبار است؛ آوردن از انبار گران است.

در بک‌اند RAM برای این‌ها می‌رود:

- کد Runtime و کتابخانه‌ها؛
- Heap / Objectهای هر Request؛
- Thread Stack؛
- Connection و Buffer سوکت؛
- Cache برنامه و Buffer دیتابیس؛
- Page Cache سیستم‌عامل روی فایل‌های گرم.

RAM تمام‌شده معمولاً بی‌صداتر از CPU تمام‌شده نیست: Linux با OOM Killer یک Process را می‌کشد؛ JVM با `OutOfMemoryError`؛ ویندوز Swap می‌کند و همه چیز کند می‌شود. معنی RSS و Heap در [فصل ۳](03-process-virtual-memory-and-what-ram-means.md).

قانون اولیه: **RAM را برای Working Set گرم بخرید، نه برای کل دیتابیس روی Disk.**

## ۲.۴ Disk: دو واحد جدا

Disk را با یک عدد «۵۰۰ گیگ فضا» نخرید. دو محدودیت جداست:

1. **Capacity** (ظرفیت) — چند بایت جا دارد: داده، Index، WAL، Backup، Log برنامه.
2. **IOPS / Throughput** — چند عملیات یا چند مگابایت در ثانیه.

یک جدول ۲۰۰ گیگ ممکن است با ۱۰ گیگ RAM داغ خوب کار کند اگر Queryها همان ۱۰ گیگ را بزنند. همان جدول با Scan کامل روی HDD، CPU و Network را بیکار و Disk را اشباع می‌کند.

HDD برای Sequential بزرگ ارزان است و برای Random کوچک فاجعه. SSD / NVMe Random را زنده می‌کند. دیتابیس OLTP تقریباً همیشه Random است. عمق در [فصل ۹](09-disk-iops-storage-and-logs.md).

## ۲.۵ Network: لوله بین ایستگاه‌ها

Network سه چیز را محدود می‌کند:

- **Bandwidth** — مگابیت/مگابایت در ثانیه؛
- **PPS / Connection** — تعداد Packet یا اتصال هم‌زمان؛
- **RTT** (زمان رفت‌وبرگشت) — حتی با لولهٔ پهن، هر Query اضافه یک RTT است.

اگر هر Request بدنهٔ ۲MB برگرداند و Peak برابر ۵۰۰ RPS باشد:

```text
خروجی ≈ 500 × 2MB = 1000MB/s ≈ 8 Gbps
```

یک NIC یک گیگابیتی از قبل مرده است. خیلی از «دیتابیس کند است» در واقع Payload چاق روی لینک ۱Gbps است. جزئیات در [فصل ۱۰](10-network-bandwidth-payload-and-connections.md).

## ۲.۶ منبع نرم‌افزاری: سقف ساختگی

قبل از تمام شدن سخت‌افزار، برنامه سقف خودش را می‌گذارد:

- Thread Pool با ۲۰۰ عضو؛
- Connection Pool دیتابیس با ۲۰ عضو؛
- `max_connections` روی PostgreSQL؛
- اندازهٔ صف پیام؛
- File Descriptor.

این‌ها منبع سخت‌افزاری نیستند، ولی رفتارشان مثل منبع تمام‌شده است: Request در صف می‌ماند یا رد می‌شود. سایز غلط Pool یعنی CPU بیکار و کاربر Timeout. این موضوع فصل جدا است: [۱۶](16-thread-pool-and-connection-pool-sizing.md).

## ۲.۷ کدام منبع گلوگاه است؟ جدول حدس اولیه

| مشاهده | منبع مشکوک اول | Metric اول |
|--------|-----------------|------------|
| CPU برنامه ۹۰٪+، Latency خطی بالا می‌رود | CPU | `cpu.usage`، زمان GC اگر JVM |
| RSS رشد می‌کند تا Kill | RAM | RSS، Heap Used، Swap |
| `iowait` بالا، CPU پایین | Disk | IOPS، Await، صف دیسک |
| Throughput شبکه نزدیک ظرفیت NIC | Network | Bandwidth، Retransmit |
| Threadها Block روی JDBC، CPU پایین | دیتابیس یا Pool | Active connections، Query time |
| صف Request در Load Balancer، برنامه آرام | Pool یا Downstream | Queue depth، Pool wait |

این جدول تشخیص قطعی نیست؛ نقطهٔ شروع است. روش کامل در [فصل ۲۶](26-finding-the-bottleneck.md).

## ۲.۸ چرا «بیشتر» یک منبع، منبع دیگر را درست نمی‌کند

- RAM بیشتر CPU را برای Regex سنگین سریع‌تر نمی‌کند.
- CPU بیشتر Disk پر از WAL را خالی نمی‌کند.
- SSD گران، Query بدون Index را نجات نمی‌دهد؛ فقط Scan را کمی کمتر شکنجه می‌کند.
- Bandwidth بیشتر، ۱۰ Query پشت‌سرهم با RTT برابر ۵ms را به زیر ۵۰ms نمی‌رساند؛ باید تعداد Round Trip کم شود.

هر منبع را جدا پر کنید، بعد ببینید گلوگاه به منبع بعدی منتقل شد یا نه. Scale در [فصل ۲۲](22-scaling-vertical-horizontal-saturation.md) همین ایده را عملی می‌کند.

## ۲.۹ حداقل ماشین در برابر ماشین درست

«حداقل» یعنی Process بالا بیاید: مثلاً ۱ vCPU و ۵۱۲MB برای یک API سلام‌دنیا.

«درست» یعنی در Peak، با Headroom:

- CPU پایدار زیر حدود ۷۰٪ در اوج (جا برای Spike و GC)؛
- RAM بدون Swap؛ Working Set در حافظه؛
- Disk با IOPS کافی برای WAL و Checkpoint؛
- Network با فاصله از سقف لینک؛
- Poolها بدون صف طولانی.

عدد ۷۰٪ قانون فیزیک نیست؛ نقطهٔ شروع عملی است. در Cloud Burstable حتی این عدد گمراه‌کننده است ([فصل ۲۵](25-cloud-vs-onprem-vcpu-limits-noisy-neighbor.md)).

---

**جمع‌بندی:** سرور چهار منبع می‌فروشد. بک‌اند هر چهار تا را مصرف می‌کند و گاهی قبل از آن‌ها Pool نرم‌افزاری تمام می‌شود. تشخیص یعنی نام منبع، نه حس «کند». اضافه کردن منبع غلط صورتحساب است نه درمان.

**قبلی:** [فصل ۱](01-mental-model-request-meets-hardware.md) | **بعدی:** [فصل ۳ — معنی RAM](03-process-virtual-memory-and-what-ram-means.md)
