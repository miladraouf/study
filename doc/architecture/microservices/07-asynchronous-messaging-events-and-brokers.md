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

# ۰۷ — پیام‌رسانی ناهم‌زمان، Event و Broker

وقتی **Synchronous Communication (ارتباط هم‌زمان)** Coupling (جفت‌شدگی) زمانی، Latency (تأخیر) زنجیره‌ای یا Availability (دسترس‌پذیری) ضعیف ایجاد می‌کند، **Asynchronous Messaging (پیام‌رسانی ناهم‌زمان)** جایگزین می‌شود. این فصل تفاوت **Command (فرمان)**، **Event (رویداد)** و **Message (پیام)** را روشن می‌کند؛ نقش **Message Broker (میان‌افزار پیام)** را توضیح می‌دهد؛ تضمین‌های تحویل **At-Least-Once (حداقل یک‌بار)**، **At-Most-Once (حداکثر یک‌بار)** و **Exactly-Once (دقیقاً یک‌بار)** را واقع‌بینانه بررسی می‌کند؛ و پیش‌نمایشی از **Outbox Pattern (الگوی صندوق خروجی)**، **Choreography (رقص‌آرایی)** و **Orchestration (ارکستراسیون)** ارائه می‌دهد.

## فهرست مطالب

1. [چرا Async در Microservices](#چرا-async-در-microservices)
2. [Command، Event و Message](#command-event-و-message)
3. [نقش Message Broker](#نقش-message-broker)
4. [تضمین‌های تحویل](#تضمین‌های-تحویل)
5. [Consumer Group و Ordering](#consumer-group-و-ordering)
6. [Poison Message و Dead Letter Queue](#poison-message-و-dead-letter-queue)
7. [Transactional Outbox (پیش‌نمایش)](#transactional-outbox-پیش‌نمایش)
8. [Choreography vs Orchestration (پیش‌نمایش)](#choreography-vs-orchestration-پیش‌نمایش)
9. [Kafka vs RabbitMQ: عوامل تصمیم](#kafka-vs-rabbitmq-عوامل-تصمیم)
10. [سناریوی عملی: سفارش ثبت شد](#سناریوی-عملی-سفارش-ثبت-شد)
11. [اشتباهات رایج](#اشتباهات-رایج)
12. [تمرین‌ها](#تمرین‌ها)
13. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

پس از مطالعهٔ این فصل باید بتوانید:

- Command، Event و Message را از هم تفکیک و برای هر Use Case انتخاب کنید.
- نقش Broker، Topic (موضوع)، Queue (صف) و Partition (بخش) را توضیح دهید.
- تفاوت At-Least-Once، At-Most-Once و Exactly-Once را با پیامدهای Idempotency (یک‌بار‌اجرایی منطقی) شرح دهید.
- Consumer Group، Ordering و محدودیت‌های آن را طراحی کنید.
- Poison Message و Dead Letter Queue (صف نامهٔ مرده) را مدیریت کنید.
- Outbox و Saga را در سطح مفهومی بشناسید (جزئیات در فصل ۹).
- بین Kafka و RabbitMQ بر اساس نیاز سیستم تصمیم بگیرید.

## پیش‌نیاز

- [فصل ۰۶ — ارتباط هم‌زمان: REST، gRPC و GraphQL](06-synchronous-communication-rest-grpc-graphql.md): تفاوت Sync و Async و Correlation ID.
- آشنایی پایه با Queue و Publish/Subscribe (انتشار/اشتراک).

---

## چرا Async در Microservices

### مدل ذهنی

در Async، Producer (تولیدکننده) پیام را می‌فرستد و منتظر پاسخ فوری Consumer (مصرف‌کننده) نمی‌ماند (یا فقط Acknowledgement (تأیید دریافت) می‌گیرد). Consumer در زمان مناسب خود پردازش می‌کند.

```mermaid
sequenceDiagram
 participant O as Order Service
 participant B as Message Broker
 participant N as Notification Service
 participant A as Analytics Service
 O->>B: Publish OrderCreated
 B->>N: Deliver event
 B->>A: Deliver event
 N-->>B: ACK
 A-->>B: ACK
 Note over O: Order Service ادامه می‌دهد بدون انتظار N و A
```

### مزایا

- **Decoupling (جداسازی)**: Producer به Availability Consumer وابسته نیست.
- **Buffering (بافر)**: Broker Peak Traffic را جذب می‌کند.
- **Fan-Out**: یک Event، چند Consumer.
- **Resilience**: Retry و DLQ (Dead Letter Queue) در لایه Broker.

### معایب

- **Complexity (پیچیدگی)**: Debug، Trace و Reasoning (استدلال) سخت‌تر.
- **Eventual Consistency (سازگاری نهایی)**: کاربر ممکن است تأخیر ببیند.
- **Duplicate (تکراری)** و **Ordering (ترتیب)** چالش‌های طراحی هستند.

---

## Command، Event و Message

### Message (پیام)

**Message** واژهٔ عمومی برای واحد دادهٔ منتقل‌شده در Broker است. ساختار معمول:

```json
{
  "messageId": "msg-8f2a1b3c-4d5e-6f7a-8b9c-0d1e2f3a4b5c",
  "type": "OrderCreated",
  "timestamp": "2026-08-02T14:30:00Z",
  "correlationId": "7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f",
  "payload": {
    "orderId": "ord-98765",
    "customerId": "cust-42",
    "totalAmount": 450000
  },
  "metadata": {
    "source": "order-service",
    "schemaVersion": "1.0"
  }
}
```

### Command (فرمان)

**Command** درخواست انجام کار است؛ معمولاً یک Consumer مشخص هدف دارد.

| ویژگی | Command |
|-------|---------|
| قصد | «این کار را انجام بده» |
| مخاطب | یک سرویس/Queue مشخص |
| مثال | `ReserveInventory`, `ProcessPayment` |
| نام | فعل امری: `CreateInvoice` |

```json
{
  "commandType": "ReserveInventory",
  "orderId": "ord-98765",
  "items": [{"sku": "SKU-1001", "quantity": 2}]
}
```

Queue Point-to-Point (نقطه‌به‌نقطه) برای Command رایج است: فقط یک Worker (کارگر) پیام را Consumption (مصرف) می‌کند.

### Event (رویداد)

**Event** واقعیتی است که **رخ داده**؛ نام گذشته‌نما.

| ویژگی | Event |
|-------|-------|
| قصد | «این اتفاق افتاد» |
| مخاطب | صفر، یک یا چند Subscriber (مشترک) |
| مثال | `OrderCreated`, `PaymentCompleted` |
| نام | گذشته: `OrderCreated` نه `CreateOrder` |

```json
{
  "eventType": "OrderCreated",
  "orderId": "ord-98765",
  "occurredAt": "2026-08-02T14:30:00Z"
}
```

Publish/Subscribe برای Event: چند سرویس مستقل Subscribe می‌کنند.

### مقایسه

| | Command | Event |
|---|---------|-------|
| جهت Coupling | قوی‌تر (فرستنده می‌داند گیرنده کیست) | ضعیف‌تر |
| تعداد Consumer | معمولاً 1 | 0..N |
| شکست Consumer | معمولاً باید Retry/Error | سایر Subscriber مستقل |
| نام‌گذاری | فعل امری | گذشته |

> **Event Notification vs Event-Carried State Transfer:** Event می‌تواند فقط `orderId` بدهد (Notification) یا کل State (وضعیت) لازم را حمل کند (State Transfer). Notification Coupling بیشتری به Query Sync ایجاد می‌کند.

---

## نقش Message Broker

**Message Broker** واسطه‌ای است که پیام را از Producer دریافت، Persist (پایدار) یا Buffer می‌کند و به Consumer تحویل می‌دهد.

### اجزای اصلی

| مفهوم | توضیح |
|-------|-------|
| **Producer/Publisher** | فرستنده |
| **Consumer/Subscriber** | گیرنده |
| **Topic** | کانال Publish/Subscribe (Kafka، SNS) |
| **Queue** | کانال Point-to-Point (RabbitMQ Queue، SQS) |
| **Partition** | زیرمجموعه Topic برای Scale افقی (Kafka) |
| **Offset** | موقعیت Consumer در Stream (جریان) |
| **Exchange** | مسیریاب پیام در RabbitMQ (direct، fanout، topic) |
| **Binding** | قانون Exchange → Queue |

```mermaid
flowchart TB
 subgraph broker [Message Broker]
   T[Topic: order-events]
   P1[Partition 0]
   P2[Partition 1]
   Q[Queue: reserve-inventory]
 end
 OS[Order Service] -->|Publish| T
 T --> P1
 T --> P2
 P1 --> NS[Notification Service]
 P2 --> AS[Analytics Service]
 OS -->|Send Command| Q
 Q --> IS[Inventory Worker]
```

### Broker چه کار می‌کند

1. **Persistence**: پیام روی Disk (بسته به تنظیم) تا Consumer بخواند.
2. **Routing (مسیریابی)**: Topic/Exchange/Key.
3. **Load Balancing**: Consumer Group اعضا Partition/Queue را Share می‌کنند.
4. **Retry & DLQ**: پیام شکست‌خورده را جدا می‌کند.
5. **Backpressure (فشار معکوس)**: Consumer کند → Queue رشد می‌کند (مانیتور کنید).

### Broker چه کار نمی‌کند

- Business Logic (منطق کسب‌وکار) را اجرا نمی‌کند.
- Transaction توزیع‌شده ACID بین DB و پیام را به‌تنهایی تضمین نمی‌کند (Outbox لازم است).
- Exactly-Once End-to-End را جادویی نمی‌سازد.

---

## تضمین‌های تحویل

### At-Most-Once (حداکثر یک‌بار)

پیام **ممکن است گم شود** ولی **دوبار تحویل نمی‌شود**.

- Fire-and-Forget: بدون ACK.
- مناسب: Telemetry (تله‌متری) غیرحیاتی، Metric از دست رفته.

### At-Least-Once (حداقل یک‌بار)

پیام **حداقل یک‌بار** تحویل می‌شود؛ **ممکن است Duplicate** باشد.

- ACK پس از پردازش موفق (یا پس از Persist در Broker).
- **پیش‌فرض صنعت** و واقع‌بینانه‌ترین انتخاب.
- **الزام:** Consumer **Idempotent** باشد.

```python
# Idempotent consumer — مفهومی
def handle_order_created(event):
    if already_processed(event["messageId"]):
        return  # duplicate — safe ignore
    send_welcome_email(event["customerId"])
    mark_processed(event["messageId"])
```

### Exactly-Once (دقیقاً یک‌بار)

در سیستم توزیع‌شده **Exactly-Once End-to-End** بسیار گران و پیچیده است.

- Kafka «Exactly-Once Semantics» در محدوده Producer + Broker + Consumer Transaction دارد؛ نه کل Workflow.
- در عمل: **At-Least-Once + Idempotency Key + Dedup (حذف تکرار)**.

| سطح | واقعیت |
|-----|--------|
| Broker → Consumer | At-Least-Once معمول |
| DB Write + Publish | بدون Outbox: Dual Write Problem |
| کل Saga | Compensation + Idempotency |

### Acknowledgement (ACK) و Commit

```mermaid
sequenceDiagram
 participant C as Consumer
 participant B as Broker
 participant DB as Database
 B->>C: Deliver message
 C->>DB: Process + store idempotency key
 DB-->>C: OK
 C->>B: ACK (commit offset)
 Note over C,B: اگر crash قبل از ACK: redelivery
 Note over C,B: اگر crash بعد از DB و قبل از ACK: duplicate
```

**قاعده:** ACK **بعد از** Side Effect موفق (یا در همان Transaction با Inbox — فصل ۹).

---

## Consumer Group و Ordering

### Consumer Group

**Consumer Group** مجموعه Consumerهایی است که با هم یک Topic/Queue را Share می‌کنند؛ هر Partition/پیام به **یک** عضو Group تحویل می‌شود.

```text
Topic: order-events (3 partitions)
Consumer Group: notification-workers (3 instances)
  Instance A → Partition 0
  Instance B → Partition 1
  Instance C → Partition 2
```

- Scale: افزودن Instance تا تعداد Partition.
- Rebalance (توازن مجدد): با Join/Leave Instance، Partition جابه‌جا می‌شود.

### Ordering (ترتیب)

**Ordering فقط در یک Partition/Queue تضمین می‌شود** (در اکثر Brokerها).

| نیاز | طراحی |
|------|-------|
| ترتیب Eventهای یک Order | Partition Key = `orderId` |
| ترتیب Global | یک Partition (Scale محدود) |
| ترتیب بین Entityها | معمولاً لازم نیست؛ طراحی Saga |

```json
{
  "key": "ord-98765",
  "value": {"eventType": "OrderCreated", ...}
}
```

همه Eventهای `ord-98765` به یک Partition → ترتیب حفظ.

### Parallelism vs Ordering Trade-off

```text
Partitions = 12 → حداکثر 12 Consumer موازی در یک Group
Partition Key = customerId → ترتیب per customer
```

---

## Poison Message و Dead Letter Queue

### Poison Message (پیام سمی)

پیامی که **همیشه** شکست می‌خورد: Schema (طرح) نامعتبر، Bug Consumer، دادهٔ غیرقابل‌ترمیم.

بدون DLQ:

- Retry بی‌نهایت → Queue Block.
- یک پیام بد کل Pipeline (خط لوله) را متوقف می‌کند.

### Dead Letter Queue (DLQ)

```mermaid
flowchart LR
 MainQ[Main Queue] --> C[Consumer]
 C -->|Success| ACK[ACK]
 C -->|Fail after N retries| DLQ[Dead Letter Queue]
 DLQ --> Ops[Ops / Manual Fix / Replay]
```

پیکربندی نمونه (مفهومی):

```yaml
consumer:
  max-retries: 5
  retry-backoff: exponential
  dead-letter:
    topic: order-events.dlq
    include-headers: true
    include-stack-trace: false  # در Production log نکنید
```

### عملیات DLQ

1. **Alert (هشدار)**: DLQ depth > 0.
2. **Inspect (بازبینی)**: Payload، Header، Correlation ID.
3. **Fix**: Bug را Patch کنید یا داده را اصلاح.
4. **Replay (بازپخش)**: پیام را به Main Topic برگردانید (با Idempotency).
5. **Skip (رد)**: اگر غیرقابل‌ترمیم و غیرحیاتی.

### Retry Policy

| Retry | مناسب |
|-------|-------|
| Fixed Delay | خطای گذرای کوتاه |
| Exponential Backoff | Overload موقت |
| No Retry + DLQ | Poison واضح (Schema error) |

---

## Transactional Outbox (پیش‌نمایش)

### Dual Write Problem (مشکل نوشتن دوتایی)

```text
1. DB Transaction: INSERT order
2. Publish: OrderCreated to Broker
```

اگر (1) موفق و (2) شکست → DB دارد، Event ندارد.
اگر (2) موفق و (1) Rollback → Event دارد، DB ندارد.

### Outbox Pattern

در **همان Transaction DB**، ردیف Outbox هم Insert شود؛ Worker جدا Outbox را می‌خواند و Publish می‌کند.

```sql
BEGIN;
INSERT INTO orders (id, customer_id, status) VALUES ('ord-98765', 'cust-42', 'CREATED');
INSERT INTO outbox (id, aggregate_type, aggregate_id, event_type, payload)
  VALUES ('out-1', 'Order', 'ord-98765', 'OrderCreated', '{"orderId":"ord-98765",...}');
COMMIT;
```

```mermaid
sequenceDiagram
 participant OS as Order Service
 participant DB as Database
 participant OW as Outbox Worker
 participant B as Broker
 OS->>DB: BEGIN — order + outbox
 DB-->>OS: COMMIT
 OW->>DB: Poll outbox (unpublished)
 OW->>B: Publish OrderCreated
 OW->>DB: Mark outbox published
```

جزئیات Inbox، Idempotency و Saga در [فصل ۰۹](09-data-per-service-consistency-and-saga.md).

---

## Choreography vs Orchestration (پیش‌نمایش)

### Saga (ساگا)

**Saga** تراکنش توزیع‌شده را به چند Step محلی با **Compensation (جبران)** تقسیم می‌کند. Async Messaging پایهٔ رایج آن است.

### Choreography (رقص‌آرایی)

هر سرویس Event گوش می‌دهد و Event بعدی Publish می‌کند؛ **بدون Coordinator (هماهنگ‌کننده) مرکزی**.

```mermaid
sequenceDiagram
 participant O as Order
 participant I as Inventory
 participant P as Payment
 participant B as Broker
 O->>B: OrderCreated
 B->>I: OrderCreated
 I->>B: InventoryReserved
 B->>P: InventoryReserved
 P->>B: PaymentCompleted
 B->>O: PaymentCompleted
```

| مزیت | معایب |
|------|-------|
| Coupling گسیخته | Debug سخت |
| بدون SPOF (نقطهٔ شکست واحد) مرکزی | Flow ضمنی در کد |
| Scale مستقل | تغییر Workflow دشوار |

### Orchestration (ارکستراسیون)

**Orchestrator** مرکزی Stepها را صدا می‌زند (Command) و State Workflow را نگه می‌دارد.

```mermaid
sequenceDiagram
 participant Orch as Order Saga Orchestrator
 participant O as Order
 participant I as Inventory
 participant P as Payment
 Orch->>O: CreateOrder
 O-->>Orch: OK
 Orch->>I: ReserveInventory
 I-->>Orch: OK
 Orch->>P: ProcessPayment
 P-->>Orch: Failed
 Orch->>I: ReleaseInventory (compensate)
```

| مزیت | معایب |
|------|-------|
| Flow صریح و قابل مشاهده | Orchestrator SPOF/ Bottleneck |
| Debug و Version Workflow | Coupling به Orchestrator |
| مناسب Workflow پیچیده | نیاز به State Store |

انتخاب: Workflow ساده و Event-Centric → Choreography؛ Workflow پیچیده با Branch/Timeout → Orchestration.

---

## Kafka vs RabbitMQ: عوامل تصمیم

این بخش **راهنمای تصمیم** است، نه Manual کامل محصول.

### Kafka (خلاصهٔ مدل)

- **Log-based Stream**: پیام Append-Only با Retention (نگهداری) زمانی/حجمی.
- Topic + Partition + Offset.
- Consumer Group با Offset Commit.
- Throughput بسیار بالا؛ Replay (بازپخش) تاریخی.

### RabbitMQ (خلاصهٔ مدل)

- **Message Queue کلاسیک**: Queue، Exchange، Binding.
- ACK per message؛ Queue پس از ACK خالی می‌شود (معمولاً).
- Routing انعطاف‌پذیر (direct، topic exchange).
- Latency پایین برای Task Queue.

### ماتریس تصمیم

| عامل | Kafka | RabbitMQ |
|------|-------|----------|
| Event Stream با Retention طولانی | ✓✓ | محدود |
| Replay از گذشته | ✓✓ | معمولاً نه |
| Task Queue / Command | ✓ | ✓✓ |
| Routing پیچیده | محدودتر | ✓✓ |
| Throughput بسیار بالا | ✓✓ | ✓ |
| تیم کوچک، Setup ساده | سنگین‌تر | ✓ |
| Ordering per Key | ✓ (Partition) | ✓ (Single Queue) |
| Ops و Expertise | نیاز بیشتر | متوسط |

### سناریوهای انتخاب

| Use Case | پیشنهاد |
|----------|---------|
| Event Sourcing Light، Analytics Stream | Kafka |
| Email/SMS Worker Pool | RabbitMQ |
| Audit Log با Replay | Kafka |
| RPC-over-Queue (Request-Reply) | RabbitMQ |
| چند Consumer مستقل روی History | Kafka |
| Dead Letter و Priority Queue | RabbitMQ |

> **Hybrid (ترکیبی):** بسیاری از سازمان‌ها Kafka برای Event Stream و RabbitMQ/SQS برای Task استفاده می‌کنند. یک Broker برای همه چیز الزامی نیست.

### Cloud Managed (مدیریت‌شده)

AWS: MSK (Kafka)، SQS/SNS، Amazon MQ (RabbitMQ).
Azure: Event Hubs (Kafka-compatible)، Service Bus.
GCP: Pub/Sub.

Trade-off: Ops کمتر، Vendor Lock-in (قفل فروشنده)، هزینه.

---

## سناریوی عملی: سفارش ثبت شد

### Event Schema

```json
{
  "specversion": "1.0",
  "type": "com.example.order.created.v1",
  "source": "/order-service",
  "id": "evt-001",
  "time": "2026-08-02T14:30:00Z",
  "datacontenttype": "application/json",
  "correlationid": "7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f",
  "data": {
    "orderId": "ord-98765",
    "customerId": "cust-42",
    "items": [{"sku": "SKU-1001", "quantity": 2}],
    "totalAmount": 450000
  }
}
```

CloudEvents (استاندارد) فیلدهای Metadata یکسان می‌دهد.

### Subscriberها

| سرویس | واکنش | Sync/JAsync |
|-------|-------|-------------|
| Notification | Email/SMS | Async |
| Analytics | Insert ClickHouse | Async |
| Inventory (Read Model) | Update projection | Async |
| Fraud Detection | Score | Async |

### Topic Design

```text
Topic: order.events.v1
  Partition Key: orderId
  Retention: 7 days
  Consumers:
    - notification-service (group: notif-v1)
    - analytics-service (group: analytics-v1)
    - inventory-projector (group: inv-proj-v1)
DLQ: order.events.v1.dlq
```

### Monitoring

| Metric | Alarm |
|--------|-------|
| Consumer Lag (تأخیر) | Lag > 1000 for 5m |
| DLQ Depth | > 0 |
| Publish Rate vs Consume Rate | Consume < Publish sustained |
| Retry Count | Spike |

---

## اشتباهات رایج

### ۱. Event به‌جای Command و برعکس

«InventoryReserved» Event است؛ «ReserveInventory» Command. مخلوط کردن باعث Subscriber ناخواسته می‌شود.

### ۲. فرض Exactly-Once بدون Idempotency

Duplicate Email، Double Charge، Double Ship.

### ۳. ACK قبل از پردازش

Crash → پیام گم. ACK **بعد از** Side Effect.

### ۴. Partition Key اشتباه

`orderId` vs `customerId`: ترتیب اشتباه = Bug ظریف.

### ۵. بدون DLQ

Poison Message کل Queue را می‌خواباند.

### ۶. Event بزرگ (Fat Event) بدون نیاز

Payload 5MB در Broker → Cost و Latency. Reference + Query یا State Transfer آگاهانه.

### ۷. استفاده از Broker به‌عنوان Database

Query روی Topic جای DB نیست؛ Event Stream ≠ Source of Truth (مگر Event Sourcing کامل).

### ۸. Ignore Consumer Lag

Lag رو به رشد = Incident در راه.

### ۹. Dual Write بدون Outbox

ناهماهنگی DB و Event.

### ۱۰. Kafka برای همه Task Queueهای کوچک

Overhead Ops بی‌دلیل.

---

## تمرین‌ها

### تمرین ۱ — Command یا Event

برای هر مورد نوع پیام و نام مناسب بنویسید:

1. «موجودی رزرو شد»
2. «لطفاً موجودی را رزرو کن»
3. «کاربر ثبت‌نام کرد»
4. «فاکتور را صادر کن»

### تمرین ۲ — Idempotent Consumer

Pseudo-code Consumer برای `PaymentCompleted` بنویسید که Duplicate را Handle کند.

### تمرین ۳ — Partition Key

Eventهای `OrderCreated`, `OrderPaid`, `OrderShipped` برای یک Order. Partition Key چیست؟ چرا؟

### تمرین ۴ — Kafka vs RabbitMQ

سه Use Case در سازمان خود (واقعی یا فرضی) لیست کنید و Broker انتخاب کنید.

### تمرین ۵ — DLQ Playbook

Runbook (دستورالعمل عملیات) برای وقتی DLQ depth از 10 عبور کرد بنویسید.

### تمرین ۶ — Choreography Diagram

Saga ثبت سفارش با Choreography: Eventها و Subscriberها را در Sequence Diagram بکشید.

---

## جمع‌بندی

**Asynchronous Messaging** Decoupling، Buffering و Fan-Out را ممکن می‌کند؛ هزینهٔ Eventual Consistency، Duplicate و پیچیدگی Debug را دارد. **Command** «کار کن»؛ **Event** «اتفاق افتاد». Broker Persist، Route و Load Balance می‌کند؛ **At-Least-Once + Idempotency** واقع‌بینانه‌تر از توهم Exactly-Once سراسری است.

**Consumer Group** Scale می‌دهد؛ **Ordering** فقط در Partition. **Poison Message** به **DLQ** می‌رود. **Outbox** Dual Write را حل می‌کند. **Choreography** vs **Orchestration** Trade-off Coupling و Observability است. **Kafka** برای Stream و Replay؛ **RabbitMQ** برای Task و Routing — یا ترکیب هر دو.

## خروجی پایان فصل

پس از این فصل باید بتوانید:

- Command، Event و Message را تفکیک و Schema طراحی کنید.
- At-Least-Once و Idempotency را در Consumer پیاده کنید.
- Topic، Partition Key و Consumer Group را برای Ordering و Scale طراحی کنید.
- DLQ و Retry Policy تعریف کنید.
- Outbox و Saga را در سطح مفهومی توضیح دهید.
- بین Kafka و RabbitMQ با عوامل تصمیم انتخاب کنید.

---

**قبلی:** [فصل ۰۶ — ارتباط هم‌زمان: REST، gRPC و GraphQL](06-synchronous-communication-rest-grpc-graphql.md)

**بعدی:** [فصل ۰۸ — قرارداد API، Versioning و API Gateway](08-api-contracts-versioning-and-gateway.md)
