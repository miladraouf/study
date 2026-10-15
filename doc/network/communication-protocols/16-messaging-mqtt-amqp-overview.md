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

# ۱۶. Messaging: MQTT و AMQP در یک نگاه

**هدف یادگیری:** ارتباط Message-oriented را از Request/Response جدا کنید و جای MQTT/AMQP را نسبت به TCP و gRPC بشناسید.

**پیش‌نیاز:** [فصل ۱۵ — gRPC](15-grpc-and-protobuf.md)، [فصل ۶ — TCP در برابر UDP](06-tcp-vs-udp-when-to-use.md)

**خروجی پایان فصل:** بگویید کی صف/Pub-Sub بهتر از فراخوانی همزمان است.

**قبلی:** [gRPC و Protobuf](15-grpc-and-protobuf.md) | **بعدی:** [Proxy و LB](17-proxy-lb-connection-pooling.md)

---

## ۱۶.۱ دو دنیای متفاوت

| سبک | انتظار Caller | مثال |
|-----|----------------|------|
| Request/Response همزمان | پاسخ الان یا خطا | HTTP، gRPC Unary |
| Messaging ناهمزمان | پیام را تحویل سیستم پیام می‌دهم | صف، Pub/Sub |

Messaging برای جداسازی زمانی و مکانی سرویس‌هاست: Producer کاری به آنلاین بودن لحظه‌ای Consumer ندارد (با توجه به ضمانت‌های Broker).

## ۱۶.۲ مفاهیم مشترک

- **Producer / Publisher:** پیام می‌فرستد.
- **Consumer / Subscriber:** پیام را می‌گیرد و پردازش می‌کند.
- **Broker:** واسطه (RabbitMQ، Kafka در مدل خودش، Brokerهای MQTT، ...).
- **Queue:** صف نقطه‌ای کار.
- **Topic / Pub-Sub:** پخش موضوعی به چند مشترک.
- **Ack:** تأیید پردازش تا پیام دوباره تحویل نشود (بسته به تنظیمات).

حمل زیرین اغلب TCP است؛ پروتکل Messaging معنی و ضمانت تحویل منطقی را می‌سازد.

## ۱۶.۳ MQTT در یک نگاه

MQTT پروتکل سبک Publish/Subscribe است؛ در IoT و دستگاه‌های محدود بسیار رایج.

ویژگی‌های ذهنی:

- Topic-based؛
- QoS سطوح ۰/۱/۲ (از آتش‌و‌فراموش تا تحویل مطمئن‌تر)؛
- Overhead کم؛ مناسب لینک ضعیف؛
- معمولاً روی TCP (و با TLS).

برای سنسور دما عالی است؛ برای تراکنش بانکی پیچیده با Workflow غنی، معمولاً ابزار اصلی نیست.

## ۱۶.۴ AMQP در یک نگاه

AMQP (مثلاً در اکوسیستم RabbitMQ) قرارداد غنی‌تری برای Messaging سازمانی است:

- Queue، Exchange، Binding؛
- Routing انعطاف‌پذیر؛
- Ack، Persistence، الگوهای Work Queue و Pub/Sub؛
- مناسب یکپارچه‌سازی سرویس‌های Backend.

Kafka از نظر مدل Log توزیع‌شده متفاوت است و لزوماً «AMQP» نیست؛ ولی در سبد ذهنی «پیام ناهمزمان برای مقیاس» کنار این‌ها می‌نشیند.

## ۱۶.۵ کی Messaging، کی gRPC/HTTP؟

| نیاز | انتخاب متداول |
|------|----------------|
| کاربر منتظر پاسخ فوری است | HTTP / gRPC |
| کار طولانی بعد از پذیرش | صف |
| Fan-out به چند سرویس | Pub/Sub |
| دستگاه‌های IoT کم‌قدرت | MQTT |
| Workflow بین تیم‌های مستقل با Buffer | AMQP/صف سازمانی |
| Stream رویداد دامنه در مقیاس بزرگ | اغلب Log-based (Kafka و مشابه) |

الگوی رایج: API لبه درخواست را می‌پذیرد (HTTP/gRPC) و کار سنگین را روی صف می‌اندازد.

## ۱۶.۶ دام‌های ذهنی

- «اگر MQTT گذاشتم، Exactly-once رایگان دارم» — خیر؛ Semantics را صریح طراحی کنید.
- ترتیب سراسری همیشه رایگان نیست.
- Retry بدون Idempotency = پردازش تکراری خطرناک.
- Monitoring صف (Depth، Age) به اندازه Latency API مهم است.

## ۱۶.۷ جمع‌بندی

- Messaging ناهمزمان مکمل Request/Response است نه جایگزین همیشگی.
- MQTT برای IoT/سبک؛ AMQP برای یکپارچه‌سازی سازمانی غنی‌تر.
- زیر همه معمولاً TCP است؛ ارزش در Broker و ضمانت‌های منطقی است.

**تمرین فکری:** ثبت سفارش باید فوری `orderId` برگرداند ولی صدور فاکتور PDF می‌تواند ۳۰ ثانیه طول بکشد. مرز HTTP و صف را کجا می‌کشید؟

**قبلی:** [gRPC و Protobuf](15-grpc-and-protobuf.md) | **بعدی:** [Proxy و LB](17-proxy-lb-connection-pooling.md)
