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

# ۷. اولین روش عملی برای سایز کردن RAM برنامه

**هدف یادگیری:** برای Process بک‌اند یک عدد RAM اولیه بسازید که بتوان آن را با اندازه‌گیری باطل کرد؛ نه از روی «همه ۱۶ گیگ می‌گیرند».

**پیش‌نیاز:** [فصل ۳](03-process-virtual-memory-and-what-ram-means.md) و [فصل ۶](06-anatomy-of-a-backend-request.md)

**خروجی پایان فصل:** فرمول جمع‌پذیر RAM برنامه را روی یک سرویس نمونه حساب می‌کنید و می‌دانید این عدد سقف Heap نیست.

**قبلی:** [فصل ۶](06-anatomy-of-a-backend-request.md) | **بعدی:** [فصل ۸ — CPU](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)

---

## ۷.۱ سؤال درست

سؤال «چقدر RAM برای نرم‌افزارم؟» ناقص است. کاملش این است:

> در Peak، RSS این Process چقدر می‌شود، به‌علاوهٔ چه Cacheی نباید از ماشین بیرون برود، با چقدر Headroom برای Spike و GC؟

سه ورودی لازم است: بار پایهٔ Runtime، بار هر Request زنده، و Cache آگاهانه.

## ۷.۲ فرمول جمع‌پذیر (نقطهٔ شروع)

```text
RAM_app ≈
    Baseline           # Runtime + کد + Threadهای حداقل + Pool اتصال
  + Live_per_req × C   # C = Concurrency Peak
  + App_cache          # Cache داخل Process که خودتان نگه می‌دارید
  + Headroom           # معمولاً ۳۰٪ تا ۵۰٪ روی جمع بالا
```

سپس:

```text
RAM_machine_for_this_process ≥ RAM_app
# اگر JVM: Heap Max < RAM_app، چون Native جداست
```

این فرمول برای **یک Process** است. دیتابیس، Redis و OS جدا جمع می‌شوند ([فصل ۲۴](24-multi-process-machines-and-shared-resources.md)).

## ۷.۳ Baseline را حدس نزنید؛ یک‌بار اندازه بگیرید

برنامه را بالا بیاورید، Warmup کنید (چند Request)، **بدون بار Peak** RSS را بخوانید. این Baseline است.

اعداد نمونه — فقط حس مقیاس، نه قانون:

| نوع سرویس | Baseline تقریبی |
|-----------|------------------|
| API جاوا Spring با Hibernate | ۳۰۰MB تا ۱.۲GB |
| API Go / Rust سبک | ۲۰MB تا ۱۵۰MB |
| API Node / Python | ۸۰MB تا ۴۰۰MB |
| همان Spring داخل Docker با Agent | Baseline + ۱۰۰ تا ۳۰۰MB |

Warmup مهم است: JVM بعد از JIT و بارگذاری کلاس RSS بزرگ‌تری از لحظهٔ Start دارد. اندازه‌گیری سرد دروغ می‌گوید.

اگر هنوز کدی نیست، از جدول بالا به‌عنوان سقف موقت استفاده کنید و در اولین Prototype اندازه بگیرید.

## ۷.۴ هزینهٔ هر Request زنده

Concurrency را از Little's Law بسازید ([فصل ۵](05-units-rps-qps-iops-and-concurrency.md)، عمق در [۲۷](27-littles-law-queues-and-p99.md)):

```text
C ≈ Peak_RPS × Latency_s
```

هزینهٔ هر Request زنده را سخت می‌شود از روی تئوری گفت؛ دو راه عملی:

1. **آزمایش:** بار را از ۱۰ به ۵۰ RPS ببرید، ΔRSS را بر ΔConcurrency تقسیم کنید.
2. **سقف مهندسی:** اگر Body+Response+گراف ORM را جمع کردید و به ۲MB رسیدید، با ضریب ۲ تا ۴ برای کپی و بافر حساب کنید.

مثال:

```text
Peak RPS = 150
Latency  = 120ms = 0.12s
C        ≈ 18
Live     ≈ 18 × 1MB = 18MB
```

برای API JSON معمولی، Live اغلب در مقابل Baseline **کوچک** است. پس اگر RSS برابر ۶GB است، دنبال Cache، Memory Leak، Heap Max بزرگ، یا بارگذاری کل جدول در RAM بگردید — نه دنبال «۱۵۰ کاربر».

