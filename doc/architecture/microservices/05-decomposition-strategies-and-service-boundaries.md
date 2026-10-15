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

# استراتژی‌های تجزیه و مرز سرویس

پس از شناخت Bounded Context، این فصل **چگونگی Cut** را عملی می‌کند: تجزیه بر اساس **Business Capability (قابلیت کسب‌وکار)**، **Subdomain**، **Volatility (نوسان‌پذیری)** و **Data Ownership (مالکیت داده)**؛ برش‌های اشتباه (Layer، Technology)؛ افسانه‌های اندازه؛ **God Service**؛ قرارداد مرز خوب؛ و مثال کار‌شده E-commerce.

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [اصول کلی تجزیه](#۲-اصول-کلی-تجزیه)
3. [تجزیه بر اساس Business Capability](#۳-تجزیه-بر-اساس-business-capability)
4. [تجزیه بر اساس Subdomain](#۴-تجزیه-بر-اساس-subdomain)
5. [Volatility و Pace of Change](#۵-volatility-و-pace-of-change)
6. [Data Ownership و Database per Service](#۶-data-ownership-و-database-per-service)
7. [برش‌های اشتباه](#۷-برشهای-اشتباه)
8. [افسانه‌های اندازه سرویس](#۸-افسانههای-اندازه-سرویس)
9. [شناسایی God Service](#۹-شناسایی-god-service)
10. [قرارداد مرز خوب](#۱۰-قرارداد-مرز-خوب)
11. [مثال کار‌شده E-commerce](#۱۱-مثال-کارشده-e-commerce)
12. [چک‌لیست و Workshop عملی](#۱۲-چکلیست-و-workshop-عملی)
13. [تمرین‌ها](#۱۳-تمرینها)
14. [جمع‌بندی](#۱۴-جمعبندی)
15. [خروجی پایان فصل](#۱۵-خروجی-پایان-فصل)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- حداقل چهار **استراتژی تجزیه** (Capability، Subdomain، Volatility، Data) را با مثال به کار ببرید；
- برش **By Layer** و **By Technology** را رد و جایگزین Business-oriented پیشنهاد دهید；
- **Service Size Myths** را critique کنید；
- نشانه‌های **God Service** را در Architecture فعلی پیدا کنید；
- **Contract of a Good Boundary** (قرارداد مرز خوب) را برای سرویس جدید Checklist کنید；
- نقشهٔ سرویس Order/Catalog/Payment/Inventory را برای E-commerce طراحی و Trade-off توضیح دهید.

## پیش‌نیاز

- [فصل ۴: DDD و Bounded Context](04-ddd-bounded-contexts-and-ubiquitous-language.md)
- [فصل ۳: Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)

## ۲. اصول کلی تجزیه

### ۲.۱ High Cohesion، Loose Coupling

- **Cohesion (چسبندگی داخلی)**: چیزهایی که با هم تغییر می‌کنند، با هم Deploy شوند.
- **Coupling (جفت‌شدگی)**: وابستگی بین سرویس‌ها Minimal و از طریق Contract پایدار.

### ۲.۲ مرز = مرز تغییر

سوال کلیدی Workshop:

> «اگر فردا قانون مالیات عوض شود، کدام فایل‌ها/تیم‌ها باید تغییر کنند؟»

همان Cluster = Candidate Service.

### ۲.۳ تجزیه Iterative

مرز اول Perfect نیست. **Merge** یا **Split** بعداً با Data و Team Feedback. بهتر از Big Bang.

### ۲.۴ چهار بعد تجزیه

```mermaid
graph TB
 C[Business Capability]
 S[Subdomain / Context]
 V[Volatility]
 D[Data Ownership]
 C --> B[Service Boundary]
 S --> B
 V --> B
 D --> B
```

همهٔ چهار بعد باید Align شوند؛ یک بعد کافی نیست.

## ۳. تجزیه بر اساس Business Capability

### ۳.۱ Business Capability چیست؟

**Business Capability** آنچه Business **does** (می‌کند)، نه How (چگونه فنی). مثلاً:

- Manage Product Catalog
- Process Payment
- Fulfill Order
- Manage Customer Relationship

مستقل از Org Chart فعلی (که ممکن است Legacy باشد).

### ۳.۲ Capability Map

| Capability | Level | Candidate Service |
|------------|-------|-------------------|
| Product Information Management | Core | catalog-service |
| Shopping Cart Management | Supporting | cart-service / BFF state |
| Order Capture | Core | order-service |
| Payment Processing | Generic/Buy | payment-service |
| Inventory Control | Supporting | inventory-service |

### ۳.۳ Capability vs Org Chart

Org: «Team Frontend»، «Team Backend» — Capability: «Checkout» End-to-End.

**Inverse Conway**: Team را حول Capability بچینید.

### ۳.۴ مثال Mapping از Monolith

Monolith Package:

```
com.shop.controller.*
com.shop.service.*
com.shop.repository.*
```

Capability Mapping:

```
catalog/     → catalog-service
checkout/    → order-service + payment integration
admin/       → admin-bff + multiple services
```

نه `controller-service`، `repository-service`.

## ۴. تجزیه بر اساس Subdomain

### ۴.۱ Align با DDD

هر **Bounded Context** (Subdomain با Model مستقل) → Service Candidate.

از [فصل ۴](04-ddd-bounded-contexts-and-ubiquitous-language.md):

- Core Domain → سرویس با بیشترین Investment
- Generic → Buy یا سرویس Thin Wrapper

### ۴.۲ Core vs Supporting Split

**Recommendation Engine** (Core) جدا از **Invoice PDF Generator** (Supporting) — Scale و Skill متفاوت.

### ۴.۳ Risk Over-split Subdomain

Subdomain «Email Template» جدا به‌عنوان Microservice — Operational Noise. داخل **Notification** Context کافی.

## ۵. Volatility و Pace of Change

### ۵.۱ Volatility

**Volatility**: نرخ تغییر Requirement/Code.

| بخش | Volatility | استرategia |
|-----|------------|------------|
| Product Catalog SEO | بالا | سرویس جدا، Deploy مکرر |
| Tax Calculation Rules | متوسط | سرویس یا Module |
| Audit Log Schema | پایین | Shared Library OK (نه DB) |

### ۵.۲ جدا کردن Fast-changing از Stable

Stable Core با API Version پایدار؛ Experimental Feature در سرویس یا Module پرتغییر بدون Risk Core.

### ۵.۳ Feature Flag vs Service Split

همهٔ Volatility نیازمند Microservice نیست. **Feature Flag** در Monolith Modular گاهی کافی تا مرز روشن شود.

### ۵.۴ مثال

A/B Test روی Recommendation — `recommendation-service` Deploy روزانه؛ `order-service` هفتگی.

## ۶. Data Ownership و Database per Service

### ۶.۱ اصل

**Each Service Owns Its Data** — فقط از API/Event سرویس دیگر بخوانید، نه Table.

### ۶.۲ Data Decomposition Patterns

| Pattern | توضیح |
|---------|--------|
| Database per Service | DB Instance یا Schema جدا |
| Schema per Module | مرحلهٔ Modular Monolith |
| Read Model Copy | Denormalized copy via Event |
| Reference by ID | `customerId` نه JOIN |

### ۶.۳ Split Database مراحل

1. Identify Table Ownership
2. Forbid Cross-schema FK در Application جدید
3. View یا API برای Read Legacy
4. Migrate Write
5. Decommission Shared Access

### ۶.۴ Data Gravity

**Data Gravity**: داده سخت جابه‌جا می‌شود. سرویس نزدیک Data Owner که باید باشد — نه برعکس.

اگر ۹۰٪ Query به Product Table است، Catalog Service مالک Product Data.

## ۷. برش‌های اشتباه

### ۷.۱ Decompose by Layer

```
presentation-service
application-service
domain-service
persistence-service
```

**مشکلات**:

- هر Feature = ۴ Network Call
- Latency × 4
- Transaction مرزی ناممکن
- Ownership: «Bug کجاست؟»

### ۷.۲ Decompose by Technology

```
java-services
dotnet-services
node-services
```

Technology Stack تیم‌ها را Split می‌کند نه Business. Cross-tech Call برای یک Use Case.

### ۷.۳ Decompose by Entity (CRUD)

```
customer-service (CRUD)
order-service (CRUD)
orderline-service (CRUD)
```

Entity ≠ Capability. OrderLine بدون Order بی‌معنی؛ Coupling پنهان با Shared DB.

### ۷.۴ Decompose by Verb

```
create-order-service
update-order-service
get-order-service
```

Nano-services؛ هزینه Ops >> Value.

### ۷.۵ جدول Anti-Pattern

| برش | چرا غلط | جایگزین |
|-----|---------|---------|
| Layer | Chatty، No Business Cohesion | Vertical Slice |
| Entity CRUD | Anemic | Aggregate/Capability |
| Team silo فنی | Conway بد | Stream Team |
| «Micro = 100 LOC» | Nano | Two-pizza cohesion |

## ۸. افسانه‌های اندازه سرویس

### ۸.۱ «Micro یعنی کوچک»

Micro = **Bounded** و **Independently Deployable**، نه LOC.

سرویس ۲۰۰۰ LOC با یک Aggregate و API واضح > ۱۰ سرویس ۲۰۰ LOC Coupled.

### ۸.۲ «یک Endpoint یک سرویس»

REST Resource ≠ Service. `GET /products` و `POST /products` در catalog-service.

### ۸.۳ «هر Developer یک سرویس»

Ownership تیمی است نه فردی. Bus Factor و On-call فاجعه می‌شود.

### ۸.۴ «سرویس بزرگ = Monolith بد»

سرویس درشت با مرز Domain واضح (مثلاً catalog با Search + Category) OK تا Cognitive Load تیم را نشنکند.

### ۸.۵ اندازه‌گیری سالم

| Metric | سالم | هشدار |
|--------|------|-------|
| Deploy frequency per service | مستقل | همیشه با دیگری |
| Cyclic dependency | 0 | حلقه A→B→C→A |
| API count vs Team | قابل فهم | ۱۰۰+ Endpoint یک تیم |
| Cross-service TX | Saga/Event | 2PC everywhere |
| Lines per service | secondary | — |

## ۹. شناسایی God Service

### ۹.۱ تعریف

**God Service**: سرویسی که:

- ده‌ها Domain unrelated；
- همه به آن Sync Call می‌زنند；
- هر Feature نیاز به Deploy آن دارد；
- Database بزرگ با Tableهای heterogene；
- تیم «همه‌کاره» overloaded.

### ۹.۲ نشانه‌ها

```
# Smell: package structure
com.platform.everything.*
  orders, users, billing, reports, notifications, config
```

- بیش از ۳ Bounded Context در یک Repo
- «platform-service» یا «core-service» بدون Domain واضح
- ۷۰٪ Traffic از یک Service عبور می‌کند
- Integration Test کل سیستم از یک Entry

### ۹.۳ درمان

1. Context Map روی God Service بکشید
2. Identify Natural Seams (Capability)
3. Strangler Extract یک Capability
4. Data Ownership جدا
5. تکرار — نه Big Bang split

### ۹.۴ Platform vs God

**Platform Service** (Auth، Feature Flags) API عمومی و Scope محدود — God نیست.

God = Business Logic unrelated در یک جا.

## ۱۰. قرارداد مرز خوب

### ۱۰.۱ Contract of a Good Boundary

مرز سرویس **خوب** وقتی:

| # | قرارداد | تست |
|---|---------|-----|
| 1 | **Single Business Capability** (یا Context واحد) | Glossary یکپارچه |
| 2 | **Autonomous Data** | بدون FK به Table دیگر |
| 3 | **Independent Deploy** | ۹۰٪+ Deploy بدون دیگری |
| 4 | **Stable Published Interface** | Versioned API/Event |
| 5 | **Team Ownership** | یک Stream Team |
| 6 | **Failure Isolation** | Down شدن، بقیه Degrade |
| 7 | **Observable Contract** | SLO per API |
| 8 | **Minimal Sync Chain** | ≤ 2–3 Sync hop برای Use Case اصلی |
| 9 | **No Circular Dependency** | DAG در Context Map |
| 10 | **Replaceable** | بتوانید Rewrite بدون کل سیستم |

### ۱۰.۲ Interface Design at Boundary

- **Commands** برای Action (PlaceOrder)
- **Queries** برای Read (GetProduct)
- **Events** برای Fact (OrderPlaced)
- DTO مخصوص Boundary — Domain Entity leak نکنید

```json
// Published Event — Order Context
{
  "eventType": "OrderPlaced",
  "orderId": "ord-42",
  "customerId": "cust-1",
  "lines": [
    { "sku": "BOOK-101", "quantity": 2, "unitPrice": 29.99 }
  ],
  "placedAt": "2026-08-02T10:00:00Z"
}
```

Inventory `unitPrice` snapshot می‌گیرد — Catalog قیمت بعداً عوض شود.

### ۱۰.۳ Red Flags در Review

- «فعلاً از Tableشون Join می‌زنیم»
- «بعداً Event می‌ذاریم»
- «Shared Library Domain Model»
- «فقط یک Call دیگه Sync لازمه»

## ۱۱. مثال کار‌شده E-commerce

### ۱۱.۱ Domain Scope

فروشگاه آنلاین: مرور کatalog، سبد، ثبت سفارش، پرداخت، رزرو موجودی، اطلاع‌رسانی.

### ۱۱.۲ Candidate Services

```mermaid
graph TB
 Client[Web/Mobile Client]
 GW[API Gateway]
 CAT[catalog-service]
 ORD[order-service]
 PAY[payment-service]
 INV[inventory-service]
 NOT[notification-service]

 Client --> GW
 GW --> CAT
 GW --> ORD
 ORD --> PAY
 ORD --> INV
 ORD --> NOT
 PAY -.->|PaymentCaptured| ORD
 INV -.->|StockReserved| ORD
```

### ۱۱.۳ Responsibility Matrix

| Service | Owns Data | Key Operations | Events Out |
|---------|-----------|----------------|------------|
| catalog-service | Product, Category, Price List | Search, GetProduct | ProductPriceChanged |
| order-service | Order, OrderLine | PlaceOrder, CancelOrder | OrderPlaced, OrderCancelled |
| payment-service | Payment, Refund | Authorize, Capture, Refund | PaymentCaptured, PaymentFailed |
| inventory-service | Stock, Reservation | Reserve, Release | StockReserved, StockInsufficient |
| notification-service | Template, DeliveryLog | SendEmail (async) | — (consumer) |

### ۱۱.۴ Place Order — Sequence

```mermaid
sequenceDiagram
 participant C as Client
 participant O as order-service
 participant P as payment-service
 participant I as inventory-service
 participant N as notification-service

 C->>O: POST /orders
 O->>O: Validate + persist PLACED
 O->>P: POST /payments (sync or cmd)
 alt payment OK
 P->>O: PaymentCaptured
 O->>I: ReserveStock
 alt stock OK
 I->>O: StockReserved
 O->>O: CONFIRMED
 O->>N: OrderConfirmed (async)
 O->>C: 201 Order
 else stock fail
 I->>O: StockInsufficient
 O->>P: Refund (compensate)
 O->>C: 409 / retry
 end
 else payment fail
 P->>O: PaymentFailed
 O->>C: 402
 end
```

### ۱۱.۵ Trade-offs این Cut

| تصمیم | مزیت | هزینه |
|-------|------|-------|
| Price snapshot در OrderLine | Catalog مستقل | Duplication |
| Sync Payment | UX فوری | Coupling Latency |
| Async Notification | Resilience | تأخیر Email |
| inventory جدا | Scale انبار | Saga Complexity |

### ۱۱.۶ چه چیزی عمداً Merge نشد

- **Cart**: می‌تواند Client-side + BFF؛ سرویس جدا اگر Multi-device sync لازم
- **Customer Profile**: اگر ساده، داخل order یا catalog با ID ref؛ CRM بزرگ → customer-service

### ۱۱.۷ Wrong Cut مثال

```
# غلط
sql-service → همه Query
business-rules-service → همه Rule
```

همه Use Case از دو سرویس عبور → God + Layer Anti-pattern.

## ۱۲. چک‌لیست و Workshop عملی

### ۱۲.۱ Event Storming Lite (۲–۴ ساعت)

1. Domain Event بنویسید (نارنجی): OrderPlaced، PaymentCaptured، ...
2. Command (آبی): PlaceOrder، CapturePayment
3. Aggregate (زرد): Order، Payment
4. Boundary (خط): Context
5. External System (صورتی): PSP، ERP

خروجی: Candidate Services + Context Map.

### ۱۲.۲ Pre-Extract Checklist

- [ ] Capability Map تایید Business
- [ ] Glossary per Context
- [ ] Table Ownership Document
- [ ] No circular Sync dependency
- [ ] Saga sketch for cross-service flow
- [ ] SLO draft per service
- [ ] Team assignment
- [ ] Strangler route plan

### ۱۲.۳ سوالات Review Architecture

1. اگر payment-service down شود، catalog browse کار می‌کند؟
2. آخرین Deploy مستقل کی بود؟
3. کدام دو سرویس همیشه با هم Release می‌شوند؟ (باید Merge یا Fix Coupling)
4. کدام Shared Table هنوز مانده؟

## ۱۳. تمرین‌ها

### تمرین ۱

Monolith با Module: Web، Reports، Orders، Products. سه Service Boundary پیشنهاد دهید.

### تمرین ۲

«User Service» با Login، Profile، Order History، Loyalty Points — God Service است؟ چ how Split؟

### تمرین ۳

Place Order بدون Sync Payment — Event-only طراحی کنید؛ UX چه تغییر می‌کند؟

### تمرین ۴

Contract of Good Boundary را برای `inventory-service` Score 0–10 بدهید (فرض: Shared `products` table هنوز).

<details>
<summary>راهنمای کوتاه</summary>

**۱**: catalog (Products)، order (Orders)، reporting (Read models) — Reports از Events.

**۲**: بله — Split: auth (Generic)، customer-profile، order (history via API)، loyalty Context.

**۳**: «سفارش ثبت شد؛ پرداخت در حال پردازش» — Polling/Webhook.

**۴**: Score پایین تا Table جدا شود — Data Ownership نقض.

</details>

## ۱۴. جمع‌بندی

تجزیه موفق: **Business Capability** + **Bounded Context** + **Volatility** + **Data Ownership**. Layer، Technology و Entity CRUD Anti-Pattern‌اند. اندازه سرویس را با Cohesion و Cognitive Load بسنجید، نه LOC. **God Service** را با Context Map ببرید. **Contract of Good Boundary** قبل Extract الزامی است. E-commerce مثال: catalog، order، payment، inventory با Snapshot، Saga و Event.

مرز ضعیف را زود Merge کنید؛ مرز درست را با Strangler Extract.

## ۱۵. خروجی پایان فصل

- Capability Map و Service Map Draft دارید；
- God Service و Wrong Cut را در سیستم خود شناسایی می‌کنید；
- Place Order E-commerce را Cross-service توضیح می‌دهید；
- آمادهٔ [فصل ۶: ارتباط هم‌زمان REST، gRPC و GraphQL](06-synchronous-communication-rest-grpc-graphql.md) هستید.

---

**قبلی:** [DDD و Bounded Context](04-ddd-bounded-contexts-and-ubiquitous-language.md)  
**بعدی:** [ارتباط هم‌زمان: REST، gRPC و GraphQL](06-synchronous-communication-rest-grpc-graphql.md)
