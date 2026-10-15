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

# Message Broker؛ از صفر تا Expert

وقتی سرویس A باید به سرویس B بگوید «سفارش ثبت شد»، دو راه کلی دارید: همین الان تماس بگیرید و منتظر پاسخ بمانید (همگام / Synchronous)، یا پیام را جایی بگذارید تا B وقتی آماده بود بردارد (ناهمگام / Asynchronous). Message Broker همان «جایی» است که پیام‌ها را نگه می‌دارد، مسیریابی می‌کند و گیرندگان را از فرستندگان جدا می‌کند.

سؤال محوری شما احتمالاً این است:

> Message Broker دقیقاً چیست؟ با Queue چه فرقی دارد؟ RabbitMQ و Kafka چه تفاوتی دارند و من کدام را لازم دارم؟

پاسخ کوتاه: Broker واسطه‌ای برای پیام است؛ Queue یکی از الگوهای تحویل است؛ Kafka بیشتر شبیه Log توزیع‌شده برای Event Streaming است و RabbitMQ بیشتر شبیه کارگزار کلاسیک صف/مسیریابی. جزئیات و انتخاب درست در فصل‌ها می‌آید.

> Message Broker جفت‌شدگی زمانی و مکانی سرویس‌ها را کم می‌کند: فرستنده لازم نیست بداند گیرنده کی و کجاست.

## ۱. موضوع در یک نگاه

| عبارت | معنی روزمره |
|--------|-------------|
| Message Broker | واسطهٔ دریافت، نگه‌داری و تحویل پیام بین سرویس‌ها |
| Producer / Publisher | فرستندهٔ پیام |
| Consumer / Subscriber | گیرندهٔ پیام |
| Queue | صف؛ معمولاً یک پیام را یک Consumer برمی‌دارد (Point-to-Point) |
| Topic | موضوع؛ معمولاً چند Subscriber می‌توانند همان رویداد را ببینند (Pub/Sub) |
| Exchange | در RabbitMQ: نقطهٔ ورود و تصمیم مسیریابی |
| Partition / Offset | در Kafka: برش‌های موازی Topic و موقعیت خواندن |
| ACK / NACK | تأیید یا رد پردازش پیام |
| Delivery Guarantee | تضمین تحویل: حداکثر یک‌بار، حداقل یک‌بار، دقیقاً یک‌بار |
| Dead Letter Queue (DLQ) | صف پیام‌های شکست‌خورده برای بررسی بعدی |
| Event-Driven | معماری مبتنی بر رویداد به‌جای فراخوانی مستقیم همیشگی |

جریان ذهنی ساده:

```text
Producer → Broker (Queue / Topic) → Consumer(ها)
              ↓
     نگه‌داری، مسیریابی، Retry، مقیاس
```

## ۲. دامنه و مرز مجموعه

**داخل دامنه:**

- چرا Messaging لازم می‌شود و چه مشکلی از Sync حل می‌کند؛
- واژگان هسته: Producer، Consumer، Message، Queue، Topic؛
- Point-to-Point در برابر Publish/Subscribe؛
- آناتومی پیام و Metadata؛
- نقشهٔ محصولات: RabbitMQ، Kafka، Redis Streams، NATS، SQS/SNS و مانند آن‌ها؛
- الگوهای روزمره: Fire-and-Forget، Fan-out، Competing Consumers، Request/Reply؛
- Delivery Guarantee، Persistence، Retry، DLQ؛
- Ordering، Partition، Consumer Group؛
- Serialization، Schema، Idempotency؛
- مقیاس، Backpressure، Outbox، Saga؛
- امنیت دفاعی، Observability و عیب‌یابی؛
- چارچوب انتخاب Broker؛
- Event-Driven Architecture و نگاهی به داخلی‌های Replication/Storage؛
- آزمایش دست‌به‌کیبورد، واژه‌نامه و چک‌لیست.

**عمداً خارج از دامنه (جز ارجاع کوتاه):**

- پیاده‌سازی کرنل Broker از صفر یا نوشتن موتور ذخیره‌سازی؛
- آموزش کامل Kubernetes / Service Mesh به‌عنوان دورهٔ مستقل؛
- بهره‌برداری تهاجمی، Exploit یا سوءاستفاده از Broker در شبکهٔ دیگران؛
- جزئیات ریاضی Consensus الگوریتم‌ها فراتر از سطح کاربردی؛
- مقایسهٔ قیمت دقیق Cloud در یک منطقهٔ خاص (اصول انتخاب کافی است).

پیش‌فرض مخاطب: با مفهوم سرویس/API آشنا هستید. فرض نمی‌کنیم قبلاً Kafka یا RabbitMQ کار کرده باشید.

## ۳. پیش‌نیازها

- آشنایی سطحی با حداقل یک زبان برنامه‌نویسی (برای فهم مثال‌ها)؛
- دانستن اینکه دو برنامه می‌توانند از طریق شبکه حرف بزنند (HTTP کافی است)؛
- اختیاری: تجربهٔ میکروسرویس — اگر ندارید، از فصل ۱ شروع کنید؛
- برای Labs: Docker و ترمینال توصیه‌شده است.

## ۴. نقشهٔ فصل‌ها

