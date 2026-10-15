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

# ۶. آناتومی یک Request بک‌اند

**هدف یادگیری:** یک HTTP Request را به بودجه‌های CPU، RAM، Query و I/O بشکنید تا تخمین منبع از روی «احساس Endpoint» نباشد.

**پیش‌نیاز:** [فصل ۱](01-mental-model-request-meets-hardware.md) و [فصل ۵](05-units-rps-qps-iops-and-concurrency.md)

**خروجی پایان فصل:** برای یک Endpoint واقعی جدول بودجه می‌نویسید: چند Query، چه Payload، چه کار CPU، چه مدت نگه داشتن Connection.

**قبلی:** [فصل ۵](05-units-rps-qps-iops-and-concurrency.md) | **بعدی:** [فصل ۷ — سایز RAM](07-sizing-ram-first-practical-method.md)

---

## ۶.۱ Request یک بودجه است نه یک تابع

هر Endpoint را مثل صورت‌حساب ببینید. قبل از کد، این سطرها را پر کنید:

| ردیف بودجه | سؤال |
|-------------|------|
| ورودی | Body / Query چند KB است؟ فایل آپلود می‌شود؟ |
| CPU | Parse، Validation، Hash، رمز، قالب‌بندی گزارش؟ |
| همگامی | چند Call خارجی؟ هر کدام حدوداً چند ms؟ |
| دیتابیس | چند Query؟ خواندن یا نوشتن؟ چند Row؟ |
| خروجی | Response چند KB؟ فشرده می‌شود؟ |
| حالت | Session در RAM؟ قفل؟ تراکنش باز تا کی؟ |

جمع این ردیف‌ها مصرف سخت‌افزار را می‌سازد. دو Endpoint با نام شبیه ممکن است ده برابر فرق داشته باشند.

## ۶.۲ مسیر زمانی یک Request هم‌روند کلاسیک

مدل Thread-per-request (جاوا Servlet، بسیاری از فریم‌ورک‌های سنکرون):

```text
قبول TCP/TLS
  → خواندن Header/Body در بافر RAM
  → Auth (گاهی یک Query یا Cache)
  → منطق + Queryها داخل تراکنش
  → ساخت Response
  → نوشتن روی سوکت
  → آزاد شدن Thread
```

در تمام این مدت:

- یک Thread برنامه اشغال است (حتی وقتی روی JDBC خواب است)؛
- یک Connection دیتابیس اگر داخل تراکنش باشید اشغال است؛
- بایت‌های Request/Response و Objectهای میانی در RAM‌اند.

اگر Latency برابر ۲۰۰ms و RPS برابر ۵۰ باشد، حدود ۱۰ Thread و تا ۱۰ Connection هم‌زمان فقط برای این Endpoint لازم است — قبل از Headroom.

مدل Event Loop (Node، Vert.x، برخی Go با Goroutine سبک‌تر) Thread OS کمتری می‌گیرد، ولی بافر و Connection دیتابیس سر جایشان‌اند. سخت‌افزار دیتابیس عوض نمی‌شود.

## ۶.۳ سه الگوی رایج Endpoint

### الف) خواندن کوچک با Cache

`GET /users/me` — یک Row، پاسخ ۲KB، Cache Hit ۸۰٪.

- QPS مؤثر دیتابیس ≈ ۰.۲ × RPS؛
- CPU بیشتر JSON و Auth؛
- RAM زنده کم؛ اگر Cache داخل Heap باشد RAM ثابت جداگانه ([فصل ۱۸](18-caching-queues-and-hardware-multipliers.md)).

### ب) نوشتن تراکنشی

`POST /orders` — ۳ تا ۷ Query، قفل موجودی، WAL.

- QPS ≈ ۵ × RPS؛
- Disk دیتابیس حساس به نوشتن؛
- تراکنش طولانی Connection را گروگان می‌گیرد؛
- Retry کاربر QPS را دو برابر می‌کند اگر Idempotency نباشد.

### ج) گزارش