استثنا: آپلود فایل، گزارش در حافظه، Websocket با Buffer، و Batch که لیست میلیونی می‌سازد.

## ۷.۵ App Cache را جدا و سقف‌دار کنید

Cache داخل Heap (Caffeine، Guava، `Map` دستی):

- باید **حداکثر اندازه** داشته باشد (تعداد یا بایت)؛
- همان سقف را در فرمول `App_cache` بگذارید؛
- بدون سقف، فرمول RAM بی‌معنی است؛ رشد تا OOM ادامه می‌یابد.

اگر Redis جداست، آن RAM مال ماشین Redis است نه Process API. آن را اینجا جمع نکنید؛ در برگهٔ ماشین جدا بنویسید.

## ۷.۶ JVM: `-Xmx` را با RAM ماشین یکی نکنید

قانون عملی برای یک کانتینر/VM که **فقط** همین JVM را دارد:

```text
Heap Max ≈ 50٪ تا 70٪ RAM ماشین
بقیه: Metaspace، Thread، Direct، GC، OS، Headroom
```

مثال: ماشین ۴GiB فقط برای API جاوا:

```text
-Xmx ≈ 2g تا 2.5g
Direct + Native رزرو ذهنی ≈ 0.5g
OS + Headroom ≈ 1g
```

اگر `-Xmx=4g` روی ماشین ۴g بگذارید، اولین Full GC یا Direct Buffer شما را می‌کشد. جزئیات GC در [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md) و [java-internals](../../java/java-internals/00-README.md).

در Docker حد حافظه را صریح بگذارید و Heap را **زیر** آن حد نگه دارید.

## ۷.۷ مثال کامل: API فروشگاهی کوچک

فرض‌ها:

- Spring Boot، Peak برابر ۸۰ RPS، p50 برابر ۱۰۰ms → C ≈ ۸؛
- Baseline بعد از Warmup برابر ۷۰۰MB؛
- Cache قیمت‌ها در Heap سقف ۲۰۰MB؛
- Live ناچیز ≈ ۲۰MB؛
- Headroom ۴۰٪.

```text
جمع خالص = 700 + 20 + 200 = 920MB
با Headroom ≈ 1.3GB
```

تصمیم:

- VM/کانتینر ۲GiB برای این Process راحت است؛
- `-Xmx=1g` نقطهٔ شروع معقول است؛
- اگر در Load Test RSS به ۱.۸GB نزدیک شد، ماشین ۲GiB کم است — عدد را عوض کنید نه احساس را.

اگر همین سرویس «کل کاتالوگ» را در `HashMap` بدون سقف ریخته، App_cache به‌تنهایی چند گیگ می‌شود. فرمول این را نشان می‌دهد؛ سخت‌افزار مقصر نیست.

## ۷.۸ چک‌لیست قبل از اعلام عدد

1. Baseline بعد از Warmup اندازه گرفته شد؟
2. Peak RPS و Latency برای Concurrency مشخص است؟
3. Cache سقف دارد؟
4. Heap Max + Native از RAM ماشین کوچک‌تر است؟
5. Agent مانیتورینگ، sidecar و آنتی‌ویروس حساب شده‌اند؟
6. عدد با یک Load Test کوتاه تأیید می‌شود؟

اگر بند ۶ نیست، عدد را «تخمین نسخهٔ ۰» بنویسید نه ظرفیت تضمینی.

## ۷.۹ چه چیزهایی این روش را نمی‌پوشاند

- RAM دیتابیس و Working Set ([فصل ۱۱](11-database-as-hardware-consumer.md) و [۱۵](15-database-load-qps-working-set-indexes.md))؛
- Page Cache سیستم‌عامل برای فایل استاتیک؛
- نشت (`ThreadLocal`، `ByteBuffer` آزادنشده، Cache بی‌سقف) — آن را با رشد RSS در زمان ثابت RPS ببینید.

---

**جمع‌بندی:** RAM برنامه = Baseline اندازه‌گیری‌شده + هزینهٔ Concurrency + سقف Cache + Headroom. برای JSON API معمولی Baseline و Cache غالب‌اند نه «تعداد کاربر». Heap Max باید زیر RAM ماشین بماند. بدون Load Test این عدد فرض کاری است.

**قبلی:** [فصل ۶](06-anatomy-of-a-backend-request.md) | **بعدی:** [فصل ۸ — CPU](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)
