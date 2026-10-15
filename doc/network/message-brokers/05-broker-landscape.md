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

# ۵. نقشهٔ دنیای Brokerها

**هدف یادگیری:** خانواده‌های اصلی ابزار Messaging را بشناسید و Queue کلاسیک را از Event Streaming جدا کنید.

**پیش‌نیاز:** [فصل ۴ — آناتومی یک Message](04-message-anatomy.md)

**خروجی پایان فصل:** بتوانید بگویید یک ابزار بیشتر «کارگزار صف» است یا «Log رویداد قابل Replay».

**قبلی:** [آناتومی یک Message](04-message-anatomy.md) | **بعدی:** [RabbitMQ از صفر](06-rabbitmq-basics.md)

---

## ۵.۱ یک نام، چند خانواده

«Message Broker» برچسب چتری است. زیرش حداقل این خانواده‌ها را ببینید:

| خانواده | ایدهٔ مرکزی | مثال |
|---------|-------------|------|
| Traditional Message Broker | مسیریابی غنی، صف کار، ACK سنتی | RabbitMQ، ActiveMQ |
| Distributed Log / Event Streaming | نوشتن مرتب در Log، مصرف با Offset، Replay | Apache Kafka، Redpanda، Pulsar (نزدیک) |
| Lightweight / Cloud Queue | صف سادهٔ مدیریت‌شده | Amazon SQS، Azure Queue Storage |
| Pub/Sub مدیریت‌شده | Fan-out ابری | Amazon SNS، Google Pub/Sub |
| Broker سبک / Edge | تأخیر کم، سادگی، گاهی IoT | NATS، MQTT Brokers |
| Stream در حافظه/سبک | صف/استریم روی زیرساخت موجود | Redis Streams، Redis Pub/Sub |

هیچ‌کدام «همیشه بهتر» نیستند؛ با مسئله جور می‌شوند.

## ۵.۲ تفاوت ذهنی حیاتی: Queue در برابر Log

### صف کلاسیک (مثلاً RabbitMQ)

- پیام مصرف و ACK می‌شود → معمولاً از صف می‌رود؛
- تمرکز روی **تحویل کار** به Worker؛
- Replay تاریخچهٔ طولانی معمولاً هدف اصلی نیست؛
- Routing انعطاف‌پذیر (Exchangeها) نقطهٔ قوت است.

### Log توزیع‌شده (مثلاً Kafka)

- پیام‌ها برای مدتی (یا compact) در Partition می‌مانند؛
- Consumer با **Offset** می‌گوید تا کجا خوانده؛
- چند Consumer Group مستقل می‌توانند همان داده را Replay کنند؛
- Throughput بالا و Event Streaming نقطهٔ قوت است.

```text
Queue mindset:  "کار را بده، بعد از انجام پاکش کن"
Log mindset:    "رویداد را بنویس؛ خواننده‌ها با نشانه‌شان جلو بیایند"
```

## ۵.۳ مرور سریع محصولات رایج

### RabbitMQ

- پروتکل اصلی: AMQP 0-9-1 (به‌علاوه پلاگین‌هایی مثل MQTT/STOMP)؛
- مفاهیم: Exchange، Queue، Binding، Routing Key؛
- عالی برای: کار صف‌محور، Routing پیچیده، سیستم‌های سنتی سازمانی.
- جزئیات: [فصل ۶](06-rabbitmq-basics.md)

### Apache Kafka

- پروتکل و مدل خود؛ Topic/Partition/Offset/Consumer Group؛
- عالی برای: Event Streaming، Pipeline داده، چند مشترک مستقل، Replay.
- جزئیات: [فصل ۷](07-kafka-basics.md)

### Redis Streams / Pub/Sub

- Redis Pub/Sub: سریع و ساده، اما معمولاً بدون دوام قوی برای همهٔ سناریوها؛
- Redis Streams: نزدیک‌تر به صف/استریم با Consumer Group؛
- عالی برای: نیاز سبک، وقتی Redis از قبل در معماری هست و الزامات دوام متوسط است.

### NATS / NATS JetStream

- NATS هسته: پیام‌رسانی بسیار سبک و سریع؛
- JetStream: Persistence و Stream؛
- عالی برای: سرویس‌های cloud-native با نیاز به سادگی و تأخیر کم.

### MQTT Brokers

- مناسب IoT و دستگاه‌های محدود؛
- QoSهای ۰/۱/۲؛
- اغلب «Broker عمومی سازمانی» شما نیست، ولی برای حسگر/موبایل رایج است.

### SQS + SNS (و معادل‌های ابری)

- SNS برای Fan-out، SQS برای صف کار؛
- مدیریت عملیات کمتر، قفل فروشنده و مدل هزینهٔ ابری؛
- عالی برای: تیم‌هایی که می‌خواهند کمتر Cluster بچرخانند.

## ۵.۴ ESB کجا ایستاده؟

Enterprise Service Bus (گذرگاه سرویس سازمانی) نسل قدیمی‌تر/همسایه است:

- اغلب Orchestration سنگین، Transformation، و یکپارچه‌سازی متمرکز؛
- در معماری مدرن میکروسرویس معمولاً به‌جای ESB چاق، Broker باریک + منطق در سرویس‌ها ترجیح داده می‌شود.

Broker خوب را با «مغز همهٔ کسب‌وکار داخل Broker» اشتباه نگیرید.

## ۵.۵ معیارهای اولیه‌ای برای نقشه‌خوانی

وقتی ابزار جدید می‌بینید، این سؤال‌ها را بپرسید:

1. مدل ذهنی‌اش Queue است یا Log؟
2. Push به Consumer است یا Pull توسط Consumer؟
3. Ordering را چطور تعریف می‌کند؟
4. Replay دارد؟
5. Routing چقدر غنی است؟
6. عملیات: Cluster، Disk، Multi-AZ چقدر سخت است؟
7. اکوسیستم Client و Observability چگونه است؟

چارچوب انتخاب کامل‌تر در [فصل ۱۸](18-choosing-broker-decision-framework.md).

## ۵.۶ انتخاب خام برای مبتدی (فقط جهت‌گیری)

| نیاز شما | جهت‌گیری اولیه |
|----------|----------------|
| صف کار Workerها، Routing انعطاف‌پذیر | RabbitMQ یا SQS |
| رویدادهای دامنه، چند مصرف‌کننده، Replay، حجم بالا | Kafka / Redpanda |
| Fan-out ساده در Cloud | SNS→SQS یا Pub/Sub |
| نیاز خیلی سبک داخل یک محصول کوچک | Redis Streams / NATS (با آگاهی از محدودیت‌ها) |
| IoT | MQTT |

این جدول جایگزین تحلیل نیست؛ فقط از فلج انتخاب جلوگیری می‌کند.

## ۵.۷ مرز این فصل

اینجا وارد نصب و تنظیمات عمیق نمی‌شویم. هدف فقط نقشه است تا وقتی نام‌ها را می‌شنوید، خانواده و مدل ذهنی‌شان را بشناسید.

## ۵.۸ جمع‌بندی

- «Broker» یک خانواده است، نه یک محصول.
- مهم‌ترین دوگان: صف کار در برابر Log قابل Replay.
- RabbitMQ و Kafka هر دو قدرتمندند ولی سؤال‌های متفاوتی را جواب می‌دهند.
- Cloud Queue/PubSub عملیات را ساده می‌کنند؛ مدل ذهنی همان اصول را دارد.

**بعدی:** [فصل ۶ — RabbitMQ از صفر](06-rabbitmq-basics.md)