`GET /reports/monthly.csv` — Scan بزرگ، CPU سریالایز، Response چند MB.

- RPS پایین ولی هر Request گران؛
- RAM اگر کل نتیجه را در حافظه جمع کنید فاجعه است؛ Stream کنید؛
- IOPS/Throughput دیتابیس گلوگاه است نه تعداد کاربر.

یک ماشین که الف را خوب می‌دهد، ممکن است با دو کاربر روی ج بمیرد. سناریوی Load Test باید این‌ها را جدا کند ([فصل ۲۱](21-load-testing-and-reading-results.md)).

## ۶.۴ ضریب پنهان: N+1، چت‌چت و Payload

سه چیز بودجه را بی‌صدا منفجر می‌کند:

1. **N+1** — یک Request، ۲۰۰ Query. در لاگ RPS آرام است؛ QPS و CPU دیتابیس نه.
2. **چت‌چت سرویس** — API شما سه سرویس داخلی را سریالی صدا می‌زند؛ هر کدام ۲۰ms شبکه؛ Latency جمع می‌شود؛ Concurrency بالا می‌رود؛ RAM و Thread بیشتر لازم است.
3. **Payload چاق** — برگرداندن کل Aggregate وقتی UI سه فیلد می‌خواهد. Bandwidth و CPU JSON هر دو بالا می‌روند.

قبل از خرید RAM، این سه را در کد بشمارید. اغلب سخت‌افزار نیست؛ صورت‌حساب Request است.

## ۶.۵ تراکنش باز = منبع قفل‌شده

```text
BEGIN
  SELECT ...
  -- منطق در برنامه، HTTP به درگاه پرداخت، sleep ذهنی
  UPDATE ...
COMMIT
```

هر میلی‌ثانیه بین BEGIN و COMMIT:

- یک Connection از Pool؛
- قفل ردیف در دیتابیس؛
- RAM مربوط به Session بک‌اند.

کار خارجی را داخل تراکنش نگذارید. این یک قاعده طراحی است که مستقیماً ظرفیت سخت‌افزار را چند برابر می‌کند. اثر قفل روی Throughput در [فصل ۱۵](15-database-load-qps-working-set-indexes.md).

## ۶.۶ تمرین: بودجه را روی کاغذ بنویسید

Endpoint فرضی: ثبت نظر روی کالا.

فرض‌ها از محصول:

- Body برابر ۱KB؛ Auth از Redis برابر ۱ms؛
- یک INSERT، یک UPDATE شمارنده، یک SELECT برای برگشت نظر؛
- Response برابر ۲KB؛
- زمان خدمت اندازه‌گیری‌نشده؛ حدس ۸۰ms که ۶۰ms آن دیتابیس است.

جدول:

```text
Query/Request     = 3  (+ 1 Redis)
CPU برنامه        = کوتاه (Parse + Validation)
RAM زنده         ≈ چند KB تا چند صد KB مگر ORM گراف بسازد
Network خروجی    = 2KB × RPS
Connection DB    اشغال ≈ 60ms در هر Request
```

اگر Peak برابر ۲۰۰ RPS باشد:

```text
QPS DB     ≈ 600
Concurrency DB ≈ 200 × 0.06 = 12  → Pool حداقل حدود 16–24
Bandwidth  ناچیز
```

حالا می‌دانید این Endpoint RAM زیاد نمی‌خواهد؛ Connection و QPS می‌خواهد. فصل بعد RAM را برای کل Process حساب می‌کند، نه برای یک Body.

---

**جمع‌بندی:** هر Endpoint یک صورت‌حساب منبع است. Query، Payload، کار CPU و مدت تراکنش را جدا بنویسید. N+1 و تراکنش چاق ظرفیت را قبل از ضعیف بودن سرور می‌خورند.

**قبلی:** [فصل ۵](05-units-rps-qps-iops-and-concurrency.md) | **بعدی:** [فصل ۷ — سایز RAM](07-sizing-ram-first-practical-method.md)
