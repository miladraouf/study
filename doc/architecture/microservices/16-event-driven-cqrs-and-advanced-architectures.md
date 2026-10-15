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

# ۱۶. Event-Driven Architecture، CQRS و معماری‌های پیشرفته

پس از مالکیت داده، Saga و Messaging پایه، این فصل معماری‌های سطح Expert را جمع می‌کند: **Event-Driven Architecture (معماری رویدادمبنا، EDA)**، **CQRS (جداسازی فرمان و پرس‌وجو)**، **Event Sourcing (منبع‌رویداد)**، **Projection (افکنش)**، **Process Manager**، و مرزهای درست استفاده از هر الگو. هدف، افزودن پیچیدگی فقط وقتی Trade-off (موازنه) آن روشن است — نه کپی‌کردن دیاگرام‌های جذاب بدون نیاز دامنه.

> **اصل:** Event و CQRS ابزارند، نه هدف. اگر Query ساده با API Composition یا یک Read Model سبک حل می‌شود، Event Sourcing کامل را تحمیل نکنید. پیچیدگی باید با نرخ تغییر دامنه، نیاز Audit و مقیاس خواندن توجیه شود.

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [از Messaging تا Event-Driven Architecture](#از-messaging-تا-event-driven-architecture)
4. [Event Taxonomy: Domain، Integration، Notification](#event-taxonomy-domain-integration-notification)
5. [CQRS: جداسازی Command و Query](#cqrs-جداسازی-command-و-query)
6. [Read Model و Projection](#read-model-و-projection)
7. [Event Sourcing](#event-sourcing)
8. [Snapshot، Replay و Versioning رویداد](#snapshot-replay-و-versioning-رویداد)
9. [Process Manager در برابر Orchestrator ساده](#process-manager-در-برابر-orchestrator-ساده)
10. [معماری‌های ترکیبی رایج](#معماری‌های-ترکیبی-رایج)
11. [چه زمانی این الگوها را انتخاب نکنید](#چه-زمانی-این-الگوها-را-انتخاب-نکنید)
12. [خطاهای رایج](#خطاهای-رایج)
13. [تمرین‌های عملی](#تمرین‌های-عملی)
14. [جمع‌بندی](#جمع‌بندی)
15. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- EDA را از «فقط استفاده از Kafka» تفکیک کنید و مرز Coupling زمانی/ساختاری را توضیح دهید.
- انواع Event را برای Publish داخلی و Integration انتخاب کنید.
- CQRS را در سطح سرویس یا Bounded Context طراحی کنید — نه به‌عنوان «دو Database اجباری برای همه».
- Projection، Lag و Consistency خواندن را برای کاربر و عملیات تعریف کنید.
- Event Sourcing را با Audit، Replay و هزینهٔ عملیاتی بسنجید.
- Process Manager را از Orchestrator Saga تفکیک و برای Workflow پیچیده به‌کار ببرید.
- ترکیب‌های رایج (API + Event، CQRS بدون ES، ES + CQRS) را با معیار انتخاب کنید.

---

## پیش‌نیازها

- [فصل ۷: Messaging، Event و Broker](07-asynchronous-messaging-events-and-brokers.md)
- [فصل ۹: Database per Service، Outbox، Saga و پیش‌نمایش Read Model](09-data-per-service-consistency-and-saga.md)
- [فصل ۱۰: Resilience](10-resilience-patterns-and-fault-tolerance.md) — برای Failure در مسیر Async
- آشنایی با Idempotency و At-Least-Once Delivery

---

## از Messaging تا Event-Driven Architecture

### Messaging ≠ EDA

داشتن Message Broker یعنی کانال حمل پیام دارید. **Event-Driven Architecture** یعنی:

1. تغییر حالت دامنه به‌صورت **Event** اعلام می‌شود.
2. واکنش‌ها (Projection، Policy، Integration) به Event وصل‌اند — نه به فراخوانی مستقیم همه‌جانبه.
3. Producer از Consumerهای آینده بی‌خبر می‌ماند (**Temporal Decoupling**).
4. سیستم حول **حقایق رخ‌داده** تکامل می‌یابد، نه فقط RPC زنجیره‌ای.

```mermaid
flowchart TB
 subgraph sync [مسیر Sync رایج]
  C1[Client] --> G[Gateway]
  G --> O[Order]
  O --> I[Inventory]
  O --> P[Payment]
 end
 subgraph eda [مسیر Event-Driven]
  C2[Client] --> G2[Gateway]
  G2 --> O2[Order]
  O2 -->|OrderPlaced| B[Broker]
  B --> Inv[Inventory Policy]
  B --> Pay[Payment Policy]
  B --> RM[Read Model]
  B --> N[Notification]
 end
```

### سه سطح Coupling

| نوع | معنی | اثر |
|-----|------|-----|
| Temporal | منتظر پاسخ فوری بودن | Sync Latency و Availability زنجیره‌ای |
| Location | دانستن آدرس/Endpoint طرف مقابل | Discovery و Config وابسته |
| Structural | دانستن Schema داخلی طرف | Versioning و Deploy قفل‌شده |

EDA Temporal و Location را کم می‌کند؛ Structural را با **Contract رویداد** و Schema Registry مدیریت می‌کنید — حذف نمی‌شود.

### قوانین طراحی EDA

- Event نام **گذشته** دارد: `OrderPlaced` نه `PlaceOrder`.
- Payload باید برای Consumerهای شناخته‌شده کافی باشد؛ «همهٔ جدول را بفرست» Anti-Pattern است.
- Producer مالک **معنا**ی Event است؛ Consumer مالک واکنش خودش.
- Outbox همچنان برای Dual Write اجباری است ([فصل ۹](09-data-per-service-consistency-and-saga.md)).

---

## Event Taxonomy: Domain، Integration، Notification

تفکیک نوع Event از اشتباهات گران جلوگیری می‌کند.

### Domain Event

واقعه‌ای داخل Bounded Context که برای همان دامنه معنا دارد:

```json
{
  "eventType": "order.placed.v1",
  "eventId": "evt_01HZX...",
  "occurredAt": "2026-08-02T12:00:00Z",
  "aggregateId": "ord_42",
  "aggregateVersion": 3,
  "payload": {
    "customerId": "cus_9",
    "lines": [{"sku": "SKU-1", "qty": 2}],
    "currency": "IRR",
    "totalAmount": 1500000
  }
}
```

### Integration Event

قرارداد پایدار بین Contextها؛ اغلب ترجمه‌شده از Domain Event داخلی:

- داخلی: `FulfillmentReserved` با جزئیات انبار
- Integration: `StockReserved` با فیلدهای عمومی برای Order و Analytics

### Notification Event

«چیزی رخ داد؛ جزئیات را خودت بگیر» — سبک، اما Chatty Sync می‌سازد اگر همهٔ Consumerها بلافاصله API بزنند.

| نوع | حجم Payload | Coupling | کاربرد |
|-----|-------------|----------|--------|
| Domain | غنی داخل Context | بالا داخل، کنترل‌شده | Aggregate داخلی |
| Integration | پایدار و نسخه‌دار | متوسط | بین سرویس‌ها |
| Notification | مینیمال | کم روی Schema، زیاد روی API بعدی | Signal سبک |

> **پیشنهاد:** برای مرز سرویس، Integration Event نسخه‌دار + Outbox؛ Notification را فقط وقتی Fan-out سیگنال کافی است استفاده کنید.

---

## CQRS: جداسازی Command و Query

**CQRS (Command Query Responsibility Segregation)** یعنی مسیر **نوشتن (Command)** و **خواندن (Query)** مدل، API یا حتی ذخیره‌سازی جدا دارند.

### چرا در Microservices؟

- Write Model به Invariant دامنه بهینه‌است؛ Read Model به صفحهٔ UI یا گزارش.
- Queryهای Cross-Service با JOIN غیرممکن‌اند؛ Projection جایگزین می‌شود.
- مقیاس خواندن و نوشتن مستقل می‌شود (مثلاً Read Replica اختصاصی یا Cache).

### سطوح پیاده‌سازی

1. **Logical CQRS:** یک Database، دو مدل کد (Command Handler / Query Handler).
2. **Physical CQRS:** Write DB + Read DB جدا؛ همگام‌سازی با Event یا CDC.
3. **CQRS + Event Sourcing:** Write = Event Store؛ Read = Projection.

```mermaid
flowchart LR
 Client -->|Command| WH[Write API]
 WH --> WDB[(Write Model)]
 WH -->|Domain Events| B[Broker]
 B --> Proj[Projector]
 Proj --> RDB[(Read Model)]
 Client -->|Query| QH[Query API]
 QH --> RDB
```

### قوانین عملی

- Command باید **Intent** را بیان کند: `ConfirmPayment` نه `UpdateOrderStatus=PAID` از Client.
- Query نباید Side Effect بنویسد.
- UI باید **Eventual Consistency** را تحمل کند: «ممکن است چند ثانیه تأخیر داشته باشد».
- Idempotency روی Command حیاتی است (کلید Client یا Key کسب‌وکار).

### مثال API

```http
POST /orders/commands/place
Idempotency-Key: 7f3c...
Content-Type: application/json

{ "customerId": "cus_9", "items": [{"sku":"SKU-1","qty":2}] }
```

```http
GET /orders/views/cus_9/recent?limit=20
```

پاسخ Query از Read Model می‌آید؛ نه لزوماً از Aggregate زندهٔ Write.

---

## Read Model و Projection

### Projection چیست؟

**Projection** تابعی است که جریان Event را به یک View ذخیره‌شده تبدیل می‌کند:

```text
order_read_view =
  fold(OrderPlaced, OrderPaid, OrderCancelled, ...)
```

### انواع Read Model

| نوع | مثال | Consistency |
|-----|------|-------------|
| Materialized View در DB | جدول denormalized | نزدیک Real-time با Lag کم |
| Search Index | Elasticsearch سفارشات | اغلب Lag بیشتر |
| Cache | Redis خلاصه سبد | TTL + Invalidation |
| Push به Client | WebSocket وضعیت | وابسته به Subscription |

### مدیریت Lag

1. **Metric:** `projection_lag_seconds` per consumer group.
2. **UX:** نشان «در حال به‌روزرسانی» یا Refresh صریح پس از Command موفق.
3. **Read-your-writes:** پس از Command، از Write Model یا Session Consistency برای همان کاربر بخوانید اگر لازم است.
4. **Rebuild:** Projection باید از صفر قابل بازسازی باشد (از Event Stream یا Snapshot + Delta).

### کد مفهومی Projector

```python
def apply(event, view):
    if event.type == "order.placed.v1":
        view.upsert(event.aggregate_id, status="PLACED", **event.payload)
    elif event.type == "order.cancelled.v1":
        view.update(event.aggregate_id, status="CANCELLED")
    # Idempotent: eventId در processed_events
```

بدون Inbox/Processed Events، At-Least-Once دوباره Projection را خراب می‌کند.

---

## Event Sourcing

### تعریف

به‌جای ذخیرهٔ فقط **State فعلی**، هر تغییر به‌صورت Event در **Event Store** ثبت می‌شود. State فعلی = Replay رویدادها (یا Snapshot + Replay از آن نقطه).

```mermaid
sequenceDiagram
 participant C as Command API
 participant ES as Event Store
 participant P as Projector
 participant R as Read DB
 C->>ES: Append OrderPlaced (v1)
 C->>ES: Append PaymentCaptured (v2)
 ES-->>P: Stream
 P->>R: Update views
 Note over ES: Source of Truth = Events
```

### منافع

- **Audit کامل:** چه کسی/چه چیزی کی تغییر داد.
- **Temporal Query:** وضعیت در زمان T.
- **Replay:** ساخت Projection جدید بدون از دست‌دادن تاریخچه.
- **Debug دامنه:** بازپخش سناریوی واقعی.

### هزینه‌ها

- پیچیدگی Schema Evolution رویداد.
- ابزار و مهارت تیم بالاتر.
- Query مستقیم روی Event Store معمولاً نامناسب است → CQRS تقریباً اجباری می‌شود.
- حذف/اصلاح داده (GDPR) نیازمند استراتژی Compaction یا Crypto-shredding است.

### Aggregate و Version

هر Append باید با **Expected Version** باشد تا Concurrent Write خراب نشود (Optimistic Concurrency):

```text
Append(stream=order-42, expectedVersion=2, events=[PaymentCaptured])
```

اگر Version واقعی ۳ باشد → Conflict → Retry یا رد Command.

---

## Snapshot، Replay و Versioning رویداد

### Snapshot

برای Aggregateهای طولانی، هر N رویداد یک Snapshot State ذخیره می‌شود:

```text
Load Snapshot @ version 1000
+ Replay events 1001..current
```

Snapshot بهینه‌سازی است؛ Source of Truth همچنان Eventها هستند.

### Upcasting / Versioning

رویداد `order.placed.v1` ممکن است به `v2` ارتقا یابد:

| استراتژی | توضیح |
|----------|--------|
| Upcaster در خواندن | v1 را هنگام Load به شکل v2 تبدیل کن |
| نسخهٔ موازی | Consumerهای قدیم v1، جدید v2 |
| Weak schema | فیلد اختیاری اضافه؛ حذف سخت |

حذف فیلد اجباری یا تغییر معنای فیلد بدون Migration برنامه‌ریزی‌شده، Consumer را می‌شکند — همان Discipline فصل ۸ برای Event.

### GDPR و Right to be Forgotten

گزینه‌های رایج:

- **Crypto-shredding:** دادهٔ PII با کلید per-user رمز؛ حذف کلید = غیرقابل‌خواندن.
- **Tombstone / Redaction Event:** رویداد اصلاحی که PII را خالی می‌کند و Projection را Rebuild می‌کند.
- ذخیرهٔ PII خارج از Event Store در Vault با ارجاع.

---

## Process Manager در برابر Orchestrator ساده

در [فصل ۹](09-data-per-service-consistency-and-saga.md) Orchestrator Saga معرفی شد. **Process Manager** حالت پیشرفته‌تر است:

- وضعیت طولانی‌مدت Workflow را نگه می‌دارد.
- بر اساس Event ورودی، Command خروجی صادر می‌کند.
- Timeout، Retry Policy و Branching پیچیده دارد.
- می‌تواند چند Saga را هماهنگ کند.

```mermaid
stateDiagram-v2
 [*] --> AwaitingPayment: OrderPlaced
 AwaitingPayment --> ReservingStock: PaymentCaptured
 AwaitingPayment --> Cancelled: PaymentFailed
 ReservingStock --> Completed: StockReserved
 ReservingStock --> Refunding: StockUnavailable
 Refunding --> Cancelled: RefundCompleted
```

| | Orchestrator سبک | Process Manager |
|--|-------------------|-----------------|
| State | کوتاه / ساده | پایدار و غنی |
| منطق | خطی یا کمی Branch | Policy پیچیده |
| Timeout | ساده | چند Deadline |
| مناسب | Checkout کوتاه | Onboarding، Fulfillment چندروزه |

Process Manager نباید Business Rule اختصاصی هر سرویس را بدزدد؛ فقط **هماهنگی** می‌کند.

---

## معماری‌های ترکیبی رایج

### ۱. Sync API + Integration Events

Command از طریق HTTP؛ پس از Commit، Event برای Fan-out. رایج‌ترین و اغلب کافی.

### ۲. CQRS بدون Event Sourcing

Write در CRUD/Aggregate معمولی؛ Read از Projection Event یا CDC. پیچیدگی ES را نمی‌خرید.

### ۳. Event Sourcing + CQRS داخل یک Context

برای دامنهٔ مالی، بیمه، Audit-heavy. Contextهای دیگر می‌توانند ساده‌تر بمانند.

### ۴. Backend for Frontend + Read Model اختصاصی

هر کانال (Mobile/Web) Query API و Projection خودش را دارد؛ Write مشترک است.

### ۵. Change Data Capture (CDC)

به‌جای Outbox دستی، Debezium-like از Transaction Log می‌خواند. Trade-off: وابستگی به قابلیت DB و عملیات CDC.

```text
تصمیم سریع:
نیاز Audit/Replay عمیق؟ → ES را جدی بررسی کن
فقط Query سریع Cross-Service؟ → CQRS + Projection کافی است
فقط کاهش Coupling زمانی؟ → Integration Event + Outbox کافی است
```

---

## چه زمانی این الگوها را انتخاب نکنید

- تیم هنوز Outbox/Idempotency پایدار ندارد.
- دامنه پایدار و Queryها داخل یک سرویس‌اند.
- Modular Monolith با Module واضح مشکل را حل می‌کند.
- «چون Netflix/Kafka دارد» — بدون همان مقیاس و سازمان.
- Compliance حذف داده بدون طرح ES حل‌نشده است.

شروع پیشنهادی Expert محتاط: **Integration Event + یک Read Model**؛ سپس در صورت نیاز CQRS فیزیکی؛ Event Sourcing فقط برای Contextهای منتخب.

---

## خطاهای رایج

### ۱. Event به‌عنوان RPC ناهم‌زمان

منتظر پاسخ فوری روی همان Topic با Correlation اجباری برای همهٔ Use Caseها — دوباره Sync با پیچیدگی بیشتر.

### ۲. God Event

یک Event با ۵۰ فیلد از همهٔ دامنه‌ها. Schema شکننده و معنای مبهم.

### ۳. Projection بدون Rebuild

اگر Store Projection خراب شد و نمی‌توان از Event بازسازی کرد، Source of Truth دوگانه و خطرناک دارید.

### ۴. CQRS همه‌جا

دو مدل برای CRUD سادهٔ تنظیمات — هزینه بدون سود.

### ۵. فراموش UX برای Consistency تأخیری

کاربر بلافاصله «سفارش نیست» می‌بیند؛ پشتیبانی Ticket باز می‌کند. باید قرارداد محصول روشن باشد.

### ۶. Process Manager به‌عنوان Monolith منطقی

تمام Ruleها در یک Orchestrator مرکزی — Distributed Monolith با نام شیک.

---

## تمرین‌های عملی

### تمرین ۱ — Taxonomy

برای Checkout سه Event بنویسید و مشخص کنید Domain یا Integration‌اند؛ فیلدهای ممنوع Cross-Context را خط بزنید.

### تمرین ۲ — CQRS سطح

یک Use Case «داشبورد فروشنده» را با Logical CQRS و سپس Physical CQRS طراحی کنید؛ Lag قابل‌قبول را عدد بدهید.

### تمرین ۳ — Projection Idempotent

جدول `processed_events` و شبه‌کد apply برای `OrderPlaced` / `OrderCancelled` بنویسید.

### تمرین ۴ — ES Decision Record

یک ADR نیم‌صفحه‌ای: چرا برای `Payment` Event Sourcing می‌خواهید یا نمی‌خواهید (حداقل ۳ Trade-off).

### تمرین ۵ — Process Manager State

State Machine Fulfillment چندروزه را با Timeout و Compensation رسم کنید.

---

## جمع‌بندی

- **EDA** سیستم را حول حقایق رخ‌داده و Decoupling زمانی سازمان می‌دهد؛ Broker به‌تنهایی EDA نیست.
- **نوع Event** (Domain / Integration / Notification) Coupling و Versioning را شکل می‌دهد.
- **CQRS** مسیر Write و Query را جدا می‌کند تا Invariant و Query هر دو بهینه شوند.
- **Projection** Read Model را می‌سازد؛ Lag و Rebuild بخشی از طراحی‌اند.
- **Event Sourcing** تاریخچه را Source of Truth می‌کند — قدرتمند و گران.
- **Process Manager** هماهنگی طولانی‌مدت است، نه محل دزدیدن Rule همهٔ سرویس‌ها.
- حداقل پیچیدگی کافی را انتخاب کنید؛ الگو را برای رزومه نخرید.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. برای یک Bounded Context تصمیم بگیرید Messaging ساده کافی است یا EDA کامل لازم است.
2. CQRS را در سطح منطقی یا فیزیکی با قرارداد Lag طراحی کنید.
3. Projection Idempotent و قابل Rebuild مشخص کنید.
4. Event Sourcing را با ADR و Trade-off امنیتی/عملیاتی بسنجید.
5. Process Manager را برای Workflow پیچیده از Orchestrator سبک تفکیک کنید.

---

← [فصل قبل: Testing، Contract و کیفیت](15-testing-contracts-and-quality.md) | [فصل بعد: عملیات، Platform، هزینه و تکامل](17-operations-platform-cost-and-evolution.md) →
