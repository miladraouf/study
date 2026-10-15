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

# ۰۶ — ارتباط هم‌زمان: REST، gRPC و GraphQL

در معماری **Microservices (ریزسرویس‌ها)**، بسیاری از تعاملات بین سرویس‌ها و Client (کلاینت) به‌صورت **Synchronous (هم‌زمان)** انجام می‌شود: فراخوان‌کننده منتظر پاسخ می‌ماند. این فصل اصول **REST (Representational State Transfer)**، **gRPC (Google Remote Procedure Call)** و **GraphQL** را برای ارتباط سرویس‌به‌سرویس و Client مقایسه می‌کند؛ Anti-Pattern (الگوی اشتباه)های Chatty (پرحرف) را نشان می‌دهد؛ و Timeout (مهلت زمانی)، **Correlation ID (شناسهٔ همبستگی)** و مرزهای درست استفاده از Sync را آموزش می‌دهد.

## فهرست مطالب

1. [نقش ارتباط هم‌زمان در Microservices](#نقش-ارتباط-هم‌زمان-در-microservices)
2. [REST: اصول و طراحی Resource](#rest-اصول-و-طراحی-resource)
3. [Status Code و قرارداد HTTP](#status-code-و-قرارداد-http)
4. [طراحی Endpoint و Pagination](#طراحی-endpoint-و-pagination)
5. [gRPC: مزایا، معایب و کاربرد](#grpc-مزایا-معایب-و-کاربرد)
6. [GraphQL و BFF](#graphql-و-bff)
7. [Anti-Pattern Chatty و N+1](#anti-pattern-chatty-و-n1)
8. [Timeout، Retry و Correlation ID](#timeout-retry-و-correlation-id)
9. [چه زمانی Sync اشتباه است](#چه-زمانی-sync-اشتباه-است)
10. [سناریوی عملی: سفارش و موجودی](#سناریوی-عملی-سفارش-و-موجودی)
11. [اشتباهات رایج](#اشتباهات-رایج)
12. [تمرین‌ها](#تمرین‌ها)
13. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

پس از مطالعهٔ این فصل باید بتوانید:

- اصول REST را برای طراحی **Resource (منبع)** و **Endpoint (نقطهٔ پایانی)** در سرویس‌ها به‌کار ببرید.
- **Status Code (کد وضعیت)** HTTP را با انضباط انتخاب کنید و قرارداد خطا را یکدست کنید.
- Trade-off بین REST، gRPC و GraphQL را برای سناریوهای مختلف توضیح دهید.
- Anti-Pattern Chatty و زنجیرهٔ Sync طولانی را تشخیص دهید.
- Timeout، Correlation ID و اصول اولیهٔ Retry را در مسیر درخواست جای دهید.
- تشخیص دهید چه زمانی Sync مناسب است و چه زمانی باید به Async (ناهم‌زمان) مهاجرت کنید.

## پیش‌نیاز

- [فصل ۰۵ — استراتژی‌های تجزیه و مرز سرویس](05-decomposition-strategies-and-service-boundaries.md): مرز سرویس و Bounded Context (زمینهٔ محدود) باید قبل از طراحی API مشخص باشد.
- آشنایی پایه با HTTP، JSON و مفهوم Client/Server.

---

## نقش ارتباط هم‌زمان در Microservices

**Synchronous Communication (ارتباط هم‌زمان)** یعنی سرویس A درخواست را به B می‌فرستد و تا دریافت **Response (پاسخ)** یا Timeout مسدود می‌ماند. مدل ذهنی ساده است: «سؤال بپرس، جواب بگیر.»

```mermaid
sequenceDiagram
 participant C as Client
 participant O as Order Service
 participant I as Inventory Service
 C->>O: POST /orders
 O->>I: GET /inventory/{sku}
 I-->>O: 200 OK {available: 5}
 O-->>C: 201 Created
```

مزایا:

- جریان کنترل خطی و قابل فهم برای Developer (توسعه‌دهنده).
- پاسخ فوری برای Query (پرس‌وجو)هایی که کاربر منتظر نتیجه است.
- ابزار Debug (اشکال‌زدایی) و Trace (ردگیری) ساده‌تر نسبت به پیام Async.

معایب:

- **Coupling (جفت‌شدگی)** زمانی: A به در دسترس بودن B وابسته است.
- **Latency (تأخیر)** زنجیره‌ای: مجموع تأخیر همهٔ hopها.
- **Availability (دسترس‌پذیری)** ضربی: اگر هر hop ۹۹٪ باشد، سه hop ≈ ۹۷٪.
- مقیاس‌پذیری محدودتر در Peak (اوج بار) نسبت به Queue (صف).

| سبک | پروتکل معمول | قرارداد | کاربرد رایج |
|-----|-------------|---------|-------------|
| REST | HTTP/1.1 یا HTTP/2 | JSON + OpenAPI | API عمومی، CRUD (ایجاد/خواندن/به‌روز/حذف) |
| gRPC | HTTP/2 | Protobuf (Protocol Buffers) | ارتباط داخلی سرویس‌به‌سرویس با کارایی بالا |
| GraphQL | HTTP POST | Schema (طرحواره) GraphQL | BFF و Clientهای متنوع با Query انعطاف‌پذیر |

---

## REST: اصول و طراحی Resource

**REST** سبکی معماری است، نه فقط «HTTP + JSON». هستهٔ آن **Resource** است: موجودیت قابل نام‌گذاری که با URI (شناسهٔ یکتا) نشان داده می‌شود.

### اصول کلیدی REST

1. **Stateless (بدون حالت)**: هر Request باید تمام Context (زمینه) لازم را داشته باشد؛ سرور Session (نشست) مخفی بین درخواست‌ها نگه نمی‌دارد.
2. **Uniform Interface (رابط یکنواخت)**: از Verbهای HTTP استاندارد استفاده کنید؛ معنای عملیات از Method بیاید، نه از Path اختراعی.
3. **Resource-Oriented (منبع‌محور)**: URL نام Resource باشد، نه عملیات.
4. **Representation (بازنمایی)**: JSON، XML یا فرمت دیگر؛ Resource و Representation جدا هستند.
5. **Hypermedia (اختیاری ولی ارزشمند)**: لینک‌های `_links` برای کشف API بعدی.

### طراحی URI

**درست:**

```text
GET    /orders
GET    /orders/{orderId}
POST   /orders
PATCH  /orders/{orderId}
GET    /orders/{orderId}/items
GET    /customers/{customerId}/orders
```

**نادرست:**

```text
POST   /createOrder
GET    /getOrderById?id=123
POST   /orders/delete/123
GET    /orders/updateStatus
```

قواعد عملی:

- اسم جمع برای Collection (مجموعه): `/orders` نه `/order`.
- شناسه در Path برای Resource تکی: `/orders/abc-123`.
- فیلتر و Sort (مرتب‌سازی) در Query String: `/orders?status=pending&sort=-createdAt`.
- نسخه در Header یا Path (فصل ۸): `/v1/orders` یا Header `Accept-Version`.

### Request و Response نمونه

```http
POST /orders HTTP/1.1
Host: order-service.internal
Content-Type: application/json
X-Correlation-Id: 7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

{
  "customerId": "cust-42",
  "items": [
    {"sku": "SKU-1001", "quantity": 2},
    {"sku": "SKU-2003", "quantity": 1}
  ],
  "shippingAddress": {
    "city": "Tehran",
    "postalCode": "1234567890"
  }
}
```

```http
HTTP/1.1 201 Created
Location: /orders/ord-98765
Content-Type: application/json
X-Correlation-Id: 7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f

{
  "orderId": "ord-98765",
  "status": "PENDING_PAYMENT",
  "totalAmount": 450000,
  "currency": "IRR",
  "createdAt": "2026-08-02T14:30:00Z"
}
```

### Idempotency (یک‌بار‌اجرایی منطقی) در REST

| Method | Idempotent | Safe (بی‌خطر) | توضیح |
|--------|------------|---------------|-------|
| GET | بله | بله | فقط خواندن |
| PUT | بله | خیر | جایگزینی کامل Resource |
| PATCH | معمولاً بله | خیر | به‌روزرسانی جزئی؛ طراحی مهم است |
| POST | خیر | خیر | ایجاد؛ تکرار ممکن است Resource دوباره بسازد |
| DELETE | بله | خیر | حذف دوباره ممکن است 404 برگرداند |

برای POST غیر Idempotent از **Idempotency-Key (کلید یک‌بار‌اجرایی)** در Header استفاده کنید:

```http
POST /payments HTTP/1.1
Idempotency-Key: pay-req-20260802-001
```

---

## Status Code و قرارداد HTTP

انضباط در **Status Code** قرارداد بین سرویس‌ها و Client را پایدار می‌کند. هر سرویس نباید «زبان خطای» خصوصی اختراع کند مگر در Body استاندارد.

### دسته‌بندی‌های اصلی

| محدوده | معنی | مثال‌های رایج |
|--------|------|---------------|
| 2xx | موفقیت | 200 OK، 201 Created، 204 No Content |
| 3xx | هدایت | 301 Moved، 304 Not Modified |
| 4xx | خطای Client | 400 Bad Request، 401 Unauthorized، 403 Forbidden، 404 Not Found، 409 Conflict، 422 Unprocessable Entity، 429 Too Many Requests |
| 5xx | خطای Server | 500 Internal Server Error، 502 Bad Gateway، 503 Service Unavailable، 504 Gateway Timeout |

### قواعد انتخاب

- **400**: JSON نامعتبر، فیلد اجباری غایب، نوع داده اشتباه.
- **401**: احراز هویت انجام نشده یا Token (توکن) نامعتبر.
- **403**: احراز هویت شده ولی مجوز ندارد.
- **404**: Resource وجود ندارد (نه «خطای داخلی پنهان»).
- **409**: تضاد وضعیت؛ مثلاً موجودی کافی نیست یا نسخهٔ Optimistic Lock (قفل خوش‌بینانه) قدیمی است.
- **422**: JSON معتبر ولی قوانین کسب‌وکار نقض شده.
- **429**: Rate Limit (محدودیت نرخ)؛ Header `Retry-After` بدهید.
- **503**: سرویس موقتاً overload یا در Maintenance (نگهداری)؛ با Retry منطقی.

### قالب خطای یکدست (Problem Details)

RFC 7807 الگوی `application/problem+json` را پیشنهاد می‌دهد:

```json
{
  "type": "https://api.example.com/errors/insufficient-inventory",
  "title": "Insufficient inventory",
  "status": 409,
  "detail": "SKU SKU-1001 has only 1 unit available, requested 2",
  "instance": "/orders/ord-98765",
  "correlationId": "7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f",
  "sku": "SKU-1001",
  "available": 1,
  "requested": 2
}
```

مزایا:

- Client و Human (انسان) هر دو می‌فهمند.
- `correlationId` برای Log و Trace یکسان است.
- Extension Fieldها جزئیات Domain را بدون Status Code اختراعی منتقل می‌کنند.

---

## طراحی Endpoint و Pagination

### فیلتر، Sort و Projection

```http
GET /orders?status=SHIPPED&customerId=cust-42&sort=-createdAt&fields=orderId,status,totalAmount
```

- فیلتر روی فیلدهای Index (ایندکس)شده.
- Sort محدود به فیلدهای مجاز (جلوگیری از DoS (انکار سرویس) روی DB).
- Projection (`fields`) برای کاهش Payload (بار داده).

### Pagination (صفحه‌بندی)

**Offset/Limit** — ساده ولی برای Dataset (مجموعه‌داده) بزرگ کند:

```http
GET /orders?offset=100&limit=20
```

```json
{
  "items": [...],
  "pagination": {
    "offset": 100,
    "limit": 20,
    "total": 5432
  }
}
```

**Cursor-Based** — پایدارتر برای Real-Time Feed:

```http
GET /orders?cursor=eyJpZCI6Im9yZC0xMjMifQ&limit=20
```

```json
{
  "items": [...],
  "pagination": {
    "nextCursor": "eyJpZCI6Im9yZC0xNDUifQ",
    "hasMore": true
  }
}
```

### HATEOAS (Hypermedia as the Engine of Application State)

```json
{
  "orderId": "ord-98765",
  "status": "PENDING_PAYMENT",
  "_links": {
    "self": {"href": "/orders/ord-98765"},
    "cancel": {"href": "/orders/ord-98765/cancel", "method": "POST"},
    "pay": {"href": "/payments", "method": "POST"}
  }
}
```

در Microservices داخلی HATEOAS کمتر رایج است؛ برای API عمومی ارزش دارد.

---

## gRPC: مزایا، معایب و کاربرد

**gRPC** فریم‌ورک RPC مبتنی بر HTTP/2 و **Protobuf** است. قرارداد در فایل `.proto` تعریف می‌شود و Stub (کد سمت Client/Server) تولید می‌شود.

### فایل Proto نمونه

```protobuf
syntax = "proto3";

package inventory.v1;

service InventoryService {
  rpc GetStock(GetStockRequest) returns (GetStockResponse);
  rpc ReserveStock(ReserveStockRequest) returns (ReserveStockResponse);
}

message GetStockRequest {
  string sku = 1;
}

message GetStockResponse {
  string sku = 1;
  int32 available = 2;
  int32 reserved = 3;
}

message ReserveStockRequest {
  string order_id = 1;
  repeated StockItem items = 2;
}

message StockItem {
  string sku = 1;
  int32 quantity = 2;
}

message ReserveStockResponse {
  bool success = 1;
  string reservation_id = 2;
}
```

### انواع RPC در gRPC

| نوع | توضیح | مثال |
|-----|-------|------|
| Unary | یک Request، یک Response | GetStock |
| Server Streaming | یک Request، Stream Response | دانلود Log |
| Client Streaming | Stream Request، یک Response | آپلود Batch |
| Bidirectional Streaming | Stream دوطرفه | Chat، Replication |

### مزایا

- **Performance (کارایی)**: Protobuf فشرده‌تر از JSON؛ HTTP/2 Multiplexing (تسهیم).
- **Contract-First (قرارداد-اول)**: `.proto` منبع حقیقت؛ Code Generation (تولید کد).
- **Strong Typing (نوع‌دهی قوی)**: خطاهای Compile-Time (زمان کامپایل).
- **Deadline/Timeout** built-in در Metadata.

### معایب

- مرورگر مستقیم gRPC-web نیاز دارد؛ برای API عمومی Browser کمتر مناسب.
- Debug با `curl` سخت‌تر از REST JSON.
- نیاز به Toolchain (Protobuf Compiler، Plugin).
- Evolvability (قابلیت تکامل) Schema نیازمند Discipline (انضباط) در فیلد numbering.

### Status Code در gRPC

gRPC از کدهای خاص خودش استفاده می‌کند که به HTTP نگاشت می‌شوند:

| gRPC Code | HTTP معادل | معنی |
|-----------|------------|------|
| OK | 200 | موفق |
| INVALID_ARGUMENT | 400 | ورودی نامعتبر |
| NOT_FOUND | 404 | یافت نشد |
| ALREADY_EXISTS | 409 | تکراری |
| DEADLINE_EXCEEDED | 504 | Timeout |
| UNAVAILABLE | 503 | سرویس در دسترس نیست |

### چه زمانی gRPC؟

- ارتباط **داخلی** بین سرویس‌های Backend با Throughput (توان عملیاتی) بالا.
- Streaming Real-Time.
- تیم‌هایی که Contract و Codegen را می‌پذیرند.

---

## GraphQL و BFF

**GraphQL** زبان Query و Runtime برای API است که Client دقیقاً فیلدهای لازم را درخواست می‌کند. Over-fetching (واکشی اضافه) و Under-fetching (واکشی ناکافی) REST را هدف می‌گیرد.

### Query نمونه

```graphql
query OrderDetails($orderId: ID!) {
  order(id: $orderId) {
    orderId
    status
    totalAmount
    customer {
      name
      email
    }
    items {
      sku
      productName
      quantity
      unitPrice
    }
  }
}
```

### BFF (Backend for Frontend)

**BFF** لایه‌ای بین Client (Web، Mobile، Admin) و Microservices است. GraphQL اغلب در BFF قرار می‌گیرد، نه در هر سرویس Domain.

```mermaid
flowchart LR
 subgraph clients [Clients]
   Web[Web App]
   Mobile[Mobile App]
 end
 subgraph bff [BFF Layer]
   WebBFF[Web BFF GraphQL]
   MobileBFF[Mobile BFF GraphQL]
 end
 subgraph services [Domain Services]
   Order[Order Service]
   Catalog[Catalog Service]
   Customer[Customer Service]
 end
 Web --> WebBFF
 Mobile --> MobileBFF
 WebBFF --> Order
 WebBFF --> Catalog
 WebBFF --> Customer
 MobileBFF --> Order
 MobileBFF --> Catalog
```

### Use Caseهای GraphQL + BFF

| Use Case | چرا GraphQL |
|----------|-------------|
| صفحهٔ Dashboard با داده از چند سرویس | یک Query، یک Round-Trip |
| Mobile با Payload محدود | فقط فیلدهای لازم |
| تیم Frontend مستقل | Schema مصرف‌کننده |
| Admin Panel پیچیده | Query انعطاف‌پذیر |

### ریسک‌ها و محدودیت‌ها

- **N+1 Query**: Resolver (حل‌کننده) هر فیلد ممکن است HTTP جدا بزند؛ DataLoader لازم است.
- **Caching (کش)**: سخت‌تر از REST با URL یکتا.
- **Rate Limiting**: Query عمیق می‌تواند سنگین باشد؛ Complexity Limit بگذارید.
- **Authorization (مجوز)**: باید Field-Level باشد.
- GraphQL در **همه** سرویس‌های Domain معمولاً Over-Engineering است.

### مقایسهٔ خلاصه REST vs gRPC vs GraphQL

| معیار | REST | gRPC | GraphQL |
|-------|------|------|---------|
| مصرف Browser | عالی | محدود (gRPC-web) | عالی |
| کارایی داخلی | متوسط | عالی | بستگی به BFF |
| انعطاف Client | متوسط | کم | عالی |
| Cache HTTP | عالی | محدود | ضعیف‌تر |
| قرارداد | OpenAPI | Protobuf | Schema GraphQL |
| منحنی یادگیری | پایین | متوسط | متوسط-بالا |

---

## Anti-Pattern Chatty و N+1

### Chatty API

**Chatty (پرحرف)** یعنی انجام کار یک منطقی با ده‌ها Round-Trip (رفت‌وبرگشت) شبکه:

```mermaid
sequenceDiagram
 participant O as Order Service
 participant C as Catalog Service
 O->>C: GET /products/SKU-1001
 C-->>O: 200
 O->>C: GET /products/SKU-2003
 C-->>O: 200
 O->>C: GET /products/SKU-3007
 C-->>O: 200
 Note over O,C: 3 Round-Trip برای 3 SKU
```

**راه‌حل‌ها:**

1. **Batch Endpoint**: `POST /products/batch` با لیست SKU.
2. **Expansion Parameter**: `GET /orders/123?expand=items.product`.
3. **BFF Aggregation (تجمیع)**: یک Query GraphQL.
4. **Cache** محلی با TTL (زمان انقضا) کوتاه.
5. **Async Event** برای دادهٔ کم‌تغییر.

### Sync Chain (زنجیرهٔ هم‌زمان)

```text
Client → Gateway → Order → Inventory → Pricing → Customer → Notification
```

اگر هر hop 50ms باشد، 6 hop = 300ms فقط شبکه (+ پردازش). Availability: 0.99^6 ≈ 94%.

**قاعده:** عمق Sync را محدود کنید (معمولاً ≤ 3 hop برای مسیر بحرانی). بقیه Async یا Cache.

### N+1 در GraphQL

```graphql
query {
  orders {
    items {
      product { name price }
    }
  }
}
```

اگر Resolver برای هر `product` یک HTTP بزند، N+1 رخ می‌دهد. **DataLoader** درخواست‌ها را Batch می‌کند:

```javascript
// مفهومی — DataLoader pattern
const productLoader = new DataLoader(async (skus) => {
  const products = await catalogClient.getProductsBatch(skus);
  return skus.map(sku => products.find(p => p.sku === sku));
});
```

---

## Timeout، Retry و Correlation ID

### Timeout

بدون Timeout، Thread (رشته) یا Connection (اتصال) برای همیشه Block (مسدود) می‌ماند و **Cascading Failure (خرابی آبشاری)** شروع می‌شود.

| لایه | Timeout پیشنهادی (نقطهٔ شروع) |
|------|------------------------------|
| Client → Gateway | 5–30 ثانیه (UX) |
| Gateway → Service | 2–10 ثانیه |
| Service → Service | 500ms–3 ثانیه |
| DB Query | 100ms–1 ثانیه |

**قاعده:** Timeout بیرونی > مجموع Timeoutهای درونی + Buffer.

```yaml
# مثال پیکربندی مفهومی (Spring/Envoy style)
order-service:
  http-client:
    inventory:
      connect-timeout: 200ms
      read-timeout: 800ms
    payment:
      connect-timeout: 500ms
      read-timeout: 3000ms
```

### Correlation ID

**Correlation ID** شناسهٔ یکتایی است که در تمام سرویس‌های یک Request Flow (جریان درخواست) حفظ می‌شود.

```http
GET /inventory/SKU-1001 HTTP/1.1
X-Correlation-Id: 7f3a9c2e-4b1d-4e8a-9f0c-1a2b3c4d5e6f
X-Request-Id: req-20260802-143000-001
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
```

- اگر Client نفرستاد، Gateway یا اولین سرویس تولید کند.
- در Log، Metric و Trace Header را Propagate (منتقل) کنید.
- OpenTelemetry `traceparent` استاندارد مدرن است؛ `X-Correlation-Id` برای سازگاری با سیستم‌های قدیمی.

### Retry (پیش‌نمایش — جزئیات در فصل ۱۰)

Retry فقط برای:

- خطاهای **Transient (گذرا)**: 503، Timeout، Connection Reset.
- عملیات **Idempotent**: GET، PUT با Idempotency-Key.

Retry برای POST پرداخت بدون Idempotency خطرناک است.

```python
# مفهومی — retry با backoff
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=0.2, max=2),
    retry=retry_if_exception_type(TransientError)
)
def get_inventory(sku: str) -> Inventory:
    return http.get(f"/inventory/{sku}", timeout=0.8)
```

---

## چه زمانی Sync اشتباه است

### Sync مناسب است وقتی:

- کاربر یا سرویس فراخوان‌کننده **فوراً** به نتیجه نیاز دارد.
- Query Read-Only با Latency پایین.
- تراکنش کوتاه با حداکثر 1–2 وابستگی Sync.
- حجم پایین و Predictable (قابل پیش‌بینی).

### Sync اشتباه است وقتی:

- Side Effect (اثر جانبی) زیاد و Slow Operation (عملیات کند): ارسال Email، تولید PDF، پردازش تصویر.
- Fan-Out (پخش) به ده‌ها سرویس برای یک Event.
- Peak Traffic که Sync Chain را Saturate (اشباع) می‌کند.
- نیاز به **Eventual Consistency (سازگاری نهایی)** و کاربر می‌تواند «در حال پردازش» ببیند.
- Long-Running Workflow (گردش‌کار طولانی): Saga با Async (فصل ۹).

### Decision Matrix (ماتریس تصمیم)

| سناریو | Sync | Async |
|--------|------|-------|
| «موجودی الان چقدر است؟» | ✓ | |
| «سفارش ثبت شد؛ ایمیل بفرست» | | ✓ |
| «پرداخت انجام شد؟» | ✓ (کوتاه) | ✓ (Webhook) |
| «گزارش ماهانه بساز» | | ✓ |
| «همه سرویس‌ها Cache را Invalidate کنند» | | ✓ |

---

## سناریوی عملی: سفارش و موجودی

### طراحی REST برای Order Service

```yaml
openapi: 3.0.3
info:
  title: Order Service API
  version: 1.0.0
paths:
  /orders:
    post:
      summary: Create order
      parameters:
        - in: header
          name: Idempotency-Key
          schema:
            type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateOrderRequest'
      responses:
        '201':
          description: Created
        '409':
          description: Insufficient inventory or conflict
        '422':
          description: Business validation failed
  /orders/{orderId}:
    get:
      summary: Get order by ID
      responses:
        '200':
          description: OK
        '404':
          description: Not found
```

### جریان Sync کنترل‌شده

```mermaid
sequenceDiagram
 participant U as User
 participant G as API Gateway
 participant O as Order Service
 participant I as Inventory Service
 participant P as Payment Service
 U->>G: POST /orders
 G->>O: POST /orders (Correlation-Id)
 O->>I: POST /reservations (timeout 800ms)
 alt inventory OK
   I-->>O: 201 reservationId
   O->>P: POST /payments (timeout 3s)
   P-->>O: 201 paymentId
   O-->>G: 201 order
   G-->>U: 201 order
 else inventory fail
   I-->>O: 409 conflict
   O-->>G: 409 problem+json
   G-->>U: 409 problem+json
 end
```

### Checklist طراحی Sync

- [ ] Timeout برای هر hop تعریف شده.
- [ ] Correlation ID در Headerها Propagate می‌شود.
- [ ] Status Code انضباط دارد.
- [ ] POSTهای حساس Idempotency-Key دارند.
- [ ] عمق زنجیره ≤ 3 برای مسیر بحرانی.
- [ ] Batch API برای جلوگیری از Chatty.
- [ ] Fallback یا Degrade Graceful (فصل ۱۰) در نظر گرفته شده.

---

## اشتباهات رایج

### ۱. REST فقط «GET/POST روی هر چیزی»

استفاده از POST برای همهٔ عملیات، Verb در Path (`/getOrder`) و نادیده‌گرفتن Status Code، REST نیست؛ فقط HTTP با عادت بد.

### ۲. gRPC برای API عمومی Browser

بدون gRPC-web و Proxy مناسب، Client وب مستقیم وصل نمی‌شود. REST یا GraphQL در BFF مناسب‌تر است.

### ۳. GraphQL در هر Microservice

هر سرویس Schema GraphQL جدا = Coupling پنهان، N+1 و عملیات سنگین. GraphQL در BFF متمرکز شود.

### ۴. بدون Timeout

«Default بی‌نهایت» Thread Pool را Exhaust (خالی) می‌کند و یک سرویس کند کل سیستم را Down (از کار) می‌اندازد.

### ۵. Retry بی‌حد و حصر روی POST

پرداخت دوبار شارژ می‌شود. Idempotency-Key یا Async با Outbox (فصل ۹).

### ۶. Chatty Microservices

ده سرویس کوچک که برای یک صفحه ۲۰ Request Sync می‌زنند؛ Distributed Monolith شبکه‌ای.

### ۷. 200 OK با خطا در Body

```json
{"success": false, "error": "not found"}
```

Client و Middleware استاندارد گمراه می‌شوند. از 404 واقعی استفاده کنید.

### ۸. نادیده‌گرفتن Versioning

تغییر Breaking (شکننده) بدون Version = Incident (رخداد) در Production. به [فصل ۰۸](08-api-contracts-versioning-and-gateway.md) مراجعه کنید.

---

## تمرین‌ها

### تمرین ۱ — طراحی Resource

برای Domain «کتابخانهٔ آنلاین» Resourceها و Endpointهای REST طراحی کنید: `Book`, `Member`, `Loan`. Method، Path و Status Code هر عملیات را بنویسید.

### تمرین ۲ — Status Code

برای هر سناریو Status Code مناسب انتخاب کنید:

1. JSON syntax error
2. کاربر لاگین نیست
3. SKU وجود ندارد
4. موجودی کافی نیست
5. DB Down موقت

### تمرین ۳ — Chatty vs Batch

سرویس Order به 50 SKU نیاز دارد. REST Chatty را با Batch Endpoint بازطراحی کنید. Latency تقریبی را با 20ms RTT (Round-Trip Time) مقایسه کنید.

### تمرین ۴ — انتخاب REST/gRPC/GraphQL

برای هر مورد یکی را انتخاب و توجیه کنید:

1. API عمومی Partner (شریک تجاری)
2. ارتباط داخلی Order ↔ Inventory (10k RPS)
3. اپ Mobile با صفحات پیچیده
4. Streaming Log از Agentها

### تمرین ۵ — Correlation ID

Sequence Diagram بکشید که Correlation ID از Mobile App تا سه سرویس و Log متمرکز Propagate شود.

### تمرین ۶ — Sync یا Async

«کاربر ثبت‌نام کرد؛ پروفایل بساز، Welcome Email بفرست، Analytics ثبت کن، CRM به‌روز کن.» کدام بخش Sync و کدام Async؟

---

## جمع‌بندی

ارتباط **Synchronous** سنگ‌بنای تعامل فوری در Microservices است، اما هزینهٔ **Coupling زمانی**، **Latency زنجیره‌ای** و **Availability ضربی** دارد. **REST** با Resource، Verb استاندارد و Status Code انضباط‌یافته، پایهٔ API عمومی و CRUD است. **gRPC** با Protobuf و HTTP/2 برای ارتباط داخلی پرکارایی مناسب است. **GraphQL** در لایهٔ **BFF** Over-fetching را حل می‌کند، نه در هر سرویس Domain.

Anti-Pattern **Chatty** و زنجیرهٔ Sync عمیق را با Batch، BFF، Cache و Async بشکنید. **Timeout** و **Correlation ID** پیش‌فرض طراحی‌اند. Retry فقط Idempotent و Transient. وقتی Side Effect زیاد، Workflow طولانی یا Peak سنگین دارید، به [فصل ۰۷](07-asynchronous-messaging-events-and-brokers.md) بروید.

## خروجی پایان فصل

پس از این فصل باید بتوانید:

- API REST منبع‌محور با Status Code و خطای استاندارد طراحی کنید.
- Trade-off REST، gRPC و GraphQL را برای یک Use Case توضیح دهید.
- Chatty و N+1 را تشخیص و رفع کنید.
- Timeout و Correlation ID را در Headerهای HTTP پیاده کنید.
- تصمیم Sync در برابر Async را با دلیل مستند کنید.

---

**قبلی:** [فصل ۰۵ — استراتژی‌های تجزیه و مرز سرویس](05-decomposition-strategies-and-service-boundaries.md)

**بعدی:** [فصل ۰۷ — پیام‌رسانی ناهم‌زمان، Event و Broker](07-asynchronous-messaging-events-and-brokers.md)
