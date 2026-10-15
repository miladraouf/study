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

# ۱۸. Cache، صف و ضریب‌های سخت‌افزاری

**هدف یادگیری:** ببینید Cache و Message Queue چطور QPS و RAM را جابه‌جا می‌کنند، و کی یک ضریب دروغین می‌سازند که در Miss یا Backlog فرو می‌ریزد.

**پیش‌نیاز:** [فصل ۱۵](15-database-load-qps-working-set-indexes.md) و [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md)

**خروجی پایان فصل:** برای یک خواندن داغ تصمیم Cache (داخل Process، Redis، Buffer دیتابیس) می‌گیرید و اثر صف را روی RAM و Disk می‌نویسید.

**قبلی:** [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md) | **بعدی:** [فصل ۱۹ — اشتباهات رایج](19-everyday-sizing-mistakes.md)

---

## ۱۸.۱ Cache یعنی جابه‌جایی منبع

Cache Hit: CPU و RAM لایهٔ نزدیک، QPS دیتابیس کم. Cache Miss: همان Request قبلی به‌علاوهٔ هزینهٔ Cache.

ظرفیت را با فرض Hit=۱۰۰٪ ننویسید. سناریوی Miss (Cold Start، Flush، TTL انبوه) باید ماشین دیتابیس را نکشد.

```text
QPS_db_effective ≈ QPS_read × (1 − hit_ratio) + QPS_write_path
```

hit_ratio برابر ۰.۹ یعنی ۱۰× کاهش خواندن DB نسبت به بدون Cache — اگر کلیدها واقعاً تکرار شوند. دادهٔ یک‌بارمصرف Cache را به RAM تبدیل می‌کند بدون سود.

## ۱۸.۲ سه جا برای Cache

| جا | منبع | خوبی | خطر |
|----|------|------|-----|
| Buffer دیتابیس | RAM ماشین DB | شفاف، درست | با Working Set رقابت |
| Redis / Memcached جدا | ماشین جدا، Network | اشتراک بین Instanceها | RTT، Stampede، RAM Redis |
| داخل Heap برنامه | RAM هر Replica | خیلی سریع | تکرار در N Instance، stale، بدون سقف OOM |

N Replica با Cache محلی N برابر RAM برای همان داده می‌گیرند. Redis یک کپی است + Network.

قانون: سقف اجباری؛ TTL؛ و برای کلید داغ، Stampede (هزار Miss هم‌زمان) را با Lock یا Early TTL jitter مهار کنید وگرنه دیتابیس همان Peak بدون Cache را می‌بیند.

## ۱۸.۳ چه چیزی را Cache نکنید

- دادهٔ هر کاربر یک‌بار در Session که تکرار ندارد؛
- نتیجهٔ گزارش یک‌بار در ماه؛
- سطرهایی که فوراً باید بعد از Write دیده شوند مگر Invalidation درست دارید.

موجودی انبار نمونهٔ کلاسیک است: Cache اشتباه فروش بیش از موجودی است؛ سخت‌افزار درگیر صحت است نه فقط سرعت.

## ۱۸.۴ صف: جذب Spike با RAM و Disk

Message Queue Peak را از دیتابیس جدا می‌کند: API سریع Ack می‌دهد، Worker با نرخ پایدار می‌نویسد.

منابع صف:

- Disk برای ماندگاری پیام؛
- RAM برای Consumer و Buffer؛
- Lag یعنی دادهٔ معوق — کسب‌وکار باید بداند.

اگر Producer سریع‌تر از Consumer برای ساعت‌ها بماند، صف پر می‌شود: Disk، سپس Block شدن API. Capacity صف = نرخ پایدار Worker × مدت تحمل تأخیر، نه بی‌نهایت.

```text
depth_max ≈ (produce_peak − consume_steady) × duration
```

این depth باید در Retention و دیسک Broker جا شود.

## ۱۸.۵ Outbox و Dual Write

نوشتن DB و بعد پیام، دو منبع را در یک Request نگه می‌دارد. الگوی Outbox Transactional یک جدول دیگر و WAL بیشتر است — IOPS را در برگه بنویسید. سودش صحت است؛ رایگان نیست.

## ۱۸.۶ ضریب دروغین در ارائه

«با Redis، دیتابیس ۲ vCPU کافی است» فقط اگر:

- hit_ratio در Peak رویداد هم بالا بماند؛
- Invalidation طوفان نسازد؛
- Redis خودش RAM و Failover داشته باشد.

Cold cache بعد از Deploy نیمه‌شب ممکن است QPS دیتابیس را به سطح بدون Cache برگرداند. Warmup یا Rate Limit بخشی از ظرفیت است.

## ۱۸.۷ تصمیم کوتاه

| مسئله | جهت |
|--------|------|
| خواندن تکراری کلید داغ | Redis یا Cache محلی سقف‌دار |
| Working Set کل در DB جا می‌شود | اول RAM دیتابیس؛ Cache اضافه اختیاری |
| Spike نوشتن کوتاه | صف + Worker |
| نیاز فوری خواندن بعد از نوشتن | Cache پیچیده؛ گاهی بدون Cache ساده‌تر |

---

**جمع‌بندی:** Cache QPS دیتابیس را در Hit کم و RAM را جای دیگر زیاد می‌کند. Miss و Stampede را در سایز DB حساب کنید. صف Spike را به Disk/Lag تبدیل می‌کند؛ عمق صف سقف دارد. ضریب ارائه را با سناریوی Cold Cache باطل کنید.

**قبلی:** [فصل ۱۷](17-runtime-memory-heap-gc-os-cache.md) | **بعدی:** [فصل ۱۹ — اشتباهات رایج](19-everyday-sizing-mistakes.md)
