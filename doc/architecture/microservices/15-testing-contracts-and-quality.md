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

# ۱۵. Testing (آزمون)، Contract Test (آزمون قرارداد) و کیفیت

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [چرا Testing در Microservices سخت‌تر است؟](#چرا-testing-در-microservices-سخت‌تر-است)
4. [Test Pyramid (هرم آزمون) برای Microservices](#test-pyramid-هرم-آزمون-برای-microservices)
5. [Unit، Integration و E2E؛ تعادل](#unit-integration-و-e2e-تعادل)
6. [Consumer-Driven Contract Test (Pact-style)](#consumer-driven-contract-test-pact-style)
7. [Testcontainers (ایده و کاربرد)](#testcontainers-ایده-و-کاربرد)
8. [آزمون Saga و Async](#آزمون-saga-و-async)
9. [Flaky E2E Tax (هزینهٔ E2E ناپایدار)](#flaky-e2e-tax-هزینهٔ-e2e-ناپایدار)
10. [Environment Strategy (استراتژی محیط)](#environment-strategy-استراتژی-محیط)
11. [Quality Gate (دروازهٔ کیفیت)](#quality-gate-دروازهٔ-کیفیت)
12. [خطاهای رایج Testing](#خطاهای-رایج-testing)
13. [تمرین‌های عملی](#تمرین‌های-عملی)
14. [جمع‌بندی](#جمع‌بندی)
15. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- **Test Pyramid** را برای Microservices تطبیق و **Unit / Integration / E2E** را متوازن کنید.
- **Consumer-Driven Contract Test** (سبک Pact) را برای جلوگیری از شکستن API پیاده‌سازی کنید.
- **Testcontainers** را برای Integration واقع‌گرا بدون محیط Shared شکننده به‌کار ببرید.
- **Saga** و جریان **Async** را آزمون کنید.
- **Flaky E2E** را تشخیص و **Environment Strategy** مناسب طراحی کنید.
- **Quality Gate** در CI/CD تعریف کنید.

> **اصل:** در Microservices، E2E کامل همهٔ سرویس‌ها **گران و شکننده** است. اعتماد را با **Contract + Integration محلی** بسازید؛ E2E را برای مسیرهای حیاتی و کم نگه دارید.

---

## پیش‌نیازها

- [فصل ۸: قرارداد API و Versioning](08-api-contracts-versioning-and-gateway.md).
- [فصل ۹: Saga و Consistency](09-data-per-service-consistency-and-saga.md).
- [فصل ۱۴: CI/CD و Deploy](14-containers-orchestration-and-deployment.md).

---

## چرا Testing در Microservices سخت‌تر است؟

### Monolith

- یک Process؛ Test Integration در همان JVM/Runtime.
- Database Test یک Schema.
- E2E = راه‌اندازی یک App.

### Microservices

| چالش | پیامد |
|------|-------|
| **Network** | Timeout، Serialization، Partial Failure |
| **چند Repository** | نسخه‌های مختلف در محیط Test |
| **Async** | Timing، Ordering، Idempotency |
| **Data per Service** | Fixture (دادهٔ آزمون) پراکنده |
| **Environment Shared** | Test Parallel شکست می‌خورد |

### Test Diamond (لوزی) — جایگزین هرمی

برخی تیم‌ها Integration/Contract را **پایهٔ پهن** می‌گذارند:

```
        / E2E (کم) \
       /------------\
      /  Contract    \
     /  Integration   \
    /------------------\
   /      Unit (زیاد)   \
  /----------------------\
```

---

## Test Pyramid (هرم آزمون) برای Microservices

### لایه‌ها

```mermaid
pyramid
 title Test Pyramid — Microservices
 "E2E — Journey حیاتی" : 5
 "Integration + Contract — مرز سرویس" : 25
 "Unit — Domain Logic" : 70
```

### Unit Test (آزمون واحد)

- **دامنه:** یک Class/Function؛ Domain Rule، Validation، Mapping.
- **Mock:** Repository، HTTP Client — **نه** Framework شبکه.
- **سرعت:** میلی‌ثانیه؛ هزاران Test در CI.
- **مثال:** محاسبهٔ Discount؛ State Machine Saga.

### Integration Test (آزمون یکپارچگی)

- **دامنه:** سرویس + Dependency واقعی یا Test Double نزدیک — DB، Broker.
- **مرز:** API Handler → Database؛ Message Consumer → DB.
- **Testcontainers:** Postgres، Kafka در Docker.
- **سرعت:** ثانیه.

### Contract Test (آزمون قرارداد)

- **دامنه:** Interface بین Consumer و Provider.
- **Consumer:** «انتظار دارم `GET /orders/1` این JSON را بدهد.»
- **Provider:** «همهٔ Interactionهای Consumer را Verify می‌کنم.»
- **سرعت:** ثانیه؛ بدون Deploy کل سیستم.

### E2E Test (آزمون سراسری)

- **دامنه:** User Journey از UI/API Gateway تا چند سرویس.
- **محیط:** Staging شبیه Production.
- **سرعت:** دقیقه؛ **Flaky**؛ تعداد کم.

---

## Unit، Integration و E2E؛ تعادل

### چه چیزی کجا؟

| رفتار | لایهٔ پیشنهادی |
|-------|----------------|
| Business Rule خالص | Unit |
| SQL Query + Repository | Integration + Testcontainers |
| HTTP Client به سرویس دیگر | Contract (Consumer) |
| Response Schema Provider | Contract (Provider Verify) |
| Login → Order → Pay | E2E (۱–۳ Journey) |
| Retry/Circuit Breaker | Unit + Integration با WireMock |

### Mock بیش از حد

Mock کردن همهٔ Downstream در Unit — **False Confidence (اطمینان کاذب)**. Provider Schema عوض شد؛ Unit سبز، Production قرمز.

**قاعده:** Logic داخلی Mock؛ **Contract** برای مرز خارجی.

### Coverage (پوشش)

Coverage ۸۰٪ **هدف کور** نیست — Domain Critical Path پوشش داده شود. Coverage بالا با Mock بی‌معنی.

### Parallel CI

Unit و Contract **Parallel**؛ Integration با Container Pool؛ E2E **Sequential** یا محدود در Staging.

---

## Consumer-Driven Contract Test (Pact-style)

### ایده

**Consumer (مصرف‌کننده)** انتظاراتش از Provider را به‌صورت **Contract (قرارداد)** می‌نویسد. Provider در CI Contract را Verify می‌کند — **قبل از Deploy**.

```mermaid
sequenceDiagram
 participant C as orders (Consumer)
 participant P as catalog (Provider)
 participant B as Pact Broker

 C->>C: Test با Mock Provider
 C->>B: Publish Contract
 P->>B: Fetch Contracts
 P->>P: Verify against real API
 P->>B: Publish Verification Result
```

### Pact Flow

**Consumer Test (Java مفهومی):**

```java
@Pact(consumer = "orders", provider = "catalog")
public RequestResponsePact getProductPact(PactDslWithProvider builder) {
    return builder
        .given("product 42 exists")
        .uponReceiving("get product by id")
        .path("/products/42")
        .method("GET")
        .willRespondWith()
        .status(200)
        .body(new PactDslJsonBody()
            .stringType("id", "42")
            .stringType("name")
            .numberType("price"))
        .toPact();
}
```

**Provider Verification:**

```bash
./gradlew pactVerify -Dpactbroker.url=https://pact.example.com
```

### Consumer-Driven یعنی چه؟

Consumer نیاز واقعی را تعریف می‌کند — Provider فیلدهای استفاده‌نشده اضافه نمی‌کند (کمتر Breaking). **Negotiation (مذاکره)** در PR اگر Contract conflict.

### Pact Broker

- ذخیره Contract per Version.
- **can-i-deploy** — آیا `orders:2.4.0` با `catalog:1.8.0` سازگار است؟
- Integration با CI Gate — [فصل ۱۴](14-containers-orchestration-and-deployment.md).

### جایگزین‌ها

- **Spring Cloud Contract** — Producer-driven variant.
- **OpenAPI diff** — Breaking Change Detection؛ Consumer expectation کمتر صریح.
- **Buf (Protobuf)** — Breaking detection برای gRPC.

### Limitation

Contract HTTP Sync را خوب پوشش می‌دهد؛ **Async Event** نیاز Pact Message یا Schema Registry Test.

---

## Testcontainers (ایده و کاربرد)

**Testcontainers** کتابخانه‌ای است که در Test، **Container واقعی** (Postgres، Redis، Kafka، LocalStack) راه می‌اندازد.

### مزایا

- **Fidelity (وفاداری)** — SQL واقعی نه H2 با تفاوت Syntax.
- **Isolation (ایزولاسیون)** — هر Test Class Container خود؛ Parallel Safe.
- **No Shared Staging** — Developer Laptop = CI.

### مثال (Conceptual)

```java
@Testcontainers
class OrderRepositoryIT {
    @Container
    static PostgreSQLContainer<?> postgres =
        new PostgreSQLContainer<>("postgres:16-alpine");

    @DynamicPropertySource
    static void props(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", postgres::getJdbcUrl);
    }

    @Test
    void savesOrder() { /* ... */ }
}
```

### هزینه

- CI کندتر — **Reuse Container**، Ryuk cleanup، Pool.
- Resource — Runner با Docker privileged.

### چه زمانی؟

- Integration با DB/Broker/Search.
- **نه** برای Unit ساده Domain.

---

## آزمون Saga و Async

### چالش Async

- **Non-deterministic Timing** — Assert قبل از Process.
- **Ordering** — Message دوم قبل از اول.
- **Idempotency** — Duplicate Message.

### الگوهای Test

#### ۱. In-memory Broker Test

Embedded Kafka/RabbitMQ — Consumer واقعی؛ Producer Test.

#### ۲. Awaitility / Poll

```java
await().atMost(10, SECONDS).until(() ->
    orderRepository.findStatus(id).equals(COMPLETED));
```

#### ۳. Test Harness (ابزار آزمون) Saga

- State Store Saga را Query کنید.
- **Given** Order Created → **When** Payment Failed → **Then** Compensate Called.

#### ۴. Record/Replay Event

Fixture Event در Topic؛ Consumer Integration Test.

### Contract برای Event

```json
{
  "pact:message": {
    "contents": {
      "orderId": "123",
      "eventType": "OrderCreated",
      "amount": 99.99
    }
  }
}
```

Consumer و Provider روی **Schema** (Avro/JSON Schema) در Registry توافق — Compatibility BACKWARD.

### Chaos در Test

- Random Delay؛ Duplicate Delivery — Resilience [فصل ۱۰](10-resilience-patterns-and-fault-tolerance.md).

---

## Flaky E2E Tax (هزینهٔ E2E ناپایدار)

### Flaky Test چیست؟

Test که **گاه Pass گاه Fail** بدون تغییر Code — Timing، Data Shared، External Dependency.

### هزینه

| هزینه | توضیح |
|-------|-------|
| **Trust Erosion (فرسایش اعتماد)** | Team Ignore Red CI |
| **Velocity (سرعت)** | Re-run ۳ بار |
| **Debug Time** | ساعت برای Heisenbug |
| **False Block** | Release Delay |

### علل رایج E2E Microservices

- Staging Data توسط Test دیگر تغییر کرد.
- Clock/Timezone.
- Sleep ثابت به‌جای Await.
- وابستگی به سرویس Third-party واقعی.
- Rate Limit Staging.

### کاهش Flaky

1. **کم کنید** — E2E ≤ ۱۰–۲۰ Journey حیاتی.
2. **Test Data isolated** — Tenant/Test User per Run.
3. **Idempotent Setup/Teardown.**
4. **Quarantine (قرنطینه)** — Flaky فوری از Main Block خارج؛ Ticket.
5. **Retry فقط E2E** — با سقف؛ Alert اگر Retry زیاد.
6. **Contract جایگزین Cross-service Assert.**

### Smoke vs Regression

- **Smoke E2E** — ۵ دقیقه پس از Deploy Prod.
- **Full Regression** — شبانه؛ نه هر Commit.

---

## Environment Strategy (استرategی محیط)

### لایه‌های محیط

| محیط | کاربرد | Data |
|------|--------|------|
| **Local** | Dev؛ Testcontainers | Synthetic |
| **CI** | Unit/Contract/Integration | Ephemeral |
| **Staging** | E2E؛ Load Test | Anonymized Copy |
| **Production** | Smoke؛ Canary | Real |

### Anti-Pattern: Shared Staging ۲۰ تیم

- Test Parallel Conflict.
- «Staging Down» Block همه.

### راه‌حل

- **Ephemeral Preview Environment** per PR — Kubernetes Namespace؛ Helm.
- **Service Virtualization** — Mountebank، WireMock برای Downstream.
- **Contract** به‌جای Full Stack در هر PR.

### Test Data Management

- Factory Pattern — `OrderBuilder.aValidOrder()`.
- **نه** Production Dump بدون Anonymize.
- Cleanup Job پس از E2E.

---

## Quality Gate (دروازهٔ کیفیت)

### Gate در CI Pipeline

```mermaid
flowchart TD
 COMMIT[Commit] --> UNIT[Unit Test]
 UNIT --> CONTRACT[Contract Test]
 CONTRACT --> INT[Integration Test]
 INT --> SCAN[Security Scan]
 SCAN --> COV[Coverage Threshold — optional]
 COV --> MERGE{Merge OK?}
 MERGE -->|Yes| MAIN[Main Branch]
 MAIN --> DEPLOY_STG[Deploy Staging]
 DEPLOY_STG --> E2E[E2E Smoke]
 E2E --> PROMOTE[Promote Prod]
```

### Gateهای پیشنهادی

| Gate | شرط |
|------|-----|
| **Unit** | 100% Pass |
| **Contract** | Consumer + Provider Verify |
| **can-i-deploy** | Compatible با Prod Version |
| **Integration** | Pass با Testcontainers |
| **SAST/Dependency** | No Critical CVE |
| **E2E Smoke** | Pass Staging pre-Prod |
| **Manual** | فقط Break-glass |

### Shift Left (چپ‌تر کردن کیفیت)

- Contract Test در PR Consumer **قبل** Merge Provider Change.
- OpenAPI Lint در Commit.
- Architecture Test — ArchUnit: «Domain Layer به HTTP وابسته نباشد».

### Definition of Done

- [ ] Unit برای Logic جدید.
- [ ] Contract به‌روز اگر API تغییر کرد.
- [ ] Integration برای DB/Message.
- [ ] Observability: Metric/Log برای مسیر جدید.
- [ ] Runbook اگر Operational Risk.

---

## خطاهای رایج Testing

### ۱. فقط E2E

CI ۴۵ دقیقه؛ Flaky ۳۰٪ — Team Bypass.

### ۲. Contract بدون Broker

فایل Pact در Git Conflict — **Pact Broker** + Version.

### ۳. Testcontainers در Unit

CI ۱۰ برابر کند — Layer درست.

### ۴. Assert Implementation Detail

Test Private Method — Refactor Break Test.

### ۵. No Negative Test Contract

فقط 200 OK — 404/400 هم Contract.

### ۶. Environment Parity (هم‌ترازی) صفر

«Works in CI» — Staging Config متفاوت؛ Prod Fail.

---

## تمرین‌های عملی

### تمرین ۱ — Pyramid Audit

Test Suite فعلی را بشمارید — درصد Unit/Integration/E2E. تعادل پیشنهادی بنویسید.

### تمرین ۲ — Pact Consumer

برای `orders` → `catalog` یک Consumer Test با سناریوی 404 و 200 بنویسید.

### تمرین ۳ — Testcontainers

Integration Test ذخیره Order با Postgres Testcontainer.

### تمرین ۴ — Saga Test

Payment Fail → Compensate Cancel Inventory — با Awaitility طراحی کنید.

### تمرین ۵ — Quality Gate

Pipeline YAML با Contract Verify و can-i-deploy قبل از Production.

---

## جمع‌بندی

- Microservices Testing نیازمند **هرم متوازن** — Unit زیاد، E2E کم.
- **Consumer-Driven Contract** استقلال Deploy را تضمین می‌کند.
- **Testcontainers** Integration واقع‌گرا بدون Staging Shared.
- **Saga/Async** با Poll، In-memory Broker و Event Contract.
- **Flaky E2E** هزینهٔ پنهان — کاهش، Quarantine، Shift Left.
- **Environment** Ephemeral و Preview — Scale تیم.
- **Quality Gate** در CI — Contract اجباری قبل از Prod.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. Test Pyramid متناسب Stack طراحی کنید.
2. Pact-style Contract بین دو سرویس راه بیندازید.
3. Integration با Testcontainers بنویسید.
4. Saga Async را آزمون کنید.
5. Quality Gate CI/CD را با can-i-deploy تکمیل کنید.

---

← [فصل قبل: Container و Deployment](14-containers-orchestration-and-deployment.md) | [فصل بعد: Event-Driven، CQRS و معماری پیشرفته](16-event-driven-cqrs-and-advanced-architectures.md) →
