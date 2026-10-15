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

# ۱۰ — الگوهای Resilience و Fault Tolerance

در **Microservices (ریزسرویس‌ها)**، **Failure (خرابی)** حالت عادی است نه استثنا. **Resilience (تاب‌آوری)** یعنی سیستم تحت Stress (فشار)، Partial Failure (خرابی جزئی) و **Cascading Failure (خرابی آبشاری)** هم بتواند سرویس معنادار بدهد یا Controlled Degrade (تضعیف کنترل‌شده) کند. این فصل **Timeout (مهلت زمانی)**، **Retry (تلاش مجدد)** با **Jitter (پراکندگی)** و **Backoff (عقب‌نشینی)**، **Circuit Breaker (قطع‌کنندهٔ مدار)**، **Bulkhead (بulkhead/جداساز منابع)**، **Fallback (پاسخ جایگزین)**، **Hedged Requests (درخواست‌های پوششی)**، **Deadline Propagation (انتشار مهلت)**، **Chaos Engineering (مهندسی آشوب)** و **SLI (شاخص سطح سرویس)** برای Resilience را پوشش می‌دهد.

## فهرست مطالب

1. [Failure در سیستم توزیع‌شده](#failure-در-سیستم-توزیع‌شده)
2. [Timeout و Deadline Propagation](#timeout-و-deadline-propagation)
3. [Retry، Backoff و Jitter](#retry-backoff-و-jitter)
4. [Circuit Breaker](#circuit-breaker)
5. [Bulkhead](#bulkhead)
6. [Fallback و Graceful Degradation](#fallback-و-graceful-degradation)
7. [Hedged Requests](#hedged-requests)
8. [Cascading Failure](#cascading-failure)
9. [Chaos Engineering (مقدمه)](#chaos-engineering-مقدمه)
10. [SLI و SLO برای Resilience](#sli-و-slo-برای-resilience)
11. [سناریوی عملی: زنجیرهٔ سفارش](#سناریوی-عملی-زنجیرهٔ-سفارش)
12. [اشتباهات رایج](#اشتباهات-رایج)
13. [تمرین‌ها](#تمرین‌ها)
14. [جمع‌بندی](#جمع‌بندی)

## اهداف یادگیری

پس از مطالعهٔ این فصل باید بتوانید:

- Timeout و Deadline Propagation را در کل Call Chain (زنجیرهٔ فراخوانی) پیاده کنید.
- Retry با Exponential Backoff و Jitter برای خطاهای Transient (گذرا) طراحی کنید.
- Circuit Breaker و Bulkhead را برای جداسازی Failure Configure کنید.
- Fallback و Graceful Degradation را برای UX تعریف کنید.
- Hedged Requests را در موارد مناسب به‌کار ببرید.
- Cascading Failure را تشخیص و Mitigate (کاهش) کنید.
- Chaos Experiment (آزمایش آشوب) اولیه طراحی کنید.
- SLI/SLO مرتبط با Resilience تعریف کنید.

## پیش‌نیاز

- [فصل ۰۹ — دادهٔ هر سرویس، Consistency و Saga](09-data-per-service-consistency-and-saga.md)
- [فصل ۰۶ — ارتباط هم‌زمان](06-synchronous-communication-rest-grpc-graphql.md): Timeout، Correlation ID.

---

## Failure در سیستم توزیع‌شده

### Fallacies of Distributed Computing (مغالطه‌های محاسبات توزیع‌شده)

1. شبکه Reliable (قابل اعتماد) است → **نیست**
2. Latency صفر است → **نیست**
3. Bandwidth (پهنای باند) نامحدود است → **نیست**
4. Network Secure است → **نیست**
5. Topology (توپولوژی) ثابت است → **نیست**
6. Admin واحد است → **نیست**
7. Transport Cost صفر است → **نیست**
8. Network Homogeneous (همگن) است → **نیست**

### انواع Failure

| نوع | مثال | رفتار |
|-----|------|-------|
| Crash | Process Kill | Connection Reset |
| Slow | GC Pause، DB Lock | Timeout |
| Partial | برخی Instance Down | 503 Intermittent |
| Byzantine (نادر) | دادهٔ خراب | Validation |
| Dependency Fail | Payment Gateway Down | Cascade |

```mermaid
flowchart TB
 subgraph healthy [Healthy State]
   C[Client] --> G[Gateway]
   G --> A[Service A]
   A --> B[Service B]
 end
 subgraph cascade [Cascading Failure]
   C2[Client] --> G2[Gateway blocked]
   G2 --> A2[Service A threads exhausted]
   A2 -.->|waiting| B2[Service B slow]
 end
```

**Fault Tolerance (تحمل خطا):** ادامهٔ عملکرد با Degrade.
**Resilience:** بازیابی سریع و یادگیری از Failure.

---

## Timeout و Deadline Propagation

### Timeout

**Timeout** حداکثر زمانی است که Caller (فراخوان‌کننده) منتظر Response (پاسخ) می‌ماند.

```yaml
# مثال — per dependency
clients:
  inventory:
    connect-timeout: 200ms
    read-timeout: 800ms
  payment:
    connect-timeout: 500ms
    read-timeout: 3000ms
```

### Deadline (مهلت مطلق)

**Deadline** زمان مطلق پایان (مثلاً «الان + 2 ثانیه»)؛ در gRPC و Envoy رایج است.

```python
# gRPC — deadline 2 seconds from now
stub.GetStock(request, timeout=2.0)

# propagation — remaining time
remaining = deadline - now()
downstream_timeout = max(remaining - buffer, 0)
```

### Deadline Propagation

```mermaid
sequenceDiagram
 participant C as Client
 participant G as Gateway deadline=5s
 participant O as Order deadline=4.5s
 participant I as Inventory deadline=1s
 C->>G: Request t=0
 G->>O: t=0.1 remaining=4.9s
 O->>I: t=0.2 remaining=0.8s for inventory hop
 Note over I: Must finish before deadline
 I-->>O: t=0.9
 O-->>G: t=1.2
 G-->>C: t=1.3
```

**قواعد:**

1. Timeout بیرونی ≥ مجموع درونی + Buffer
2. Deadline در Header منتقل شود (`grpc-timeout`, `X-Deadline`)
3. سرویس پایانی زودتر Cut Off کند — «Budget (بودجه) زمانی»

### Timeout Budget Table

| Hop | Budget | Cumulative |
|-----|--------|------------|
| Client → Gateway | 5s | 5s |
| Gateway → Order | 4s | — |
| Order → Inventory | 800ms | — |
| Order → Payment | 3s | — |
| Order internal DB | 200ms | — |

---

## Retry، Backoff و Jitter

### چه زمانی Retry

| Retry | No Retry |
|-------|----------|
| 503، 429 (با Retry-After) | 400، 401، 403، 404 |
| Timeout، Connection Reset | 409 Business Conflict |
| Idempotent GET/PUT | POST بدون Idempotency |

### Exponential Backoff

```text
delay = base * 2^attempt
attempt 0: 100ms
attempt 1: 200ms
attempt 2: 400ms
attempt 3: 800ms
```

### Jitter (پراکندگی)

بدون Jitter، همه Client هم‌زمان Retry → **Retry Storm (طوفان Retry)**.

```text
# Full Jitter (AWS pattern)
delay = random(0, min(cap, base * 2^attempt))

# Equal Jitter
delay = base * 2^attempt / 2 + random(0, base * 2^attempt / 2)
```

```python
import random

def retry_delay(attempt, base=0.1, cap=2.0):
    exp = min(cap, base * (2 ** attempt))
    return random.uniform(0, exp)
```

### Retry Policy نمونه

```yaml
retry:
  max-attempts: 3
  retryable-status-codes: [502, 503, 504]
  per-try-timeout: 800ms
  backoff:
    base: 100ms
    multiplier: 2
    max: 2s
    jitter: full
  retry-budget: 20%  # max 20% of requests can be retries
```

**Retry Budget:** جلوگیری از Retry بیش از حد تحت Outage (قطعی).

---

## Circuit Breaker

**Circuit Breaker** وقتی Dependency (وابستگی) مکرراً Fail می‌شود، Call را **سریع Fail** می‌کند تا Thread/Connection Exhaust نشود.

### State Machine

```mermaid
stateDiagram-v2
 [*] --> Closed
 Closed --> Open: failure rate > threshold
 Open --> HalfOpen: after wait duration
 HalfOpen --> Closed: probe success
 HalfOpen --> Open: probe fail
 Closed --> Closed: success
```

| State | رفتار |
|-------|-------|
| **Closed** | عادی؛ Monitor Failure Rate |
| **Open** | Fail Fast؛ Fallback یا Error فوری |
| **Half-Open** | تعداد محدود Probe؛ تصمیم Close/Open |

### پیکربندی نمونه (Resilience4j-style)

```yaml
circuitBreaker:
  inventory:
    failureRateThreshold: 50
    slowCallRateThreshold: 80
    slowCallDurationThreshold: 500ms
    waitDurationInOpenState: 30s
    permittedNumberOfCallsInHalfOpenState: 5
    slidingWindowSize: 100
```

### با Timeout و Retry

```text
Order → Inventory:
  1. Timeout 800ms
  2. Retry max 2 (only idempotent read)
  3. Circuit Breaker on inventory client
  4. Fallback: "stock unknown — allow backorder"
```

---

## Bulkhead

**Bulkhead (جداساز منابع)** Thread Pool، Connection Pool و Queue را جدا می‌کند تا Failure یک Dependency، کل سرویس را Exhaust (خالی) نکند.

```mermaid
flowchart TB
 subgraph service [Order Service]
   TP1[Thread Pool: inventory - 20 threads]
   TP2[Thread Pool: payment - 30 threads]
   TP3[Thread Pool: catalog - 10 threads]
 end
 TP1 --> Inv[Inventory]
 TP2 --> Pay[Payment]
 TP3 --> Cat[Catalog]
```

### انواع Bulkhead

| نوع | توضیح |
|-----|-------|
| Thread Pool | هر Dependency Pool جدا |
| Connection Limit | Max concurrent به یک Host |
| Semaphore | محدودیت In-Process |
| Queue Isolation | Queue جدا per Consumer Group |

```yaml
bulkhead:
  inventory:
    max-concurrent-calls: 25
    max-wait-duration: 100ms
  payment:
    max-concurrent-calls: 50
    max-wait-duration: 500ms
```

اگر Pool پر باشد → Fail Fast یا Fallback، نه Block بی‌نهایت.

---

## Fallback و Graceful Degradation

**Fallback** پاسخ جایگزین وقتی Dependency Fail یا Circuit Open است.

| استراتژی | مثال |
|-----------|------|
| Cache Stale | قیمت 5 دقیقه پیش |
| Default Value | rating = null |
| Reduced Feature | بدون Recommendation |
| Queue Async | «بعداً Email می‌آید» |
| Error صریح | 503 با Retry-After |

```python
def get_product_recommendations(user_id):
    try:
        return reco_client.fetch(user_id, timeout=0.5)
    except (Timeout, CircuitOpen):
        return cached_recommendations.get(user_id) or DEFAULT_RECO
```

### Graceful Degradation UX

```json
{
  "orderId": "ord-98765",
  "status": "PAID",
  "recommendations": [],
  "degradedFeatures": ["recommendations-unavailable"]
}
```

**اصول:**

- Core Path (مسیر اصلی) vs Optional Enrichment (غنی‌سازی اختیاری) را جدا کنید.
- Fallback را Test کنید — مسیر Dead Code نشود.
- Metric `degraded_response_count` ثبت کنید.

---

## Hedged Requests

**Hedged Request (درخواست پوششی):** پس از Delay اولیه، کپی Request به Replica (رونوشت) دوم فرستاده می‌شود؛ **اولین** پاسخ موفق Win می‌کند.

```mermaid
sequenceDiagram
 participant O as Order Service
 participant I1 as Inventory Replica 1
 participant I2 as Inventory Replica 2
 O->>I1: Request t=0
 Note over O: wait 50ms
 O->>I2: Hedged request t=50ms
 I2-->>O: Response t=70ms WIN
 I1-->>O: Response t=120ms discard
```

### Trade-off

| مزیت | معایب |
|------|-------|
| کاهش Tail Latency (تأخیر دم توزیع) | Load 2x در Tail |
| مناسب Read Idempotent | Write مناسب نیست |

**استفاده:** Read با Replica، Latency p99 مهم، Cost Load قابل قبول.

```python
def hedged_get(url, hedge_delay=0.05, timeout=0.5):
    # send primary; after hedge_delay send secondary; return first success
    ...
```

Google «The Tail at Scale» منبع کلاسیک.

---

## Cascading Failure

**Cascading Failure** وقتی Failure یک جزء، منابع سایر جزءها را Exhaust و آن‌ها را Down می‌کند.

### مکانیزم‌های رایج

```text
1. Retry Storm → Dependency Overload
2. Thread Pool Exhaust → Caller Block
3. Connection Pool Full → All requests wait
4. GC Pressure از Object زیاد Timeout
5. Load Shedding (تخلیه بار) نبود → همه در صف
```

```mermaid
flowchart LR
 SlowB[Service B slow] --> BlockA[Service A threads blocked]
 BlockA --> BlockG[Gateway queue full]
 BlockG --> FailC[All clients fail]
```

### Mitigation (کاهش)

| الگو | نقش |
|------|-----|
| Timeout | جلوگیری از Block بی‌نهایت |
| Circuit Breaker | Fail Fast |
| Bulkhead | جداسازی Pool |
| Retry + Jitter + Budget | کنترل طوفان |
| Load Shedding | رد درخواست اضافه 503 |
| Rate Limit | محافظت Backend |
| Async | Decouple Slow Path |
| Cache | کاهش Call |

### Load Shedding

```python
if queue_depth > MAX_QUEUE or cpu > 90:
    return Response(status=503, headers={"Retry-After": "5"})
```

---

## Chaos Engineering (مقدمه)

**Chaos Engineering (مهندسی آشوب)** Failure را **عمدی** در Production-like (شبیه Production) Inject (تزریق) می‌کند تا Weakness (نقطه ضعف) قبل از Incident واقعی کشف شود.

### اصول (از Chaos Monkey)

1. **Hypothesis (فرضیه):** «اگر Inventory Down شود، Order با Fallback Backorder OK می‌ماند.»
2. **Blast Radius (شعاع انفجار) محدود:** یک AZ، 1% Traffic، Business Hours امن.
3. **Automated Rollback:** Experiment خودکار متوقف شود.
4. **Observe:** Metric، Trace، Alert.

### Experiment نمونه

| Experiment | Injection | Success Criteria |
|------------|-----------|------------------|
| Kill Inventory Pod | K8s delete pod | Order p99 < 2s, error < 1% |
| Latency Payment +2s | Toxiproxy | No thread exhaustion |
| Broker Partition | Network split | Outbox catches up in 5m |

ابزار: Chaos Mesh، Litmus، Gremlin، Toxiproxy (Dev).

```yaml
# Litmus — مفهومی
apiVersion: litmuschaos.io/v1alpha1
kind: ChaosEngine
metadata:
  name: inventory-pod-delete
spec:
  appinfo:
    appns: production
    applabel: inventory-service
  experiments:
    - name: pod-delete
      spec:
        components:
          env:
            - name: TOTAL_CHAOS_DURATION
              value: "60"
```

**شروع:** Dev/Staging → Canary Production → Game Day (روز مانور) تیمی.

---

## SLI و SLO برای Resilience

### SLI (Service Level Indicator)

**SLI** Metric قابل اندازه‌گیری کیفیت سرویس:

| SLI | تعریف |
|-----|-------|
| Availability | successful requests / total |
| Latency | p95/p99 Response Time |
| Error Rate | 5xx / total |
| Throughput | RPS handled |

### SLO (Service Level Objective)

**SLO** هدف SLI:

```text
Order Service:
  Availability: 99.9% over 30 days
  Latency p99: < 500ms for GET /orders/{id}
  Error budget: 0.1% = ~43 min downtime/month
```

### SLIهای Resilience-Specific

| SLI | چرا |
|-----|-----|
| `timeout_count` | Timeout Policy کافی؟ |
| `circuit_open_rate` | Dependency سالم؟ |
| `retry_attempts_total` | Retry Storm؟ |
| `fallback_invocation_count` | Degrade چقدر؟ |
| `bulkhead_rejection_count` | Pool sizing |
| `cascade_depth` | Chain length |

### Error Budget Policy

```text
If error budget burn > 2x in 24h:
  - Freeze non-critical deploys
  - Focus on resilience fixes
  - Review retry/timeout config
```

جزئیات Observability در [فصل ۱۳](13-observability-slo-and-troubleshooting.md).

---

## سناریوی عملی: زنجیرهٔ سفارش

### Topology

```text
Client → Gateway → Order → Inventory
                    Order → Payment
                    Order → Recommendation (optional)
```

### Policy Stack

```yaml
order-service:
  gateway-facing:
    timeout: 5s
  inventory-client:
    timeout: 800ms
    retry:
      max: 2
      idempotent: true
      backoff: exponential+jitter
    circuitBreaker:
      failureThreshold: 50%
      openDuration: 30s
    bulkhead:
      maxConcurrent: 25
    fallback: assume-backorder-eligible
  payment-client:
    timeout: 3s
    retry:
      max: 0  # never blind retry payment
    idempotency-key: required
  recommendation-client:
    timeout: 300ms
    circuitBreaker: enabled
    fallback: empty-list
    required: false  # graceful degrade
```

### Trace under Failure

```mermaid
sequenceDiagram
 participant O as Order
 participant I as Inventory
 participant R as Recommendation
 O->>I: GET stock timeout 800ms
 I--xO: timeout
 O->>I: retry 1
 I--xO: timeout
 Note over O: Circuit half-open → open
 O->>O: Fallback backorder
 O->>R: GET reco timeout 300ms
 R--xO: timeout
 O->>O: Fallback empty reco
 O->>O: Continue payment path
```

### Checklist Production

- [ ] Timeout every outbound call
- [ ] Deadline propagation Gateway → services
- [ ] Retry only idempotent + jitter + budget
- [ ] Circuit breaker per dependency
- [ ] Bulkhead thread/connection pools
- [ ] Fallback for non-critical paths
- [ ] Load shedding under overload
- [ ] Dashboard: SLI + circuit state + retry rate
- [ ] Chaos experiment quarterly

---

## اشتباهات رایج

### ۱. Timeout نامحدود

Thread Exhaust → Cascade.

### ۲. Retry روی POST پرداخت

Double Charge.

### ۳. Retry بدون Jitter

Retry Storm under Outage.

### ۴. Circuit Breaker بدون Fallback

User فقط 503 می‌بیند.

### ۵. Bulkhead نداشتن

یک Slow Dependency همه Pool را می‌گیرد.

### ۶. Timeout بیرونی کوتاه‌تر از درونی

همیشه 504 Gateway.

### ۷. Hedged Request روی Write

Duplicate Side Effect.

### ۸. Fallback تست‌نشده

Dead Code در Incident.

### ۹. Chaos در Production بدون Blast Radius

Incident واقعی.

### ۱۰. SLI فقط Uptime

p99 Latency و Error Budget نادیده.

---

## تمرین‌ها

### تمرین ۱ — Timeout Budget

Chain 4 hop با SLA 3s کل — Budget هر hop را تقسیم کنید.

### تمرین ۲ — Retry Policy

Dependency 503 می‌دهد. Max retry، backoff، jitter و retry-budget پیشنهاد دهید.

### تمرین ۳ — Circuit Breaker Tuning

failureRateThreshold و waitDurationInOpenState را برای Inventory توجیه کنید.

### تمرین ۴ — Bulkhead Sizing

Order 100 RPS؛ Inventory 40ms avg، Payment 200ms. Pool size پیشنهاد دهید.

### تمرین ۵ — Fallback Design

Recommendation Down — UX و JSON Response بنویسید.

### تمرین ۶ — Chaos Hypothesis

«Payment latency +3s» — Hypothesis، Injection، Success Criteria، Rollback.

### تمرین ۷ — Cascade Analysis

Diagram سه سرویس — یک نقطه Slow کجا Cascade می‌سازد؟ چه الگویی اضافه می‌کنید؟

---

## جمع‌بندی

**Resilience** با پذیرش Failure شروع می‌شود: **Timeout** و **Deadline Propagation** Block بی‌نهایت را می‌بندند. **Retry** با **Backoff** و **Jitter** فقط برای Transient و Idempotent. **Circuit Breaker** Fail Fast. **Bulkhead** جداسازی منابع. **Fallback** Graceful Degradation. **Hedged Requests** برای Tail Latency Read.

**Cascading Failure** با Load Shedding، Rate Limit و Async Mitigate می‌شود. **Chaos Engineering** ضعف را قبل از مشتری پیدا می‌کند. **SLI/SLO** و Error Budget Resilience را قابل سنجش می‌کنند. فصل بعد [Service Discovery و Mesh](11-service-discovery-config-and-mesh.md) لایهٔ زیرساخت شبکه را تکمیل می‌کند.

## خروجی پایان فصل

پس از این فصل باید بتوانید:

- Timeout/Deadline Policy برای Call Chain بنویسید.
- Retry با Jitter و Retry Budget پیکربندی کنید.
- Circuit Breaker و Bulkhead برای Dependency تنظیم کنید.
- Fallback برای مسیر غیربحرانی طراحی کنید.
- Cascading Failure را تحلیل و Mitigate کنید.
- Chaos Experiment با Hypothesis طراحی کنید.
- SLI/SLO مرتبط با Resilience تعریف کنید.

---

**قبلی:** [فصل ۰۹ — دادهٔ هر سرویس، Consistency و Saga](09-data-per-service-consistency-and-saga.md)

**بعدی:** [فصل ۱۱ — Service Discovery، Config و Service Mesh](11-service-discovery-config-and-mesh.md)
