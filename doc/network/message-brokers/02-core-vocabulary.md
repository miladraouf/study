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

# ۲. واژگان هسته

**هدف یادگیری:** زبان مشترک Messaging را یاد بگیرید تا فصل‌های بعد گیج‌کننده نشوند.

**پیش‌نیاز:** [فصل ۱ — Sync در برابر Async](01-mental-model-sync-vs-async.md)

**خروجی پایان فصل:** بتوانید یک دیاگرام ساده را با واژه‌های درست برچسب بزنید.

**قبلی:** [مدل ذهنی](01-mental-model-sync-vs-async.md) | **بعدی:** [Point-to-Point در برابر Pub/Sub](03-point-to-point-vs-pubsub.md)

---

## ۲.۱ بازیگران اصلی

| واژه | نقش |
|------|-----|
| Producer (یا Publisher) | پیام را می‌سازد و به Broker می‌فرستد |
| Consumer (یا Subscriber) | پیام را از Broker می‌خواند و پردازش می‌کند |
| Message Broker | واسطهٔ دریافت، نگه‌داری، مسیریابی و تحویل |
| Message | واحد دادهٔ رد و بدل‌شده (بدنه + فراداده) |
| Client | هر برنامه‌ای که به Broker وصل می‌شود (Producer یا Consumer یا هر دو) |

یک سرویس می‌تواند هم‌زمان Producer و Consumer باشد: مثلاً `Payment` رویداد `OrderCreated` را می‌خواند و `PaymentCompleted` را می‌نویسد.

## ۲.۲ محل نگه‌داری پیام

نام‌ها بین محصولات فرق می‌کنند، اما ایده مشترک است:

| مفهوم | معنی روزمره | مثال محصول |
|-------|-------------|------------|
| Queue | صف کار؛ معمولاً هر پیام یک‌بار توسط یک Worker برداشته می‌شود | RabbitMQ Queue، SQS |
| Topic | کانال موضوعی؛ اغلب چند خواننده می‌توانند همان رویداد را ببینند | Kafka Topic، SNS Topic |
| Stream | جریان مرتب رویدادها با امکان Replay | Kafka، Redis Streams |
| Exchange | در RabbitMQ: ورودی که تصمیم می‌گیرد پیام به کدام Queue برود | Direct / Topic / Fanout Exchange |
| Binding | قانون اتصال Exchange به Queue | routing key / pattern |

اگر فعلاً فقط یک تصویر می‌خواهید:

```text
Producer → [Broker: Queue یا Topic] → Consumer
```

## ۲.۳ چرخهٔ عمر یک پیام (نسخهٔ ساده)

1. Producer پیام را Publish می‌کند.
2. Broker آن را می‌پذیرد و در مقصد منطقی (Queue/Topic) نگه می‌دارد.
3. Consumer پیام را دریافت (Deliver / Fetch) می‌کند.
4. Consumer کار را انجام می‌دهد.
5. Consumer با ACK می‌گوید «تمام شد» یا با NACK/Reject می‌گوید «ناموفق».
6. Broker بر اساس تنظیمات، پیام را حذف می‌کند، دوباره می‌دهد، یا به DLQ می‌فرستد.

جزئیات ACK و تضمین تحویل در [فصل ۱۰](10-delivery-guarantees.md) است.

## ۲.۴ واژه‌هایی که زود قاطی می‌شوند

| واژه | آنچه هست | آنچه نیست |
|------|----------|-----------|
| Broker | محصول/سرویس واسطه | خودِ الگوی Pub/Sub به‌تنهایی |
| Queue | ساختار تحویل/نگه‌داری | مترادف اجباری با Kafka Topic |
| Event | «چیزی اتفاق افتاد» (واقعیت گذشته) | لزوماً همان Command |
| Command | «لطفاً این کار را بکن» | لزوماً Broadcast به همه |
| Job / Task | واحد کار برای Worker | همیشه Event دامنه نیست |

تمایز مفید:

- **Command (فرمان):** `ChargePayment` — یک گیرندهٔ مسئول.
- **Event (رویداد):** `PaymentCharged` — خبری برای علاقه‌مندان.

## ۲.۵ Connection، Channel، Client Library

| لایه | معنی |
|------|------|
| Connection | اتصال شبکهٔ پایدار به Broker (TCP و معمولاً TLS) |
| Channel / Session | مسیر منطقی روی همان اتصال (در AMQP رایج است) |
| Client Library | SDK زبان شما برای Publish/Consume |
| Protocol | قرارداد سیم: AMQP، MQTT، Kafka Protocol، … |

برای شروع کافی است بدانید: برنامهٔ شما با Library به Broker وصل می‌شود؛ جزئیات Protocol را بعداً عمیق می‌کنید.

## ۲.۶ Throughput، Latency، Lag

| معیار | سؤال |
|-------|------|
| Throughput | در واحد زمان چند پیام رد و بدل می‌شود؟ |
| Latency | از Publish تا Consume تقریباً چقدر طول می‌کشد؟ |
| Consumer Lag | Consumer چقدر از نوک جریان عقب است؟ |

Lag بالا یعنی کار انباشته شده؛ همیشه به معنی «Broker خراب است» نیست — گاهی Consumer کند است یا مقیاس کم است.

## ۲.۷ نقشهٔ یک جمله

> **Producer** یک **Message** را به **Broker** می‌فرستد؛ Broker آن را در **Queue/Topic** نگه می‌دارد تا **Consumer** بردارد، پردازش کند و **ACK** بدهد.

اگر این جمله را روان بگویید، واژگان هسته را دارید.

## ۲.۸ جمع‌بندی

- سه نقش ثابت: Producer، Broker، Consumer.
- Queue و Topic دو برچسب رایج برای مقصد منطقی‌اند؛ رفتار دقیق وابسته به محصول است.
- Event و Command را از هم جدا کنید تا طراحی دامنه قاطی نشود.
- Lag و Latency را با Throughput اشتباه نگیرید.

**بعدی:** [فصل ۳ — Point-to-Point در برابر Pub/Sub](03-point-to-point-vs-pubsub.md)
