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

# ۲۲. Scale عمودی و افقی؛ اشباع هر منبع

**هدف یادگیری:** بفهمید کدام منبع با بزرگ کردن ماشین درست می‌شود، کدام با Instance اضافه، و کدام اصلاً با Scale سخت‌افزار حل نمی‌شود.

**پیش‌نیاز:** [فصل ۲](02-four-resources-cpu-ram-disk-network.md) و [فصل ۲۱](21-load-testing-and-reading-results.md)

**خروجی پایان فصل:** برای Bottleneck نام‌برده یک حرکت Scale (عمودی، افقی، یا تغییر کار) انتخاب می‌کنید.

**قبلی:** [فصل ۲۱](21-load-testing-and-reading-results.md) | **بعدی:** [فصل ۲۳ — ظرفیت دیتابیس](23-database-capacity-storage-replication-iops.md)

---

## ۲۲.۱ دو جهت

**Vertical:** همان Process، ماشین قوی‌تر (Core، RAM، دیسک سریع‌تر).

**Horizontal:** Processهای بیشتر پشت LB، یا Shard، یا Replica خواندنی.

API بدون حالت معمولاً افقی خوب Scale می‌شود. دیتابیس نوشتنی اغلب اول عمودی است، بعد Replica/Shard. قفل موجودی با ۱۰ API Instance بهتر نمی‌شود.

## ۲۲.۲ اشباع را نام ببرید بعد Scale کنید

| منبع اشباع‌شده | عمودی | افقی |
|----------------|--------|------|
| CPU برنامه، کار بی‌حالت | مؤثر تا سقف Flavor | معمولاً خطی با Instance |
| RAM برنامه (Heap زنده) | مؤثر | مؤثر اگر بار تقسیم شود؛ Cache محلی N برابر می‌شود |
| Connection / CPU دیتابیس | DB را بزرگ کن | API اضافه بدون بزرگ کردن Pool جمع، DB را بدتر می‌کند |
| IOPS Disk DB | دیسک سریع‌تر / RAM برای Cache | Replica برای خواندن |
| Network NIC | NIC بزرگ‌تر | چند ماشین چند NIC |
| قفل منطقی روی یک ردیف | تقریباً بی‌اثر | بی‌اثر تا طراحی عوض شود |

قانون: **تعداد API را وقتی زیاد کنید که گلوگاه خود API باشد نه Downstream.**

## ۲۲.۳ وقتی افقی دروغ می‌گوید

- Session در حافظهٔ یک Instance: باید Sticky یا Store خارجی؛ Sticky عمودی پنهان است؛
- Cache محلی بدون هماهنگی: Miss بیشتر یا RAM بیشتر؛
- Pool هر Instance بزرگ: افقی یعنی ضربه به `max_connections`؛
- کار CPU-bound روی یک Job تک‌نخی: Instance دوم آن Job را موازی نمی‌کند مگر خود کار خرد شود.

## ۲۲.۴ وقتی عمودی دروغ می‌گوید

- تک‌Thread بودن مسیر داغ: ۲۴ Core بیکار، یک Core ۱۰۰٪؛
- License یا سقف Cloud Flavor؛
- دیسک Burstable که با ماشین بزرگ‌تر هم Baseline ندارد.

ابتدا Parallelism واقعی کد را ببینید ([فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)).

## ۲۲.۵ اشباع غیرخطی

نزدیک سقف صف، دو برابر کردن RPS با دو برابر Instance ممکن است p99 را درست کند اگر گلوگاه API باشد. اگر گلوگاه DB باشد، دو برابر Instance یعنی دو برابر QPS روی همان قفل — p99 بدتر.

بعد از هر Scale، همان Load Test. فرض خطی را اندازه بگیرید.

## ۲۲.۶ الگوی عملی API + DB

```text
گلوگاه CPU API        → Instance API بیشتر یا vCPU
گلوگاه RAM API        → RAM یا Instance (با سقف Cache)
گلوگاه Pool/DB CPU    → بهینه‌سازی Query، بعد DB عمودی، بعد Replica خواندن
گلوگاه نوشتن تک‌ردیفی → طراحی (صف، پارتیشن کلید، کاهش مدت قفل)
گزارش                 → جدا از مسیر OLTP
```

Microservices افقی را آسان و QPS دیتابیس را چند برابر می‌کنند؛ مرز در [microservices](../microservices/00-README.md) و [فصل ۲۹](29-architecture-choices-that-change-hardware.md).

## ۲۲.۷ Auto-scale

افقی خودکار با متریک CPU API مفید است اگر DB Headroom دارد. Scale روی CPU وقتی گلوگاه DB است، حادثه را گران‌تر می‌کند (قبض Instance + DB مرده).

Cooldown و حداقل/حداکثر Instance را با جمع Pool روی کاغذ محدود کنید.

---

**جمع‌بندی:** اول منبع اشباع، بعد جهت Scale. API بی‌حالت افقی؛ نوشتن DB اغلب عمودی یا طراحی. Instance زیاد با Pool زیاد دیتابیس را می‌کشد. قفل منطقی با سخت‌افزار حل نمی‌شود. بعد از Scale دوباره Test کنید.

**قبلی:** [فصل ۲۱](21-load-testing-and-reading-results.md) | **بعدی:** [فصل ۲۳ — ظرفیت دیتابیس](23-database-capacity-storage-replication-iops.md)
