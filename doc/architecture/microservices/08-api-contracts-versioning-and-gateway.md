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

# ۰۸ — قرارداد API، Versioning و API Gateway

Microservices بدون **API Contract (قرارداد API)** پایدار، به سرعت به Coupling (جفت‌شدگی) شکننده و Incident (رخداد) Production تبدیل می‌شوند. این فصل **OpenAPI** و **Protobuf (Protocol Buffers)** را به‌عنوان منبع حقیقت قرارداد معرفی می‌کند؛ **Consumer-Driven Contract (قرارداد مصرف‌کننده‌محور)** را آموزش می‌دهد؛ استراتژی‌های **Versioning (نسخه‌بندی)** و **Backwards Compatibility (سازگاری پس‌رو)** را مقایسه می‌کند؛ و نقش **API Gateway (دروازهٔ API)**، **BFF (Backend for Frontend)** و کنترل‌های Edge (لبه) مثل Rate Limiting (محدودیت نرخ) و Auth (احراز هویت) را روشن می‌سازد.

## فهرست مطالب

1. [چرا قرارداد API مهم است](#چرا-قرارداد-api-مهم-است)
2. [OpenAPI برای REST](#openapi-برای-rest)
3. [Protobuf و gRPC Contract](#protobuf-و-grpc-contract)
4. [Consumer-Driven Contracts](#consumer-driven-contracts)
5. [استراتژی‌های Versioning](#استراتژی‌های-versioning)
6. [Backwards Compatibility](#backwards-compatibility)
7. [API Gateway: مسئولیت‌ها](#api-gateway-مسئولیت‌ها)
8. [Anti-Pattern: God Gateway](#anti-pattern-god-gateway)
9. [BFF و تفکیک از Gateway](#bff-و-تفکیک-از-gateway)
10. [Rate Limiting و Auth در Edge](#rate-limiting-و-auth-در-edge)
11. [سناریوی عملی](#سناریوی-عملی)
12. [اشتباهات رایج](#اشتباهات-رایج)
13. [تمرین‌ها](#تمرین‌ها)
14. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

پس از مطالعهٔ این فصل باید بتوانید:

- قرارداد OpenAPI و Protobuf را به‌عنوان Artifact (مصنوعه) قابل Version و Test بنویسید.
- Consumer-Driven Contract Testing را در CI (یکپارچه‌سازی مداوم) توضیح دهید.
- URI، Header و Payload Versioning را با Trade-off انتخاب کنید.
- تغییر Breaking (شکننده) را تشخیص و از آن اجتناب کنید.
- مسئولیت‌های API Gateway را از Business Logic جدا کنید.
- Anti-Pattern God Gateway را بشناسید.
- BFF را از Gateway عمومی تفکیک کنید.

## پیش‌نیاز

- [فصل ۰۷ — پیام‌رسانی ناهم‌زمان، Event و Broker](07-asynchronous-messaging-events-and-brokers.md)
- [فصل ۰۶ — ارتباط هم‌زمان](06-synchronous-communication-rest-grpc-graphql.md): REST، gRPC، Status Code.

---

## چرا قرارداد API مهم است

در Monolith (یک‌پارچه)، Compile-Time (زمان کامپایل) مرز Contract را enforce (اجرا) می‌کند. در Microservices، Contract **شبکه‌ای** است:

```mermaid
flowchart LR
 Order[Order Service v2] -->|HTTP| Inventory[Inventory Service v1]
 Order -->|Event| Notification[Notification v3]
 Mobile[Mobile App v1.4] --> Gateway[API Gateway]
 Gateway --> Order
```

بدون Contract صریح:

- تغییر فیلد JSON → Client ناشناخته Down.
- Event Schema عوض → Consumer Silent Fail (شکست خاموش).
- «فقط یک فیلد اضافه کردیم» → Breaking برای Client strict.

**Contract** شامل:

- Endpoint/Method/RPC
- Request/Response Schema
- Status/Code خطا
- Versioning Policy (سیاست نسخه‌بندی)
- SLA (توافق سطح سرویس) و Deprecation (منسوخ‌سازی)

---

## OpenAPI برای REST

**OpenAPI** (formerly Swagger) استاندارد de facto برای REST است.

### ساختار پایه

```yaml
openapi: 3.0.3
info:
  title: Order Service API
  version: 1.2.0
  description: Order management for e-commerce platform
servers:
  - url: https://api.example.com/v1
    description: Production
  - url: https://staging-api.example.com/v1
    description: Staging
paths:
  /orders/{orderId}:
    get:
      operationId: getOrderById
      summary: Retrieve order by ID
      parameters:
        - name: orderId
          in: path
          required: true
          schema:
            type: string
            format: uuid
        - name: X-Request-Id
          in: header
          schema:
            type: string
      responses:
        '200':
          description: Order found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Order'
        '404':
          description: Order not found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
components:
  schemas:
    Order:
      type: object
      required:
        - orderId
        - status
        - createdAt
      properties:
        orderId:
          type: string
          format: uuid
        status:
          type: string
          enum: [PENDING, PAID, SHIPPED, CANCELLED]
        totalAmount:
          type: integer
          format: int64
        createdAt:
          type: string
          format: date-time
    ProblemDetail:
      type: object
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
```

### Contract-First vs Code-First

| رویکرد | مزیت | معایب |
|--------|------|-------|
| Contract-First | Review قبل از کد؛ Mock Client | نیاز به Discipline |
| Code-First | سرعت اولیه | Spec drift (انحراف) |

**پیشنهاد Microservices:** Contract-First برای API بین تیم‌ها.

### Artifact Pipeline

```text
openapi.yaml → Review → Mock Server → Contract Test → Implement → Publish to Portal
```

ابزارها: Spectral (Lint)، Prism (Mock)، openapi-generator (Stub).

---

## Protobuf و gRPC Contract

برای gRPC، `.proto` قرارداد است:

```protobuf
syntax = "proto3";

package order.v1;

option java_package = "com.example.order.v1";

service OrderService {
  rpc GetOrder(GetOrderRequest) returns (GetOrderResponse);
  rpc CreateOrder(CreateOrderRequest) returns (CreateOrderResponse);
}

message GetOrderRequest {
  string order_id = 1;
}

message GetOrderResponse {
  Order order = 1;
}

message Order {
  string order_id = 1;
  OrderStatus status = 2;
  int64 total_amount = 3;
  google.protobuf.Timestamp created_at = 4;
}

enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED = 0;
  ORDER_STATUS_PENDING = 1;
  ORDER_STATUS_PAID = 2;
  ORDER_STATUS_SHIPPED = 3;
}

message CreateOrderRequest {
  string customer_id = 1;
  repeated OrderItem items = 2;
}

message OrderItem {
  string sku = 1;
  int32 quantity = 2;
}

message CreateOrderResponse {
  Order order = 1;
}
```

### Versioning در Protobuf

- Package: `order.v1`, `order.v2`
- Field Number هرگز reuse نشود.
- فیلد جدید = optional semantics (proto3 optional یا default).
- `reserved` برای فیلدهای حذف‌شده.

```protobuf
message Order {
  reserved 4;  // formerly legacy_field
  reserved "legacy_field";
  string order_id = 1;
  // ...
}
```

---

## Consumer-Driven Contracts

**Provider (ارائه‌دهنده)** API را Publish می‌کند. **Consumer (مصرف‌کننده)** انتظارات خود را به‌صورت Contract Test ثبت می‌کند.

### Pact (ابزار رایج)

```mermaid
sequenceDiagram
 participant C as Consumer Test
 participant P as Provider
 participant B as Pact Broker
 C->>C: Define expected interaction
 C->>B: Publish consumer contract
 P->>P: Verify against contracts
 P->>B: Publish verification result
 Note over B: Can-I-Deploy check
```

Consumer Test (مفهومی — JavaScript):

```javascript
const { PactV3 } = require('@pact-foundation/pact');

describe('Order API consumer', () => {
  const provider = new PactV3({
    consumer: 'MobileApp',
    provider: 'OrderService',
  });

  it('gets order by id', async () => {
    await provider
      .given('order ord-123 exists')
      .uponReceiving('a request for order ord-123')
      .withRequest({
        method: 'GET',
        path: '/orders/ord-123',
        headers: { Accept: 'application/json' },
      })
      .willRespondWith({
        status: 200,
        body: {
          orderId: 'ord-123',
          status: 'PAID',
        },
      });

    await provider.executeTest(async (mockServer) => {
      const order = await orderClient.getOrder('ord-123', mockServer.url);
      expect(order.status).toBe('PAID');
    });
  });
});
```

Provider Verification:

```bash
pact-verifier \
  --provider-base-url http://localhost:8080 \
  --pact-broker-url https://pact.example.com \
  --provider "OrderService"
```

### فواید

- Consumer فقط آنچه نیاز دارد را enforce می‌کند.
- Breaking Change قبل از Deploy کشف می‌شود.
- مستند زنده از رفتار واقعی.

### محدودیت

- فقط Interactionهای Testشده پوشش داده می‌شوند.
- Event Contract نیازمند Schema Registry (Avro/JSON Schema) جدا است.

---

## استراتژی‌های Versioning

### ۱. URI Versioning

```text
GET /v1/orders/{id}
GET /v2/orders/{id}
```

| مزیت | معایب |
|------|-------|
| واضح در Log و Cache | URL duplication |
| آسان برای Client | Resource identity مبهم |

### ۲. Header Versioning

```http
GET /orders/ord-123 HTTP/1.1
Accept: application/vnd.example.order.v2+json
```

یا:

```http
API-Version: 2
```

| مزیت | معایب |
|------|-------|
| URL پایدار | کمتر visible |
| RESTful purist | Client/Proxy باید Header را Handle کند |

### ۳. Payload/Media Type Versioning

```http
Content-Type: application/vnd.example.order+json; version=2
```

### ۴. Query Parameter (کمتر توصیه)

```text
GET /orders/ord-123?version=2
```

### ۵. Parallel Deploy (نسخه هم‌زمان)

```text
order-service-v1.deployment
order-service-v2.deployment
Gateway routes /v1 → v1, /v2 → v2
```

### مقایسه

| استراتژی | سادگی Client | Gateway | Cache | توصیه |
|-----------|-------------|---------|-------|-------|
| URI | ✓✓ | ✓✓ | ✓ | API عمومی |
| Header | ✓ | ✓ | متوسط | API داخلی |
| Parallel Deploy | ✓ | ✓✓ | ✓ | Migration بزرگ |

**سیاست پیشنهادی:** URI یا Header + Deprecation Timeline (جدول زمانی) ۶–۱۲ ماه.

---

## Backwards Compatibility

### تغییرات Safe (سازگار پس‌رو)

- افزودن فیلد **Optional** جدید
- افزودن Endpoint جدید
- افزودن مقدار Enum جدید (اگر Client Unknown را Ignore کند)
- افزودن Response Header

### تغییرات Breaking

- حذف یا Rename فیلد
- تغییر Type فیلد
- تغییر معنای Status Code
- محدود کردن Validation (قبلاً قبول می‌شد، حالا 400)
- حذف Endpoint

### Expand-Contract Pattern

```text
Phase 1 (Expand): v2 alongside v1 — both work
Phase 2 (Migrate): Clients move to v2
Phase 3 (Contract): Remove v1
```

```mermaid
gantt
 title API Deprecation Timeline
 dateFormat YYYY-MM-DD
 section v1
 Active           :2026-01-01, 2026-09-01
 Deprecated       :2026-06-01, 2026-09-01
 Retired          :2026-09-01, 1d
 section v2
 Development      :2026-04-01, 2026-06-01
 Active           :2026-06-01, 2027-01-01
```

### Sunset Header

```http
HTTP/1.1 200 OK
Sunset: Sat, 01 Sep 2026 00:00:00 GMT
Deprecation: true
Link: <https://api.example.com/docs/migration-v2>; rel="successor-version"
```

---

## API Gateway: مسئولیت‌ها

**API Gateway** نقطهٔ ورود واحد Client به Backend Microservices است.

```mermaid
flowchart TB
 Clients[Web / Mobile / Partners]
 GW[API Gateway]
 subgraph backend [Backend Services]
   O[Order]
   C[Catalog]
   U[User]
 end
 Clients --> GW
 GW --> O
 GW --> C
 GW --> U
```

### مسئولیت‌های مناسب Gateway

| مسئولیت | توضیح |
|---------|-------|
| Routing (مسیریابی) | `/orders` → Order Service |
| TLS Termination | HTTPS بیرونی |
| Authentication (احراز هویت) | JWT Validation، API Key |
| Rate Limiting | per Client/IP/Key |
| Request/Response Transform | Header injection، Path rewrite |
| CORS | برای Browser |
| WAF Integration | در لایه Edge |
| Correlation ID | تولید/انتقال |
| Circuit Breaking (پایه) | Route-level (جزئیات فصل ۱۰) |

### Gateway Implementation

- **Managed:** AWS API Gateway، Azure APIM، GCP Apigee
- **Self-hosted:** Kong، NGINX، Envoy، Traefik، KrakenD

پیکربندی Route نمونه (Envoy-style مفهومی):

```yaml
routes:
  - match:
      prefix: /api/orders
    route:
      cluster: order-service
      timeout: 10s
    request_headers_to_add:
      - header:
          key: X-Forwarded-For
          value: "%DOWNSTREAM_REMOTE_ADDRESS%"
```

---

## Anti-Pattern: God Gateway

**God Gateway** وقتی است که Gateway:

- Business Logic (قوانین کسب‌وکار) اجرا می‌کند
- Data Aggregation سنگین انجام می‌دهد
- Transaction State نگه می‌دارد
- به Database سرویس‌ها وصل می‌شود
- تیم فقط یک «تیم Gateway» دارد که همه Featureها را می‌نویسد

```text
❌ Gateway: "if order.total > 1M then call fraud + manager approval + ..."
✓ Fraud Service: منطق Fraud
✓ Gateway: Route + Auth + Rate Limit
```

### علائم God Gateway

- Pull Request (درخواست ادغام) Gateway برای هر Feature کسب‌وکار
- Gateway بزرگ‌تر از سرویس‌های Domain
- Test Gateway پیچیده‌تر از Service
- Deploy Gateway = Deploy کل محصول

### راه‌حل

- Aggregation → **BFF**
- Business Rule → **Domain Service**
- Gateway → **Thin Edge (لبهٔ نازک)**

---

## BFF و تفکیک از Gateway

| | API Gateway | BFF |
|---|-------------|-----|
| مخاطب | همه Clientها / Partner | یک نوع Client (Web/Mobile) |
| منطق | Infrastructure | Presentation/API Composition |
| تعداد | معمولاً 1 (یا per region) | per Frontend |
| GraphQL | معمولاً نه | اغلب بله |

```mermaid
flowchart TB
 Mobile[Mobile App] --> MobileBFF[Mobile BFF]
 Web[Web App] --> WebBFF[Web BFF]
 Partner[Partner API] --> GW[API Gateway]
 MobileBFF --> GW
 WebBFF --> GW
 GW --> Services[Microservices]
 Partner --> GW
```

**Mobile BFF** Payload کوچک؛ **Web BFF** Aggregation بیشتر. **Gateway** Auth و Rate Limit مشترک.

---

## Rate Limiting و Auth در Edge

### Rate Limiting

الگوهای رایج:

| الگوریتم | رفتار |
|----------|-------|
| Fixed Window | N درخواست در دقیقه |
| Sliding Window | نرم‌تر |
| Token Bucket | Burst (انفجار) مجاز |
| Leaky Bucket | نرخ ثابت خروجی |

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 60
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1690981200
```

سطح‌بندی:

- Global: محافظت Backend
- per API Key/Client: SLA Partner
- per User: جلوگیری از Abuse (سوءاستفاده)

### Auth در Edge

```mermaid
sequenceDiagram
 participant C as Client
 participant GW as Gateway
 participant O as Order Service
 C->>GW: Bearer JWT
 GW->>GW: Validate signature, expiry, issuer
 GW->>GW: Extract claims (sub, roles)
 GW->>O: Forward + X-User-Id, X-Scopes
 Note over O: Service-level authorization
```

**Edge Auth:**

- JWT Validation (امضا، Expiry)
- API Key برای Partner
- mTLS (Mutual TLS) برای Machine-to-Machine

**Service Auth:**

- Authorization (مجوز) Domain: «آیا این User مالک Order است؟»
- **Zero Trust:** Service به Gateway اعتماد کлеان نکند؛ Token/Identity را Verify کند ([فصل ۱۲](12-security-identity-and-zero-trust.md)).

---

## سناریوی عملی

### وضعیت

Order Service فیلد `discountCode` را از Optional به Required در v2 تبدیل می‌کند.

### اشتباه (Breaking بدون Version)

```json
// v1 response — بدون discountCode
{"orderId": "ord-1", "status": "PAID"}

// تغییر ناگهانی — Mobile crash
{"orderId": "ord-1", "status": "PAID", "discountCode": null}  // required in code
```

### درست (Expand-Contract)

**v1** — بدون تغییر:

```text
GET /v1/orders/{id}
```

**v2** — Schema جدید:

```yaml
# openapi v2
OrderV2:
  required: [orderId, status, discountCode]
  properties:
    orderId: { type: string }
    status: { type: string }
    discountCode:
      type: string
      nullable: true
```

**Migration:**

1. v2 Deploy با `/v2/orders`
2. Mobile 1.5 → v2 (Contract Test در CI)
3. Sunset v1 در ۹۰ روز
4. Monitor 404/400 on v1

### Gateway Route

```yaml
routes:
  - match: { prefix: /v1/orders }
    route: { cluster: order-service-v1 }
  - match: { prefix: /v2/orders }
    route: { cluster: order-service-v2 }
```

---

## اشتباهات رایج

### ۱. Spec که کسی Update نمی‌کند

Code-First بدون CI Check → Spec غیرواقعی.

### ۲. Breaking Change در Patch Version

Semantic Versioning: `MAJOR.MINOR.PATCH` — Breaking فقط MAJOR.

### ۳. حذف Version بدون Sunset

Partner ناگهان Down.

### ۴. God Gateway

تمام Logic در Lua/Plugin Gateway.

### ۵. BFF مشترک برای Web و Mobile

Coupling Frontendها؛ BFF جدا.

### ۶. Contract Test فقط Provider

بدون Consumer Pact → Consumer شکسته می‌ماند.

### ۷. Enum بدون Unknown Handling

Client قدیمی روی Enum جدید Crash.

### ۸. Rate Limit فقط Global

یک Partner کل سهمیه را می‌خورد.

### ۹. Trust Gateway Headers بدون Verify

`X-User-Id` جعل‌شده از داخل شبکه.

### ۱۰. GraphQL Schema بدون Complexity Limit

Query عمیق Gateway را Down می‌کند.

---

## تمرین‌ها

### تمرین ۱ — OpenAPI

OpenAPI برای `POST /orders` و `GET /orders/{id}` با ProblemDetail بنویسید.

### تمرین ۲ — Breaking یا Safe

تشخیص دهید:

1. افزودن `notes` optional
2. تغییر `totalAmount` از int به string
3. افزودن `CANCELLED` به enum status
4. حذف `customerId` از response

### تمرین ۳ — Versioning Strategy

برای API Partner با 50 Client خارجی URI vs Header را انتخاب و توجیه کنید.

### تمرین ۴ — Gateway vs BFF

Feature «صفحهٔ Checkout» — چه چیزی در Gateway، BFF و Order Service؟

### تمرین ۵ — Pact Flow

Consumer `Inventory` انتظار `OrderCreated` Event با فیلدهای خاص دارد. Contract Test چگونه طراحی می‌شود؟

### تمرین ۶ — Deprecation Plan

Timeline 90 روزه برای Retire `/v1/orders` بنویسید.

---

## جمع‌بندی

**API Contract** با OpenAPI (REST) و Protobuf (gRPC) منبع حقیقت مشترک بین تیم‌هاست. **Consumer-Driven Contracts** شکستن Consumer را قبل از Production می‌گیرد. **Versioning** URI/Header با **Expand-Contract** و **Sunset Header** Migration امن می‌سازد. **Backwards Compatibility** با افزودن Optional، نه حذف ناگهانی.

**API Gateway** Thin Edge برای Route، Auth، Rate Limit و TLS است — نه God Gateway. **BFF** Composition برای Client خاص. Rate Limit و Auth در Edge شروع می‌شود؛ Authorization Domain در Service. فصل بعد [دادهٔ هر سرویس و Saga](09-data-per-service-consistency-and-saga.md) Contract داده را تکمیل می‌کند.

## خروجی پایان فصل

پس از این فصل باید بتوانید:

- OpenAPI/Protobuf Contract بنویسید و در CI Lint/Verify کنید.
- Consumer-Driven Contract Testing را راه بیندازید.
- Versioning و Deprecation Policy تعریف کنید.
- Breaking Change را تشخیص دهید.
- Gateway Thin و BFF جدا طراحی کنید.
- Rate Limiting و Auth Edge را پیکربندی کنید.

---

**قبلی:** [فصل ۰۷ — پیام‌رسانی ناهم‌زمان، Event و Broker](07-asynchronous-messaging-events-and-brokers.md)

**بعدی:** [فصل ۰۹ — دادهٔ هر سرویس، Consistency و Saga](09-data-per-service-consistency-and-saga.md)
