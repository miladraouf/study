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

# ۷. Kafka از صفر

**هدف یادگیری:** مدل Topic / Partition / Offset / Consumer Group را بفهمید و Kafka را با صف کلاسیک قاطی نکنید.

**پیش‌نیاز:** [فصل ۶ — RabbitMQ از صفر](06-rabbitmq-basics.md) (حتی اگر Kafka-only هستید، مقایسه کمک می‌کند)

**خروجی پایان فصل:** بتوانید توضیح دهید چرا چند Partition داریم و Consumer Group چه معنایی دارد.

**قبلی:** [RabbitMQ از صفر](06-rabbitmq-basics.md) | **بعدی:** [الگوهای Messaging روزمره](08-everyday-messaging-patterns.md)

---

## ۷.۱ Kafka چیست؟

Apache Kafka یک پلتفرم **Event Streaming** مبتنی بر **Distributed Commit Log** است. به‌جای «پیام را بده و پاک کن»، بیشتر شبیه:

> رویدادها را به‌ترتیب در یک Log بنویس؛ خواننده‌ها با نشانه‌شان (Offset) جلو بیایند.

برای Pipeline داده، رویداد دامنه، و مصرف چندبارهٔ همان جریان عالی است.

## ۷.۲ مفاهیم هسته

| مفهوم | معنی |
|-------|------|
| Topic | نام منطقی جریان (مثلاً `orders`) |
| Partition | برش موازی Topic؛ واحد مقیاس و Ordering |
| Offset | شمارهٔ موقعیت پیام داخل یک Partition |
| Producer | می‌نویسد؛ معمولاً با Key برای Partition |
| Consumer | می‌خواند و Offset را جلو می‌برد |
| Consumer Group | گروهی از Consumerها که با هم یک Topic را تقسیم می‌کنند |
| Broker | یک نود سرور Kafka (کلuster از چند Broker) |
| Retention | چقدر پیام در Log می‌ماند (زمان یا حجم) |

```text
Topic: orders
  Partition 0: [0][1][2][3]...
  Partition 1: [0][1][2]...
  Partition 2: [0][1][2][3][4]...
```

## ۷.۳ Ordering: فقط داخل Partition

تضمین ترتیب در Kafka **per-partition** است، نه لزوماً روی کل Topic.

اگر همهٔ رویدادهای یک `orderId` باید مرتب بمانند، همان `orderId` را Key کنید تا به یک Partition بروند.

Trade-off:

- Partition بیشتر → موازی‌سازی بیشتر؛
- Ordering سراسری سخت‌تر / غیرعملی در مقیاس بالا.

جزئیات در [فصل ۱۲](12-ordering-partitions-consumer-groups.md).

## ۷.۴ Consumer Group: صف و Pub/Sub هم‌زمان

جادوی ذهنی Kafka اینجاست:

| وضعیت | رفتار |
|-------|--------|
| یک Consumer Group روی Topic | Partitionها بین اعضای Group تقسیم می‌شوند ≈ Competing Consumers |
| دو Consumer Group جدا روی همان Topic | هر Group کپی منطقی خودش را می‌خواند ≈ Pub/Sub |

```text
Topic orders
  Group billing:   C1←P0,P1   C2←P2
  Group analytics: C3←P0,P1,P2 (یا تقسیم دیگر)
```

اگر داخل یک Group تعداد Consumer بیشتر از Partition باشد، بعضی Consumerها بیکار می‌مانند.

## ۷.۵ Commit کردن Offset

Consumer بعد از پردازش (یا بر اساس استراتژی) Offset را Commit می‌کند یعنی: «تا اینجا را خواندم».

| استراتژی | ریسک |
|-----------|------|
| Commit خیلی زود (قبل از پردازش) | از دست رفتن اثر کار هنگام Crash |
| Commit خیلی دیر | احتمال Duplicate بعد از Crash |
| Auto-commit بدون فکر | کنترل سخت روی Exactly-once کسب‌وکاری |

به همین دلیل Idempotency در Consumer حیاتی است ([فصل ۱۳](13-serialization-schema-idempotency.md)).

## ۷.۶ Retention و Replay

پیام‌ها معمولاً بلافاصله پاک نمی‌شوند؛ بر اساس Retention نگه داشته می‌شوند. بنابراین:

- Consumer جدید می‌تواند از اول (یا از زمان مشخص) بخواند؛
- باگ را Fix می‌کنید و جریان را Replay می‌کنید؛
- این با صف کلاسیک که بعد از ACK پیام را برمی‌دارد فرق دارد.

## ۷.۷ مقایسهٔ سریع با RabbitMQ

| موضوع | RabbitMQ | Kafka |
|-------|----------|-------|
| مدل | صف + Exchange | Log پارتیشن‌شده |
| مصرف | معمولاً Push به Consumer | Pull توسط Consumer |
| بعد از خواندن | معمولاً حذف از صف | ماندن تا Retention |
| Routing | بسیار غنی | بیشتر Key/Partition + لایهٔ اپ |
| Replay | محدود/غیرهدف اصلی | نقطهٔ قوت |
| صف کار کلاسیک | عالی | ممکن، اما با مدل Group/Partition |

## ۷.۸ اجزای اطراف که زود می‌شنوید

| نام | نقش کوتاه |
|-----|-----------|
| ZooKeeper / KRaft | هماهنگی خوشه (نسخه‌های جدید به KRaft مهاجرت کرده‌اند) |
| Schema Registry | مدیریت Schema برای Avro/JSON Schema/Protobuf |
| Kafka Connect | ورود/خروج داده از سیستم‌های خارجی |
| Kafka Streams / ksqlDB | پردازش جریان نزدیک به Kafka |

برای شروع، Topic و Consumer Group کافی است؛ بقیه را وقتی نیاز آمد اضافه کنید.

## ۷.۹ چه زمانی Kafka انتخاب طبیعی است؟

- چند تیم باید مستقل همان رویدادها را مصرف کنند؛
- Replay و Retention مهم است؛
- Throughput بالا و مقیاس افقی اولویت دارد؛
- Event-Driven و Data Pipeline دارید.

اگر فقط یک صف ایمیل ساده می‌خواهید، ممکن است Kafka سنگین باشد.

## ۷.۱۰ جمع‌بندی

- Kafka = Log توزیع‌شده با Topic و Partition.
- ترتیب تضمینی داخل Partition است.
- Consumer Group هم‌زمان مدل رقابت و مدل Fan-out را می‌سازد.
- Offset و Retention رفتار Replay را ممکن می‌کنند.

**بعدی:** [فصل ۸ — الگوهای Messaging روزمره](08-everyday-messaging-patterns.md)
