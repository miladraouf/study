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

# DDD، Bounded Context و زبان مشترک

**Domain-Driven Design (DDD/طراحی دامنه‌محور)** برای Microservices «کتاب کامل» لازم نیست؛ **DDD Lite** کافی است: **Domain (دامنه)**، **Subdomain (زیردامنه)**، **Ubiquitous Language (زبان مشترک)**، **Bounded Context (بافت محدود)**، **Context Map (نقشهٔ بافت)** و **Aggregate (تجمیع)** به‌عنوان مرز **Consistency (سازگاری)**. این فصل مرز Business را قبل از Cut فنی ترسیم می‌کند.

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Domain و Subdomain](#۲-domain-و-subdomain)
3. [Ubiquitous Language](#۳-ubiquitous-language)
4. [Bounded Context](#۴-bounded-context)
5. [Context Map و الگوهای Integration](#۵-context-map-و-الگوهای-integration)
6. [Aggregate به‌عنوان مرز Consistency](#۶-aggregate-بهعنوان-مرز-consistency)
7. [نگاشت به Microservices](#۷-نگاشت-به-microservices)
8. [Anti-Corruption Layer](#۸-anti-corruption-layer)
9. [مثال E-commerce](#۹-مثال-e-commerce)
10. [خطاهای رایج DDD در Microservices](#۱۰-خطاهای-رایج-ddd-در-microservices)
11. [تمرین‌ها](#۱۱-تمرینها)
12. [جمع‌بندی](#۱۲-جمعبندی)
13. [خروجی پایان فصل](#۱۳-خروجی-پایان-فصل)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- **Domain**، **Core Domain** و **Supporting Subdomain** را در پروژهٔ خود تفکیک کنید؛
- **Ubiquitous Language** را برای یک Capability تعریف و در Code/API منعکس کنید؛
- **Bounded Context** را از Contextهای مجاور با مثال «Customer» چندمعنا توضیح دهید；
- **Context Map** با روابط Partnership، Customer-Supplier، Conformist، ACL رسم کنید；
- **Aggregate Root** و مرز Transaction را در یک Context تشخیص دهید；
- Bounded Context را به **Candidate Microservice** نگاشت کنید (۱:۱ غالباً، نه همیشه)；
- **Anti-Corruption Layer (ACL/لایهٔ ضد فساد)** را برای Legacy توضیح دهید.

## پیش‌نیاز

- [فصل ۲: Monolith و Microservices](02-monolith-soa-and-microservices-landscape.md)
- [فصل ۳: Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)

## ۲. Domain و Subdomain

### ۲.۱ Domain چیست؟

**Domain** حوزهٔ Problem (مسئله) که نرم‌افزار برای آن ارزش می‌سازد — مثلاً «فروش آنلاین»، «لجistik»، «بانکداری خرد».

**Problem Domain** ≠ **Solution Domain**. DDD روی Problem تمرکز می‌کند.

### ۲.۲ Subdomain Types (Eric Evans / Vaughn Vernon)

| نوع | توضیح | سرمایه‌گذاری |
|-----|--------|--------------|
| **Core Domain** | م ventaja رقابتی؛ چرا مشتری شما را انتخاب می‌کند | بالاترین؛ بهترین людей |
| **Supporting Subdomain** | لازم ولی تمایز نمی‌دهد (مثلاً Billing ساده) | متوسط؛ Custom یا Buy |
| **Generic Subdomain** | Commodity (مثلاً Email، Auth) | Buy/SaaS؛ کمترین Custom |

```mermaid
graph TB
 subgraph EcommerceDomain[E-commerce Domain]
 Core[Core: Recommendation Engine]
 Sup1[Supporting: Order Fulfillment]
 Sup2[Supporting: Catalog]
 Gen[Generic: Email Notification]
 end
```

### ۲.۳ Strategic Design

قبل از Microservice، بپرسید:

- Core کجاست؟
- کدام Subdomain را Outsource می‌کنیم؟
- کدام را In-house با کیفیت بالا می‌سازیم؟

Microservice روی هر Subdomain = Overkill. Generic را SaaS بگیرید.

### ۲.۴ Domain Expert

**Domain Expert (متخصص دامنه)** کسی است که Business Rule را می‌داند — Product Owner، حسابدار، операات Fulfillment. Developer بدون او Ubiquitous Language نمی‌سازد.

## ۳. Ubiquitous Language

### ۳.۱ تعریف

**Ubiquitous Language** واژگانی است که **Developer** و **Domain Expert** یکسان استفاده می‌کنند — در Meeting، Code، Test، API، Doc.

> اگر در Code `UserAccount` دارید و Business می‌گوید «Member»، Bug در Communication است.

### ۳.۲ مثال Order

| اصطلاح Business | معنی | در Code/API |
|-------------------|------|-------------|
| Place Order | ثبت سفارش قطعی | `POST /orders` → status `PLACED` |
| Order Line | یک ردیف کالا | `OrderLine` entity |
| Fulfillment | آماده‌سازی و ارسال | Context جدا — نه «Order shipped flag» ساده |
| Cancel | لغو قبل Ship | `Order.cancel()` — Rule زمانی |

### ۳.۳ Anti-Pattern: Technical Language Leak

```java
// بد — زبان DB نه Business
void insertOrderRow(OrderDTO dto)

// بهتر
void placeOrder(PlaceOrderCommand command)
```

### ۳.۴ Glossary (واژه‌نامه)

برای هر Bounded Context یک Glossary کوتاه:

```markdown
## Order Context Glossary
- **Order**: commitment خریدار به پرداخت مجموعه OrderLine
- **Placement**: لحظهٔ قطعی شدن — Trigger Payment
- **Cancellation Window**: ۳۰ دقیقه پس Placement
```

Glossary را در Repo (`docs/glossary-order.md`) نگه دارید؛ Review در هر Sprint.

### ۳.۵ Event Naming

Eventها Ubiquitous Language carry می‌کنند:

```
OrderPlaced
OrderCancelled
PaymentCaptured
```

نه `OrderUpdated` مبهم برای همهٔ تغییرات.

## ۴. Bounded Context

### ۴.۱ تعریف

**Bounded Context** مرزی است که درون آن **Model (مدل)** یک معنی واحد دارد. بیرون مرز، همان کلمه معنی دیگر دارد.

### ۴.۲ مثال کلاسیک «Customer»

| Context | Customer یعنی | فیلدهای کلیدی |
|---------|---------------|---------------|
| Sales | Lead / Prospect | interestScore, campaign |
| Billing | Payer | taxId, paymentMethod |
| Shipping | Recipient | address, deliveryPref |
| Support | Ticket Owner | tier, history |

یک Table `customers` برای همه = Model انبارشده (Anemic) و Coupling.

### ۴.۳ Bounded Context ≠ Microservice (همیشه)

- یک Context می‌تواند یک Monolith Module باشد；
- یک Context بزرگ ممکن است ۲ سرویس (موقت) — ولی هدف ۱:۱ برای Autonomy；
- چند Context کوچک Generic می‌توانند در یک سرویس Platform (با احتیاط).

### ۴.۴ نشانهٔ Context خوب

- Ubiquitous Language مستقل；
- Aggregate Root مشخص；
- می‌توان بدون دانستن Internals Context دیگر کار کرد (فقط Public Contract)；
- تیم Stream-aligned می‌تواند Owner باشد.

```mermaid
graph LR
 subgraph Sales[Sales Context]
 SC[Customer = Lead]
 end
 subgraph Billing[Billing Context]
 BC[Customer = Payer]
 end
 subgraph Shipping[Shipping Context]
 SHC[Customer = Recipient]
 end
 Sales -->|CustomerId + events| Billing
 Billing -->|InvoicePaid| Sales
```

## ۵. Context Map و الگوهای Integration

### ۵.۱ Context Map

**Context Map** diagram رابطهٔ بین Contextهاست — نه فقط فلش API.

### ۵.۲ الگوهای رابطه (Strategic DDD)

| الگو | توضیح | Microservices |
|------|--------|---------------|
| **Partnership** | دو تیم یکدیگر را برای موفقیت Sync می‌کنند | Shared Roadmap؛ Contract مشترک |
| **Customer-Supplier** | Upstream (Supplier) API می‌دهد؛ Downstream (Customer) نیاز دارد | SLA Contract؛ Versioning |
| **Conformist** | Downstream مدل Upstream را بدون ترجمه می‌پذیرد | سریع ولی Coupled |
| **Anti-Corruption Layer** | Downstream مدل خودش + Translator | Legacy / مدل بد |
| **Open Host Service** | Protocol عمومی برای چند Consumer | Public API + Published Language |
| **Shared Kernel** | Subset مشترک Model/Code | **خطرناک** در Microservices — Minimal |
| **Separate Ways** | Integration نمی‌ارزد | Duplicate Data |

### ۵.۳ مثال Context Map (ASCII)

```
+----------------+     Customer-Supplier      +----------------+
| Catalog        | -------------------------> | Recommendation |
| (Supplier)     |   ProductCatalogUpdated    | (Customer)     |
+----------------+                            +----------------+

+----------------+     ACL                    +----------------+
| Order          | <------------------------- | Legacy ERP     |
|                |   translate ERPOrder       | (External)     |
+----------------+                            +----------------+
```

### ۵.۴ Published Language

**Published Language** Contract پایدار بین Contextها — OpenAPI، AsyncAPI، Schema Registry. تغییر با Version.

## ۶. Aggregate به‌عنوان مرز Consistency

### ۶.۱ Aggregate

**Aggregate** Cluster از Entity/Value Object که **Consistency Boundary** هستند. یک **Aggregate Root** درب ورود است.

### ۶.۲ قوانین (خلاصه)

1. Reference فقط با ID به Aggregate دیگر (نه Object Reference Lazy跨 DB).
2. Transaction یک Aggregate در یک Unit of Work.
3. Invariant (قاعدهٔ Business) درون Aggregate حفظ شود.

### ۶.۳ مثال Order Aggregate

```
Order (Root)
 ├── OrderId
 ├── CustomerId (ref only)
 ├── Status
 └── OrderLines[]
      ├── sku
      ├── quantity
      └── unitPrice (snapshot)
```

- `placeOrder`: یک Transaction روی Order + Lines.
- `addLine`: اگر Status != DRAFT → reject.
- Payment در Context دیگر — Event `OrderPlaced`.

### ۶.۴ Aggregate Size

Aggregate بزرگ → Contention (رقابت Lock)؛ کوچک → Consistency Eventual بیشتر.

Rule: **As small as possible but consistent**.

### ۶.۵ Eventual Consistency بین Aggregate/Context

```
Order Context: OrderPlaced event
Inventory Context: ReserveStock command
```

Saga در فصل ۹؛ اینجا فقط مرز را بدانید.

## ۷. نگاشت به Microservices

### ۷.۱ قاعدهٔ پیش‌فرض

**یک Bounded Context → یک Microservice** (Candidate)

استثناء:

- Context خیلی کوچک → Merge با Context مرتبط Same Team
- Context خیلی بزرگ → Split با Subdomain داخلی (بعداً)

### ۷.۲ Checklist نگاشت

| سوال | اگر «نه» → |
|------|------------|
| Ubiquitous Language یکپارچه در Context؟ | شاید دو Context |
| یک Team مالک؟ | Split Team یا Merge Service |
| Aggregate Root واضح؟ | Model Design قبل Extract |
| API Surface قابل مستقل Deploy؟ | Modular Monolith اول |
| Data Ownership روشن؟ | Shared DB نکنید |

### ۷.۳ Context → Service → Team

```mermaid
graph TB
 BC[Bounded Context: Checkout]
 MS[checkout-service]
 TM[Stream Team Checkout]
 BC --> MS --> TM
```

### ۷.۴ Monolith Module → Service

مراحل:

1. Module boundary = Context boundary
2. Enforce internal API
3. Separate schema
4. Extract با Strangler
5. Replace in-process call با HTTP/Event

## ۸. Anti-Corruption Layer

### ۸.۱ چرا ACL؟

Legacy ERP یا Third-party API مدل زشت/متفاوت دارد. Direct leak به Domain Model شما:

```python
# بد — ERP model در Core
def create_order(erp_row: ErpOrderRow):
    ...
```

### ۸.۲ ACL Structure

```
[Your Domain] <---> [Translator/ACL] <---> [External System]
```

```python
# مثال مفهومی
class ErpOrderAdapter:
    def fetch_order(self, erp_id: str) -> Order:  # Your Domain Type
        raw = self.erp_client.get(erp_id)
        return Order(
            id=OrderId(raw["DOC_NUM"]),
            lines=[self._to_line(l) for l in raw["ITEMS"]],
            ...
        )
```

ACL در **Infrastructure Layer**؛ Domain خالص بماند.

### ۸.۳ ACL و Microservice

گاه ACL خودش یک **Integration Service** است — نه منطق Core.

## ۹. مثال E-commerce

### ۹.۱ Contexts

| Context | Responsibility | Candidate Service |
|---------|----------------|-------------------|
| Catalog | Product, Category, Search | catalog-service |
| Cart | Session cart (optional) | cart-service یا BFF |
| Order | Place, Cancel Order | order-service |
| Payment | Charge, Refund | payment-service |
| Inventory | Stock reservation | inventory-service |
| Shipping | Shipment, Tracking | shipping-service |
| Notification | Email/SMS | notification-service (Generic) |

### ۹.۲ Ubiquitous Language Conflict

**Product** در Catalog (SEO، attributes) vs **Product** در Warehouse (SKU، bin location) — دو Context؛ Link با `skuId`.

### ۹.۳ Flow Place Order (Conceptual)

```mermaid
sequenceDiagram
 participant O as Order Context
 participant P as Payment Context
 participant I as Inventory Context
 O->>O: Aggregate validate + commit
 O->>P: PaymentRequested (event/command)
 P->>P: Charge aggregate
 P->>O: PaymentCaptured
 O->>I: ReserveStock
 I->>O: StockReserved
 O->>O: OrderConfirmed
```

### ۹.۴ Context Map E-commerce

- Catalog → Order: **Customer-Supplier** (price snapshot at order time)
- Order → Payment: **Partnership** (critical path)
- Order → Legacy Tax: **ACL**
- Notification: **Conformist** to SaaS provider API

## ۱۰. خطاهای رایج DDD در Microservices

| خطا | توضیح | درمان |
|-----|--------|--------|
| Anemic Domain Model | فقط DTO + Service Procedure | Rich Model در Aggregate |
| Shared Kernel بزرگ | Coupling پنهان | Minimize یا حذف |
| یک Entity جهانی | God Model | Bounded Context |
| DDD Ceremony | Event Sourcing اجباری روز اول | DDD Lite |
| Context = Layer | Technical split | Business Capability |
| Glossary نادیده | API inconsistent | Ubiquitous Language در OpenAPI |
| Aggregate Giant | Order + Payment + Ship یک TX | Split Context |

## ۱۱. تمرین‌ها

### تمرین ۱

کلمه «Account» در Banking — سه Context با معنی متفاوت بنویسید.

### تمرین ۲

برای Order + OrderLine Aggregate، دو Invariant Business بنویسید.

### تمرین ۳

Context Map بین Mobile App Team (BFF) و سه Backend Context رسم کنید.

### تمرین ۴

Legacy Mainframe با فیلد `CUST#` — طراحی ACL Interface (pseudo-code).

<details>
<summary>راهنمای کوتاه</summary>

**۱**: Login Account، Loan Account، Ledger Account — IDs جدا.

**۲**: e.g. حداقل یک Line؛ Cancel فقط قبل Ship؛ Quantity > 0.

**۳**: BFF Conformist یا Orchestrator به API Published.

**۴**: `LegacyCustomerAdapter.toCustomer(cust_num: str) -> Customer`.

</details>

## ۱۲. جمع‌بندی

**DDD Lite** برای Microservices: Domain/Subdomain، **Ubiquitous Language**، **Bounded Context**، **Context Map**، **Aggregate** as Consistency boundary. مرز سرویس از Business می‌آید نه از Layer. **ACL** Legacy را از Core دور نگه می‌دارد. نگاشت پیش‌فرض: یک Context یک Service یک Stream Team — با استثناءهای اندازه و Generic.

بدون Context Map، Split فنی Distributed Monolith می‌سازد.

## ۱۳. خروجی پایان فصل

- Bounded Context پروژهٔ خود را Draft می‌کنید；
- Glossary و Context Map اولیه دارید；
- Aggregate Root را برای یک Use Case نام می‌برید；
- آمادهٔ [فصل ۵: استراتژی‌های تجزیه](05-decomposition-strategies-and-service-boundaries.md) هستید.

---

**قبلی:** [Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)  
**بعدی:** [استراتژی‌های تجزیه و مرز سرویس](05-decomposition-strategies-and-service-boundaries.md)
