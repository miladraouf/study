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

# ۱۶. سایز Thread Pool و Connection Pool

**هدف یادگیری:** اندازهٔ Pool را به Concurrency واقعی و سقف دیتابیس وصل کنید تا قبل از تمام شدن سخت‌افزار، صف نرم‌افزاری شما را نکشد.

**پیش‌نیاز:** [فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md) و [فصل ۱۱](11-database-as-hardware-consumer.md). عمق Thread جاوا: [java-threads — فصل ۱۲](../../java/java-threads/12-executors-thread-pools-and-rejection-policies.md).

**خروجی پایان فصل:** برای یک سرویس عدد Thread Pool و Connection Pool می‌نویسید، جمع چند Instance را با `max_connections` چک می‌کنید، و می‌دانید بزرگ‌تر کردن Pool کی ضرر است.

**قبلی:** [فصل ۱۵](15-database-load-qps-working-set-indexes.md) | **بعدی:** [فصل ۱۷ — حافظهٔ Runtime](17-runtime-memory-heap-gc-os-cache.md)

---

## ۱۶.۱ Pool سقف ساختگی منبع است

Thread Pool و Connection Pool شیرهایی‌اند که به رودخانهٔ محدود وصل‌اند. اگر شیر را کامل باز کنید، دیتابیس غرق می‌شود و Latency همه بدتر می‌شود — Throughput لزوماً بهتر نه.

هدف Pool: **هم‌زمانی مفید** را عبور دهد، بقیه را در صف کوتاه یا Reject کند.

## ۱۶.۲ Connection Pool: فرمول اولیه

```text
pool_size ≈ C_db × safety
C_db ≈ Peak_RPS × T_hold_seconds
```

`T_hold` مدت نگه‌داشتن Connection است (ایده‌آل فقط حول Query، نه حول HTTP خارجی).

`safety` معمولاً ۱.۵ تا ۲ برای Spike کوتاه.

مثال: ۱۲۰ RPS، T_hold برابر ۴۰ms:

```text
C_db ≈ 120 × 0.04 = 4.8
pool ≈ 10 تا 15 برای یک Instance
```

اگر ۳ Replica از API دارید:

```text
مجموع Pool ≤ max_connections − superuser − Replica DB − cron
```

۳ × ۱۵ = ۴۵؛ اگر `max_connections=100` است جا دارید. اگر کسی هر Instance را ۲۰۰ بگذارد، ۶۰۰ Connection: RAM دیتابیس و صف داخلی می‌میرد.

## ۱۶.۳ وقتی Pool را بزرگ می‌کنید و سیستم کندتر می‌شود

دیتابیس Core محدود دارد. ۱۰۰ Query هم‌زمان روی ۴ vCPU یعنی هر کدام CPU کمتری می‌گیرد و قفل بیشتر برخورد می‌کند. p99 بالا می‌رود.

علامت: CPU دیتابیس ۱۰۰٪، `wait` قفل در آمار، Pool در برنامه همیشه پر. درمان: Query، Index، کاهش T_hold، Scale دیتابیس — نه `maximumPoolSize=500`.

## ۱۶.۴ Thread Pool برنامه

برای مدل مسدودشونده:

```text
threads ≈ C_app ≈ RPS × T_service
```

`T_service` کل Latency داخل برنامه است شامل Wait.

اگر T_service عمدتاً Wait دیتابیس است، Thread ≈ Connection (یا کمی بیشتر برای کار غیر DB). Thread خیلی بزرگ‌تر از Connection یعنی Threadها روی Pool دیتابیس می‌خوابند: RAM Stack هدر می‌رود.

برای CPU-bound: Thread نزدیک vCPU ([فصل ۸](08-cpu-cores-threads-cpu-bound-vs-io-bound.md)).

Virtual Thread: می‌توانید Concurrent زیاد داشته باشید ولی **Connection Pool همان سقف فیزیکی** می‌ماند. VT جادوی دیتابیس نیست.

## ۱۶.۵ صف و سیاست رد

Pool بدون صف کران‌دار یعنی حافظهٔ نامحدود از Requestهای منتظر. صف خیلی بزرگ یعنی p99 فاجعه به‌جای خطای سریع.

برای API تعاملی: صف کوتاه + Timeout + کد ۵۰۳. برای Job پس‌زمینه: صف پیام جدا (Kafka و مشابه) نه صف Tomcat.

متریک اجباری: `pool.active`، `pool.pending`، `acquire.time`. اگر acquire چند ده ms شد، ظرفیت پر است.

## ۱۶.۶ چند استخر جدا

یک Pool برای OLTP کوتاه و همان برای گزارش ۱۰ ثانیه‌ای = گزارش همهٔ Checkout را خفه می‌کند. جدا کنید:

- Pool اصلی کوچک و سریع؛
- Pool گزارش محدود (۲–۵ Connection) روی Replica اگر ممکن است.

HTTP Client Pool به سرویس‌های پایین‌دست را هم سقف بگذارید؛ وگرنه در اختلال Downstream خودتان را با Thread پر می‌کنید ([فصل ۱۰](10-network-bandwidth-payload-and-connections.md)).

## ۱۶.۷ جدول شروع

| موقعیت | Connection Pool در هر Instance | نکته |
|--------|--------------------------------|------|
| API کوچک، DB اختصاصی | ۱۰–۲۰ | اغلب کافی |
| چند سرویس روی یک DB | جمع را روی کاغذ بیاورید | سقف DB اول |
| I/O طولانی اجتناب‌ناپذیر | بزرگ‌تر فقط اگر DB CPU آزاد دارد | موازی‌سازی مفید |
| گزارش | جدا و کوچک | |

عدد را در Load Test از روی Utilization دیتابیس و p99 تنظیم کنید نه از روی ترس.

## ۱۶.۸ چک‌لیست پیکربندی

- Timeout گرفتن Connection (مثلاً ۱–۲s) نه بی‌نهایت؛
- عمر Connection و تست زنده برای NAT/LB؛
- `max_connections` ≥ جمع Poolها + حاشیه؛
- در کانتینر، اندازهٔ Pool با RAM Thread سازگار باشد؛
- مستند کنید چرا ۲۰ نه ۲۰۰.

---

**جمع‌بندی:** Pool ≈ Concurrency لایه با ضریب ایمنی. جمع Instanceها باید زیر سقف دیتابیس بماند. Pool بزرگ‌تر روی دیتابیس اشباع‌شده Latency را بدتر می‌کند. Thread را از Connection جدا نکنید تا یکی بی‌کار روی دیگری صف شود. متریک انتظار Pool بخشی از Capacity است.

**قبلی:** [فصل ۱۵](15-database-load-qps-working-set-indexes.md) | **بعدی:** [فصل ۱۷ — حافظهٔ Runtime](17-runtime-memory-heap-gc-os-cache.md)