### Foundations (مبانی)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 01 | [مدل ذهنی: Sync در برابر Async](01-mental-model-sync-vs-async.md) | می‌گویید Broker چه مشکلی را حل می‌کند |
| 02 | [واژگان هسته](02-core-vocabulary.md) | Producer، Consumer، Broker، Message را درست به‌کار می‌برید |
| 03 | [Point-to-Point در برابر Pub/Sub](03-point-to-point-vs-pubsub.md) | دو الگوی بنیادی تحویل را تشخیص می‌دهید |
| 04 | [آناتومی یک Message](04-message-anatomy.md) | Header، Body و Metadata را طراحی می‌کنید |
| 05 | [نقشهٔ دنیای Brokerها](05-broker-landscape.md) | Queue کلاسیک را از Event Streaming جدا می‌کنید |

خروجی سطح: بدون ترس توضیح می‌دهید Messaging چیست و کجا به کار می‌آید.

### Daily Use (استفادهٔ روزمره)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 06 | [RabbitMQ از صفر](06-rabbitmq-basics.md) | Exchange، Queue و Binding را شهودی فهمیده‌اید |
| 07 | [Kafka از صفر](07-kafka-basics.md) | Topic، Partition، Offset و Consumer Group را می‌شناسید |
| 08 | [الگوهای Messaging روزمره](08-everyday-messaging-patterns.md) | برای سناریوی واقعی یک الگو انتخاب می‌کنید |
| 09 | [اشتباهات رایج مبتدی](09-common-beginner-mistakes.md) | دام‌های متداول را پیش از Production می‌شناسید |

خروجی سطح: دو خانوادهٔ اصلی (RabbitMQ و Kafka) و الگوهای روزمره را نقشه دارید.

### Intermediate (میانی)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 10 | [تضمین تحویل و ACK](10-delivery-guarantees.md) | At-most / At-least / Exactly-once را با معامله‌ها توضیح می‌دهید |
| 11 | [Persistence، Retry و DLQ](11-persistence-retries-dlq.md) | شکست را بدون گم‌شدن یا حلقهٔ بی‌پایان مدیریت می‌کنید |
| 12 | [ترتیب، Partition و مقیاس مصرف](12-ordering-partitions-consumer-groups.md) | Ordering را با Throughput سبک‌سنگین می‌کنید |
| 13 | [Serialization، Schema و Idempotency](13-serialization-schema-idempotency.md) | قرارداد پیام و پردازش تکراری را ایمن می‌کنید |

خروجی سطح: پیام را «فقط بفرست» نمی‌بینید؛ قابلیت اطمینان را طراحی می‌کنید.

### Advanced (پیشرفته)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 14 | [مقیاس، Competing Consumers و Backpressure](14-scaling-backpressure.md) | صف انباشته و فشار معکوس را مهار می‌کنید |
| 15 | [Transaction، Outbox و Saga](15-transactions-outbox-saga.md) | Consistency بین DB و Broker را حل می‌کنید |
| 16 | [امنیت و سخت‌سازی دفاعی](16-security-and-hardening.md) | AuthN/AuthZ، TLS و کنترل دسترسی را می‌گذارید |
| 17 | [Observability و عیب‌یابی](17-observability-troubleshooting.md) | Lag، Duplicate و Poison Message را تشخیص می‌دهید |
| 18 | [چارچوب تصمیم: کدام Broker؟](18-choosing-broker-decision-framework.md) | برای پروژهٔ واقعی ابزار را با دلیل برمی‌گزینید |

خروجی سطح: طراحی و عملیات در سطح سیستم، نه فقط «دانستن اسم محصول».

### Expert (خبره)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 19 | [Event-Driven Architecture](19-event-driven-architecture.md) | مرز سرویس و قرارداد رویداد را معماری می‌کنید |
| 20 | [داخلی‌ها: Replication و Storage](20-broker-internals-replication-storage.md) | رفتار HA و دوام داده را از داخل می‌فهمید |
| 21 | [آزمایش‌های دست‌به‌کیبورد](21-hands-on-labs.md) | سناریوها را خودتان روی Broker مشاهده می‌کنید |
| 22 | [واژه‌نامه و چک‌لیست‌ها](22-glossary-and-checklists.md) | مرجع فشرده برای مرور و کار روزانه دارید |

خروجی سطح: می‌توانید Messaging را در معماری واقعی طراحی، امن، مشاهده و عیب‌یابی کنید.

## ۵. ترتیب پیشنهادی مطالعه

1. فصل‌های 01 تا 05 را پشت سر هم بخوانید؛ این‌ها زیربنای همه چیزند.
2. 06 و 07 را هر دو بخوانید حتی اگر فقط یکی را در کار دارید — مقایسه مدل ذهنی را می‌سازد.
3. قبل از Production، 09 تا 13 را تمام کنید.
4. فصل‌های Advanced را وقتی یک سیستم واقعی دارید بخوانید تا مثال‌ها زنده شوند.
5. فصل 21 را موازی با یادگیری انجام دهید؛ فقط در انتها نگذارید.

## ۶. خروجی نهایی مجموعه

پس از اتمام مسیر می‌توانید:

- بگویید چرا و کجا به‌جای HTTP مستقیم از Broker استفاده می‌کنید؛
- Point-to-Point و Pub/Sub را با مثال توضیح دهید؛
- تفاوت ذهنی RabbitMQ و Kafka را شرح دهید؛
- Delivery Guarantee، Retry و DLQ را طراحی کنید؛
- Ordering و مقیاس Consumer را سبک‌سنگین کنید؛
- الگوی Outbox / Saga را در جای درست پیشنهاد دهید؛
- برای یک پروژه، Broker مناسب را با دلیل انتخاب کنید.

**شروع:** [فصل ۱ — مدل ذهنی Sync در برابر Async](01-mental-model-sync-vs-async.md)
