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

# ۱۸. چارچوب تصمیم: کدام Broker؟

**هدف یادگیری:** با سؤال‌های مشخص، بین RabbitMQ، Kafka، صف ابری و گزینه‌های سبک انتخاب کنید.

**پیش‌نیاز:** فصل‌های [۵](05-broker-landscape.md)، [۶](06-rabbitmq-basics.md)، [۷](07-kafka-basics.md)، [۱۴](14-scaling-backpressure.md)

**خروجی پایان فصل:** برای یک پروژهٔ فرضی، یک توصیه با دلیل و ریسک بنویسید.

**قبلی:** [Observability و عیب‌یابی](17-observability-troubleshooting.md) | **بعدی:** [Event-Driven Architecture](19-event-driven-architecture.md)

---

## ۱۸.۱ اول مسئله، بعد ابزار

قبل از نام محصول به این‌ها جواب دهید:

1. صف کار است یا جریان رویداد؟
2. چند مصرف‌کنندهٔ مستقل به همان داده نیاز دارند؟
3. Replay لازم است؟ برای چه مدتی؟
4. Ordering per-entity چقدر بحرانی است؟
5. حجم اوج msg/s و اندازهٔ پیام؟
6. تیم چقدر می‌تواند Cluster بچرخاند؟
7. Cloud-managed مجاز/مطلوب است؟
8. Latency هدف چیست؟
9. الزامات امنیتی و چندمستأجری؟
10. اکوسیستم زبان و مهارت فعلی تیم؟

## ۱۸.۲ درخت تصمیم فشرده

```text
آیا چند Consumer مستقل + Replay/Retention مهم است؟
  بله → خانواده Log (Kafka / Redpanda / Managed Kafka)
  خیر → ادامه

آیا Routing غنی و صف کار کلاسیک می‌خواهید؟
  بله → RabbitMQ (یا ActiveMQ در میراث سازمانی)
  خیر → ادامه

آیا می‌خواهید عملیات را به Cloud بسپارید؟
  بله → SQS(+SNS) / Pub/Sub / Managed service معادل
  خیر → ادامه

آیا نیاز سبک و زیرساخت موجود Redis/NATS است؟
  بله → با آگاهی از محدودیت دوام/ویژگی‌ها
  خیر → به سؤال‌های غیرعملیاتی برگردید (مهارت تیم، هزینه)
```

## ۱۸.۳ ماتریس مقایسهٔ کاربردی

| نیاز | RabbitMQ | Kafka | SQS/SNS | Redis Streams | NATS/JetStream |
|------|----------|-------|---------|---------------|----------------|
| صف کار Worker | عالی | ممکن | عالی | خوب | خوب |
| Fan-out رویداد | خوب | عالی | خوب (SNS) | متوسط | خوب |
| Replay بلند | ضعیف‌تر | عالی | محدود | محدود | متوسط |
| Routing انعطاف‌پذیر | عالی | متوسط | متوسط | کم | متوسط |
| Throughput خیلی بالا | خوب | عالی | وابسته به سهمیه | خوب تا سقف | عالی در سبک‌ها |
| عملیات خودمیزبان | متوسط | سنگین‌تر | خیلی کم | اگر Redis دارید کم | نسبتاً سبک |
| مهارت رایج | بالا | بالا | بالا در Cloud | متوسط | در حال رشد |

## ۱۸.۴ سناریوهای نمونه

| سناریو | توصیهٔ اولیه | دلیل |
|--------|----------------|------|
| فروشگاه: ایمیل و PDF بعد از سفارش | SQS یا RabbitMQ | صف کار ساده، عملیات روشن |
| پلتفرم رویداد دامنه بین ۱۰ سرویس | Kafka | چند Group، Replay، مقیاس |
| Fan-out اعلان + صف پردازش در AWS | SNS → SQS | الگوی بومی ابری |
| IoT حسگرها | MQTT broker | پروتکل و محدودیت دستگاه |
| محصول کوچک با Redis موجود | Redis Streams | سرعت شروع؛ مراقب دوام و رشد |
| میراث AMQP سازمانی | RabbitMQ | سازگاری مهارت و الگو |

## ۱۸.۵ هزینه‌های پنهان

- Kafka بدون مالکیت عملیاتی = درد شبانه؛
- RabbitMQ بدون سیاست DLQ/Idempotency = درد داده؛
- SQS ارزان شروع می‌شود ولی الگوی معماری و هزینهٔ API شمارش می‌شود؛
- «هر دو را بیاوریم» بدون مرز واضح = دو برابر پیچیدگی.

گاهی دو ابزار درست است (مثلاً Kafka برای Event، SQS برای Job)، اگر مرز مسئولیت روشن باشد.

## ۱۸.۶ تمرین تصمیم

پروژه: «بازارگاه» با ۳ تیم، رویدادهای سفارش/پرداخت، گزارش‌گیری شبانه، و ارسال SMS.

پاسخ نمونه:

- جریان دامنه `order.*` / `payment.*` روی Kafka (یا Managed)؛
- SMS/ایمیل به‌صورت صف کار جدا (Rabbit یا SQS) تا Fan-out دامنه با Job اجرایی قاطی نشود؛
- Outbox در سرویس سفارش؛
- DLQ و Lag مانیتور برای هر دو مسیر.

## ۱۸.۷ جمع‌بندی

- انتخاب Broker = تطبیق مدل ذهنی با مسئله و ظرفیت عملیات.
- Replay و چند مصرف‌کنندهٔ مستقل شما را به سمت Log می‌کشند.
- صف کار کلاسیک و Routing شما را به Rabbit/SQS می‌کشند.
- Managed بودن یک بُعد تصمیم است، نه جایگزین طراحی قابلیت اطمینان.

**بعدی:** [فصل ۱۹ — Event-Driven Architecture](19-event-driven-architecture.md)
