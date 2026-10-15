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

# ۰۹ — دادهٔ هر سرویس، Consistency و Saga

یکی از سخت‌ترین تصمیم‌ها در **Microservices (ریزسرویس‌ها)** مالکیت **Data (داده)** است. این فصل **Database per Service (پایگاه‌داده برای هر سرویس)** را با Anti-Pattern **Shared Database (پایگاه‌دادهٔ مشترک)** مقایسه می‌کند؛ **Dual Write Problem (مشکل نوشتن دوتایی)** را توضیح می‌دهد؛ **Transactional Outbox (صندوق خروجی تراکنشی)**، **Inbox (صندوق ورودی)** و **Idempotency Key (کلید یک‌بار‌اجرایی)** را آموزش می‌دهد؛ **Saga** با مثال E-Commerce (تجارت الکترونیک) در **Choreography (رقص‌آرایی)** و **Orchestration (ارکستراسیون)** را طراحی می‌کند؛ و **CAP Theorem**، **BASE** و **Read Model (مدل خواندن)** را برای Practitioner (عمل‌گر) روشن می‌سازد.

## فهرست مطالب

1. [Database per Service](#database-per-service)
2. [Anti-Pattern: Shared Database](#anti-pattern-shared-database)
3. [Dual Write Problem](#dual-write-problem)
4. [Transactional Outbox](#transactional-outbox)
5. [Inbox و Idempotency Key](#inbox-و-idempotency-key)
6. [Saga: مفهوم و Compensation](#saga-مفهوم-و-compensation)
7. [مثال E-Commerce: Choreography](#مثال-e-commerce-choreography)
8. [مثال E-Commerce: Orchestration](#مثال-e-commerce-orchestration)
9. [CAP و BASE برای عمل‌گرها](#cap-و-base-برای-عمل‌گرها)
10. [Read Model و CQRS (پیش‌نمایش)](#read-model-و-cqrs-پیش‌نمایش)
11. [اشتباهات رایج](#اشتباهات-رایج)
12. [تمرین‌ها](#تمرین‌ها)
13. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

پس از مطالعهٔ این فصل باید بتوانید:

- Database per Service را توجیه و Shared DB را رد کنید.
- Dual Write را تشخیص و با Outbox/Inbox حل کنید.
- Saga با Compensation برای تراکنش توزیع‌شده طراحی کنید.
- Choreography vs Orchestration را برای Workflow انتخاب کنید.
- CAP/BASE را در تصمیم Consistency به‌کار ببرید.
- Read Model برای Query Cross-Service طراحی کنید.

## پیش‌نیاز

- [فصل ۰۸ — قرارداد API، Versioning و API Gateway](08-api-contracts-versioning-and-gateway.md)
- [فصل ۰۷ — پیام‌رسانی ناهم‌زمان](07-asynchronous-messaging-events-and-brokers.md): Event، Outbox preview، At-Least-Once.

---

## Database per Service

**Database per Service** یعنی هر **Service (سرویس)** مالک **Database (پایگاه‌داده)** یا Schema (طرح) خودش است و سرویس دیگر **دسترسی مستقیم** (JOIN، Query مستقیم) ندارد.

```mermaid
flowchart LR
 subgraph order_ctx [Order Service]
   OS[Order API]
   ODB[(Order DB)]
   OS --> ODB
 end
 subgraph inv_ctx [Inventory Service]
   IS[Inventory API]
   IDB[(Inventory DB)]
   IS --> IDB
 end
 subgraph pay_ctx [Payment Service]
   PS[Payment API]
   PDB[(Payment DB)]
   PS --> PDB
 end
 OS -->|API/Event| IS
 OS -->|API/Event| PS
```

### اصول

1. **Encapsulation (کپسوله‌سازی)**: داده فقط از API/Event سرویس در دسترس است.
2. **Independent Deploy**: تغییر Schema سرویس A به B وابسته نیست.
3. **Technology Diversity (تنوع فناوری)**: Order → PostgreSQL؛ Analytics → ClickHouse.
4. **Failure Isolation (جداسازی خرابی)**: DB یک سرویس Down ≠ کل سیستم Down.

### پیاده‌سازی‌های رایج

| سطح | توضیح |
|-----|-------|
| DB فیزیکی جدا | PostgreSQL جدا per service |
| Schema جدا در یک Instance | ارزان‌تر؛ ایزolation ضعیف‌تر |
| Collection جدا (NoSQL) | MongoDB per service |

---

## Anti-Pattern: Shared Database

**Shared Database** وقتی چند سرویس به **همان جداول** Read/Write مستقیم دارند.

```text
Order Service  ──┐
Inventory Service ├──► shared_ecommerce_db.orders, inventory, payments
Payment Service ──┘
```

### چرا خطرناک است

| مشکل | توضیح |
|------|-------|
| Coupling Schema | تغییر ستون = هماهنگی همه تیم‌ها |
| Distributed Monolith | Deploy مستقل وهم |
| مرز Domain محو | JOIN بین Context |
| Lock Contention (رقابت قفل) | Performance |
| امنیت | سرویس A به دادهٔ B دسترسی دارد |

### «اما JOIN راحت‌تر است»

در Monolith JOIN ارزان است. در Microservices:

- **Query:** API Composition، Read Model، Materialized View (فصل ۱۶).
- **Consistency:** Saga + Eventual Consistency.
- **هزینه:** پیچیدگی شبکه به‌جای JOIN SQL.

---

## Dual Write Problem

**Dual Write** یعنی دو Side Effect جدا بدون Transaction واحد:

```text
1. UPDATE inventory SET qty = qty - 2
2. PUBLISH InventoryReserved event
```

| ترتیب | شکست بعد از | نتیجه |
|-------|-------------|-------|
| DB سپس Publish | DB OK, Publish Fail | Event گم — Consumer بی‌خبر |
| Publish سپس DB | Publish OK, DB Fail | Event اضافه — State اشتباه |

```mermaid
sequenceDiagram
 participant S as Service
 participant DB as Database
 participant B as Broker
 S->>DB: Commit business data
 S->>B: Publish event
 Note over S,B: Crash between steps = inconsistency
```

**راه‌حل‌ها:**

1. **Transactional Outbox** (ترجیحی)
2. **Change Data Capture (CDC)** از DB Log
3. **Inbox** در Consumer + Idempotency
4. **Saga** با Compensation (نه ACID سراسری)

---

## Transactional Outbox

Outbox جدولی در **همان DB** سرویس است که Event در **همان Transaction** Business Data Insert/Update می‌شود.

### Schema نمونه

```sql
CREATE TABLE orders (
  id UUID PRIMARY KEY,
  customer_id UUID NOT NULL,
  status VARCHAR(32) NOT NULL,
  total_amount BIGINT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE outbox (
  id UUID PRIMARY KEY,
  aggregate_type VARCHAR(64) NOT NULL,
  aggregate_id UUID NOT NULL,
  event_type VARCHAR(128) NOT NULL,
  payload JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  published_at TIMESTAMPTZ NULL,
  UNIQUE (id)
);

CREATE INDEX idx_outbox_unpublished ON outbox (created_at)
  WHERE published_at IS NULL;
```

### Service Code (مفهومی)

```python
def create_order(order_data):
    with db.transaction():
        order_id = uuid4()
        db.execute(
            "INSERT INTO orders (id, customer_id, status, total_amount) VALUES (%s, %s, %s, %s)",
            (order_id, order_data.customer_id, "CREATED", order_data.total)
        )
        db.execute(
            "INSERT INTO outbox (id, aggregate_type, aggregate_id, event_type, payload) VALUES (%s, %s, %s, %s, %s)",
            (
                uuid4(), "Order", order_id, "OrderCreated",
                json.dumps({"orderId": str(order_id), "customerId": str(order_data.customer_id)})
            )
        )
    return order_id
```

### Outbox Worker

```mermaid
sequenceDiagram
 participant W as Outbox Worker
 participant DB as Database
 participant B as Broker
 loop Poll every 1s
   W->>DB: SELECT unpublished FROM outbox LIMIT 100
   DB-->>W: rows
   W->>B: Publish each event
   B-->>W: ACK
   W->>DB: UPDATE outbox SET published_at = NOW()
 end
```

### Relay Pattern

| Relay | توضیح |
|-------|-------|
| Polling Worker | ساده؛ کمی Latency |
| CDC (Debezium) | Read WAL؛ Real-time |
| Transaction Log Tailing | وابسته به DB |

**At-Least-Once Publish:** Worker ممکن است دوبار Publish کند → Consumer Idempotent.

---

## Inbox و Idempotency Key

### Inbox Pattern

Consumer Event را در **Inbox Table** همان DB با Business Logic در **یک Transaction** پردازش می‌کند.

```sql
CREATE TABLE inbox (
  message_id UUID PRIMARY KEY,
  received_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  processed_at TIMESTAMPTZ NULL
);

-- در Transaction:
INSERT INTO inbox (message_id) VALUES ('msg-8f2a...');
-- اگر duplicate → PK violation → skip
UPDATE inventory SET qty = qty - 2 WHERE sku = 'SKU-1001';
UPDATE inbox SET processed_at = NOW() WHERE message_id = 'msg-8f2a...';
```

### Idempotency Key

برای API (Sync) و Event (Async):

```http
POST /payments HTTP/1.1
Idempotency-Key: pay-ord-98765-attempt-1
```

```sql
CREATE TABLE idempotency_keys (
  key VARCHAR(128) PRIMARY KEY,
  response_status INT,
  response_body JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

```python
def process_payment(idempotency_key, payload):
    existing = db.get_idempotency(idempotency_key)
    if existing:
        return existing.response  # replay same response
    result = charge_gateway(payload)
    db.save_idempotency(idempotency_key, result)
    return result
```

| محل | Key |
|-----|-----|
| HTTP POST | Header Idempotency-Key |
| Event | messageId / eventId |
| Saga Step | sagaId + stepName |

---

## Saga: مفهوم و Compensation

**Saga** تراکنش توزیع‌شده را به **Local Transaction (تراکنش محلی)**‌های متوالی تقسیم می‌کند. هر Step موفق Commit می‌شود. در شکست، **Compensation (جبران)** Stepهای قبلی را Undo منطقی می‌کند.

> Saga ACID سراسری نیست؛ **Eventual Consistency** با قوانین کسب‌وکار.

### Step و Compensation

| Step | Action | Compensation |
|------|--------|--------------|
| 1 | Create Order (PENDING) | Cancel Order |
| 2 | Reserve Inventory | Release Inventory |
| 3 | Process Payment | Refund Payment |
| 4 | Confirm Order (PAID) | — |

Compensation **Semantic Undo** است، نه Rollback فیزیکی:

- «Release Inventory» نه DELETE از Log
- «Refund» نه حذف رکورد Payment

```mermaid
stateDiagram-v2
 [*] --> OrderCreated
 OrderCreated --> InventoryReserved: reserve OK
 InventoryReserved --> PaymentCompleted: pay OK
 PaymentCompleted --> OrderConfirmed: confirm
 InventoryReserved --> Compensating: pay fail
 Compensating --> InventoryReleased: release
 InventoryReleased --> OrderCancelled: cancel
 OrderCancelled --> [*]
 OrderConfirmed --> [*]
```

---

## مثال E-Commerce: Choreography

**Choreography:** بدون Orchestrator مرکزی؛ Eventها جریان را جلو می‌برند.

```mermaid
sequenceDiagram
 participant C as Customer
 participant O as Order Service
 participant I as Inventory Service
 participant P as Payment Service
 participant B as Broker
 C->>O: POST /orders
 O->>O: DB: create order PENDING
 O->>B: OrderCreated
 B->>I: OrderCreated
 I->>I: DB: reserve stock
 I->>B: InventoryReserved
 B->>P: InventoryReserved
 P->>P: DB: charge card
 alt payment OK
   P->>B: PaymentCompleted
   B->>O: PaymentCompleted
   O->>O: DB: status PAID
 else payment fail
   P->>B: PaymentFailed
   B->>I: PaymentFailed
   I->>I: DB: release stock
   B->>O: PaymentFailed
   O->>O: DB: status CANCELLED
 end
```

### Event Definitions

```json
{"eventType": "OrderCreated", "orderId": "ord-1", "items": [{"sku": "A", "qty": 2}]}
{"eventType": "InventoryReserved", "orderId": "ord-1", "reservationId": "res-9"}
{"eventType": "PaymentCompleted", "orderId": "ord-1", "paymentId": "pay-3"}
{"eventType": "PaymentFailed", "orderId": "ord-1", "reason": "INSUFFICIENT_FUNDS"}
```

### مزایا و معایب Choreography

| مزیت | معایب |
|------|-------|
| سرویس‌ها مستقل | Flow پراکنده در کد |
| بدون SPOF Orchestrator | Debug «Order گیر کرده کجا؟» سخت |
| Scale طبیعی | Cyclic Dependency (وابستگی حلقوی) Event |

---

## مثال E-Commerce: Orchestration

**Orchestrator** State Machine (ماشین حالت) Saga را نگه می‌دارد.

```mermaid
sequenceDiagram
 participant Orch as Order Saga Orchestrator
 participant O as Order Service
 participant I as Inventory Service
 participant P as Payment Service
 Orch->>O: Command CreateOrder
 O-->>Orch: OrderCreated
 Orch->>I: Command ReserveInventory
 I-->>Orch: InventoryReserved
 Orch->>P: Command ProcessPayment
 P-->>Orch: PaymentFailed
 Orch->>I: Command ReleaseInventory
 I-->>Orch: InventoryReleased
 Orch->>O: Command CancelOrder
 O-->>Orch: OrderCancelled
```

### Saga State Store

```sql
CREATE TABLE saga_instances (
  saga_id UUID PRIMARY KEY,
  saga_type VARCHAR(64) NOT NULL,
  current_step VARCHAR(64) NOT NULL,
  status VARCHAR(32) NOT NULL,
  payload JSONB NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);
```

```json
{
  "sagaId": "saga-001",
  "sagaType": "PlaceOrder",
  "currentStep": "AWAIT_PAYMENT",
  "status": "RUNNING",
  "payload": {
    "orderId": "ord-1",
    "reservationId": "res-9"
  }
}
```

### Orchestration Implementation

- **Custom Service** + State Table
- **Temporal / Camunda / AWS Step Functions**
- Command Sync (HTTP/gRPC) یا Async (Queue)

| معیار | Choreography | Orchestration |
|-------|--------------|---------------|
| Workflow ساده | ✓ | Overkill |
| Branch/Timeout/Retry پیچیده | سخت | ✓ |
| Observability | ضعیف‌تر | ✓ |
| Coupling | گسیخته | به Orchestrator |

---

## CAP و BASE برای عمل‌گرها

### CAP Theorem (خلاصهٔ عملی)

در **Partition (پارتیشن شبکه)**، سیستم توزیع‌شده باید بین **Consistency (سازگاری)** و **Availability (دسترس‌پذیری)** Trade-off کند (Partition Tolerance (تحمل پارتیشن) در شبکه واقعی اجتناب‌ناپذیر است).

```text
Network Partition رخ می‌دهد:
  CP: ممکن است برخی درخواست‌ها Reject شوند ولی داده سازگار
  AP: ممکن است پاسخ قدیمی/متناقض بدهد ولی سرویس Up
```

**برای Microservices:**

- هر سرویس **Local ACID** دارد.
- **Cross-Service** معمولاً **Eventual Consistency**.
- انتخاب CP vs AP per Use Case:

| Use Case | تمایل |
|----------|-------|
| پرداخت | CP — خطای Consistency گران |
| تعداد بازدید محصول | AP — تأخیر OK |
| موجودی انبار | CP یا Strong per SKU با Lock |

### BASE

**BASE** (Basically Available, Soft state, Eventually consistent) فلسفهٔ عملی NoSQL/Microservices:

- **Basically Available:** سیستم در Partition کار می‌کند (شاید با پاسخ تضعیف‌شده).
- **Soft State:** State بدون Sync فوری ممکن است تغییر کند.
- **Eventually Consistent:** در نهایت همگرا می‌شود.

### UX برای Eventual Consistency

کاربر باید بداند:

```json
{
  "orderId": "ord-98765",
  "status": "PROCESSING",
  "message": "پرداخت در حال تأیید است؛ تا ۲ دقیقه Refresh کنید"
}
```

Polling، WebSocket یا Push Notification برای به‌روزرسانی.

---

## Read Model و CQRS (پیش‌نمایش)

### مشکل Query Cross-Service

«لیست سفارشات با نام محصول و نام مشتری» — سه سرویس.

**Anti-Pattern:** JOIN در Shared DB یا 100 Sync Call.

### Read Model

**Read Model (Projection / مدل خواندن):** دادهٔ Query-Optimized (بهینه برای پرس‌وجو) که از Eventها ساخته می‌شود.

```mermaid
flowchart LR
 O[Order Service] -->|OrderCreated| B[Broker]
 B --> P[Order Read Projector]
 P --> RDB[(Order Read DB)]
 B --> Q[Query API]
 Q --> RDB
 Client --> Q
```

```sql
-- Read Model denormalized
CREATE TABLE order_read_view (
  order_id UUID PRIMARY KEY,
  customer_name VARCHAR(256),
  product_summary TEXT,
  status VARCHAR(32),
  total_amount BIGINT,
  updated_at TIMESTAMPTZ
);
```

Projector:

```python
def on_order_created(event):
    customer = cache.get_customer(event["customerId"])  # or from CustomerCreated cache
    products = [cache.get_product(i["sku"]) for i in event["items"]]
    db.upsert_order_read_view(...)
```

### CQRS (Command Query Responsibility Segregation)

- **Command Side:** Write Model + Business Rule
- **Query Side:** Read Model + Optimized Query

جزئیات در [فصل ۱۶](16-event-driven-cqrs-and-advanced-architectures.md).

### Staleness (کهنه بودن)

Read Model ممکن است چند ثانیه عقب باشد. UI باید Tolerate کند یا «در حال به‌روزرسانی» نشان دهد.

---

## اشتباهات رایج

### ۱. Shared Database «موقت»

موقت سال‌ها می‌ماند = Distributed Monolith.

### ۲. Dual Write بدون Outbox

ناهماهنگی پنهان تا Incident.

### ۳. Compensation فراموش‌شده

Payment Fail و Inventory رزرو مانده.

### ۴. Saga بدون Idempotency

Retry → Double Charge.

### ۵. Expect ACID سراسری

Deadlock و Latency؛ طراحی Eventual.

### ۶. Outbox بدون Monitor

Unpublished Outbox رشد → Event گم.

### ۷. Read Model بدون Rebuild Plan

Bug Projector → Replay Event از Offset.

### ۸. Orchestrator بدون Timeout

Saga برای همیشه RUNNING.

### ۹. Cross-Service Foreign Key

Coupling Schema.

### ۱۰. پنهان‌کردن Eventual Consistency از UX

کاربر فکر می‌کند «همین الان پرداخت شد» ولی Fail آمده.

---

## تمرین‌ها

### تمرین ۱ — مرز DB

سه سرویس `User`, `Order`, `Shipping` — جداول هر DB را لیست کنید. کدام Query Shared DB می‌خواهد و جایگزین چیست؟

### تمرین ۲ — Outbox

SQL Transaction برای `CreateOrder` + `OrderCreated` Outbox بنویسید.

### تمرین ۳ — Saga Diagram

Place Order با 4 Step و Compensation را State Diagram بکشید.

### تمرین ۴ — Choreography vs Orchestration

Workflow «بازگشت کالا (Return)» با 6 Step — کدام سبک و چرا؟

### تمرین ۵ — Idempotency

`PaymentCompleted` دوبار Deliver شد. Consumer چه می‌کند؟

### تمرین ۶ — Read Model

Event `OrderCreated` — Read View چه فیلدهایی دارد؟ از کدام Event/Service پر می‌شوند؟

---

## جمع‌بندی

**Database per Service** مالکیت داده و استقلال Deploy را ممکن می‌کند؛ **Shared DB** Distributed Monolith است. **Dual Write** با **Transactional Outbox** و **Inbox + Idempotency** حل می‌شود. **Saga** تراکنش توزیع‌شده را با **Compensation** و **Eventual Consistency** مدیریت می‌کند؛ **Choreography** برای Flow ساده، **Orchestration** برای Workflow پیچیده.

**CAP/BASE** انتظار ACID سراسری را تعدیل می‌کند. **Read Model** Query Cross-Service را بدون Shared DB یا Chatty Sync فراهم می‌کند. فصل بعد [Resilience](10-resilience-patterns-and-fault-tolerance.md) Failure این معماری را کنترل می‌کند.

## خروجی پایان فصل

پس از این فصل باید بتوانید:

- Database per Service را طراحی و Shared DB را رد کنید.
- Outbox/Inbox و Idempotency Key پیاده کنید.
- Saga E-Commerce با Compensation طراحی کنید.
- Choreography vs Orchestration را انتخاب کنید.
- CAP/BASE را در تصمیم Consistency به‌کار ببرید.
- Read Model اولیه برای Query طراحی کنید.

---

**قبلی:** [فصل ۰۸ — قرارداد API، Versioning و API Gateway](08-api-contracts-versioning-and-gateway.md)

**بعدی:** [فصل ۱۰ — الگوهای Resilience و Fault Tolerance](10-resilience-patterns-and-fault-tolerance.md)
