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

# ۶. RabbitMQ از صفر

**هدف یادگیری:** مدل Exchange / Queue / Binding را بفهمید و اولین تصویر ذهنی درست از RabbitMQ بسازید.

**پیش‌نیاز:** [فصل ۵ — نقشهٔ دنیای Brokerها](05-broker-landscape.md)

**خروجی پایان فصل:** بتوانید بگویید پیام چرا مستقیم به Queue نمی‌رود و Exchange چه نقشی دارد.

**قبلی:** [نقشهٔ دنیای Brokerها](05-broker-landscape.md) | **بعدی:** [Kafka از صفر](07-kafka-basics.md)

---

## ۶.۱ RabbitMQ چیست؟

RabbitMQ یک Message Broker کلاسیک و بالغ است که معمولاً با پروتکل **AMQP 0-9-1** کار می‌کند. تمرکزش روی:

- تحویل قابل‌اعتماد پیام به صف‌ها؛
- مسیریابی انعطاف‌پذیر؛
- الگوهای صف کار و Pub/Sub.

مدل ذهنی‌اش بیشتر «پستخانه با قوانین مرتب‌سازی نامه» است تا «نوار ضبط رویدادهای تاریخچه».

## ۶.۲ چهار مفهوم کلیدی

```text
Producer → Exchange → (Binding rules) → Queue → Consumer
```

| مفهوم | نقش |
|-------|-----|
| Producer | پیام را به یک Exchange می‌فرستد (نه معمولاً مستقیم به Queue در طراحی تمیز) |
| Exchange | تصمیم می‌گیرد پیام به کدام Queue(ها) برود |
| Binding | قانون اتصال Exchange به Queue (با routing key / pattern) |
| Queue | محل انتظار پیام برای Consumer |

> در RabbitMQ، Exchange مغز مسیریابی است؛ Queue صندوق کار است.

## ۶.۳ انواع Exchange (رایج‌ترین‌ها)

| نوع | رفتار | کاربرد رایج |
|-----|--------|----------------|
| `direct` | اگر routing key دقیقاً با Binding برابر باشد | صف‌های جدا برای `payment`، `email` |
| `topic` | تطبیق الگویی مثل `order.*` یا `order.#` | رویدادهای سلسله‌مراتبی |
| `fanout` | کپی به همهٔ Queueهای Bindشده؛ key نادیده | Broadcast واقعی |
| `headers` | مسیریابی بر اساس Headerها | سناریوهای خاص‌تر |

مثال `topic`:

- Binding: `order.*` → Queue اعلان‌ها
- پیام با key `order.created` می‌رود؛ `order.created.paid` ممکن است نرود (`*` یک بخش است، `#` چند بخش).

## ۶.۴ Durable، Persistent، Exclusive (شهودی)

| تنظیم | معنی تقریبی |
|-------|-------------|
| Durable Queue | تعریف صف بعد از Restart Broker می‌ماند |
| Persistent Message | پیام روی دیسک علامت می‌خورد تا دوام بیشتر داشته باشد |
| Exclusive Queue | فقط همان Connection می‌تواند مصرف کند |
| Auto-delete | وقتی دیگر مصرف‌کننده‌ای نیست صف پاک شود |

توجه: Durable بودن صف به‌تنهایی کافی نیست؛ برای دوام پیام معمولاً هم صف Durable و هم پیام Persistent می‌خواهید — و Publisher Confirm برای اطمینان بیشتر. جزئیات بیشتر در [فصل ۱۱](11-persistence-retries-dlq.md).

## ۶.۵ Consumer و ACK در RabbitMQ

Consumer می‌تواند:

- **Auto-ack:** به‌محض تحویل، Brokers فرض می‌کند تمام شده (خطرناک اگر پردازش وسط بمیرد)؛
- **Manual ack:** بعد از موفقیت واقعی `basic.ack` می‌فرستد؛
- در شکست: `nack` / `reject` با یا بدون Requeue.

Prefetch (`basic.qos`) می‌گوید هر Consumer چند پیام Unacked می‌تواند داشته باشد — برای عدالت توزیع بین Workerها مهم است.

## ۶.۶ الگوی صف کار (Worker Queue)

```text
Producer → Exchange(direct) → jobs queue → Worker1
                                        → Worker2
                                        → Worker3
```

هر پیام به یک Worker می‌رسد (Competing Consumers). مناسب پردازش تصویر، تولید PDF، ارسال ایمیل تکی.

## ۶.۷ الگوی Pub/Sub با Fanout یا Topic

```text
Publisher → fanout exchange
              ├── queue.notification
              ├── queue.analytics
              └── queue.audit
```

هر سرویس Queue خودش را Bind می‌کند. اگر سرویس جدید بیاید، Queue جدید Bind می‌کند؛ Publisher عوض نمی‌شود.

## ۶.۸ Dead Letter Exchange (اشاره)

اگر پیام Reject شود، Expire شود، یا Queue پر باشد، می‌توان آن را به Dead Letter Exchange فرستاد و از آنجا به صف بررسی (`DLQ`) برد. جزئیات عملی در [فصل ۱۱](11-persistence-retries-dlq.md).

## ۶.۹ چه زمانی RabbitMQ انتخاب طبیعی است؟

- نیاز به Routing غنی و الگوهای کلاسیک سازمانی؛
- صف کار با ACK روشن؛
- تیم با AMQP و مدل Exchange راحت است؛
- حجم «خیلی بزرگ Event Streaming با Replay طولانی» اولویت اول نیست.

اگر نیاز اصلی‌تان Replay چندماهه و چند Pipeline مستقل روی همان Log است، Kafka را جدی‌تر ببینید ([فصل ۷](07-kafka-basics.md)).

## ۶.۱۰ حداقل چیزهایی که در UI/CLI می‌بینید

در Management UI معمولاً می‌بینید:

- Connections / Channels؛
- Exchanges و Queues؛
- نرخ Publish / Deliver / ACK؛
- عمق صف (Queue Depth) — اگر مدام بالا برود، Consumer عقب است.

برای Lab عملی به [فصل ۲۱](21-hands-on-labs.md) بروید.

## ۶.۱۱ جمع‌بندی

- پیام به Exchange می‌رود؛ Binding مشخص می‌کند به کدام Queue.
- `direct` / `topic` / `fanout` سه ابزار روزمرهٔ مسیریابی‌اند.
- Prefetch و Manual ACK برای رفتار درست Worker حیاتی‌اند.
- RabbitMQ برای صف کار و Routing درخشان است؛ Log بلندمدت تمرکز اصلیش نیست.

**بعدی:** [فصل ۷ — Kafka از صفر](07-kafka-basics.md)
