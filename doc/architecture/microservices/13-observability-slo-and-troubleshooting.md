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

# ۱۳. Observability (مشاهده‌پذیری)، SLO (هدف سطح سرویس) و عیب‌یابی

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [Observability در برابر Monitoring](#observability-در-برابر-monitoring)
4. [سه ستون: Log، Metric، Trace](#سه-ستون-log-metric-trace)
5. [Correlation ID و Trace ID](#correlation-id-و-trace-id)
6. [Golden Signals (سیگنال‌های طلایی)](#golden-signals-سیگنال‌های-طلایی)
7. [RED و USE](#red-و-use)
8. [SLI، SLO و SLA](#sli-slo-و-sla)
9. [Error Budget (بودجهٔ خطا)](#error-budget-بودجهٔ-خطا)
10. [Structured Logging (ثبت ساخت‌یافته)](#structured-logging-ثبت-ساخت‌یافته)
11. [Cardinality (تعداد مقادیر یکتا) و دام‌ها](#cardinality-تعداد-مقادیر-یکتا-و-دام‌ها)
12. [درخت تصمیم عیب‌یابی Latency و Error](#درخت-تصمیم-عیب‌یابی-latency-و-error)
13. [خطاهای رایج Observability](#خطاهای-رایج-observability)
14. [تمرین‌های عملی](#تمرین‌های-عملی)
15. [جمع‌بندی](#جمع‌بندی)
16. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- **Logs (گزارش‌ها)**، **Metrics (معیارها)** و **Traces (ردیابی‌ها)** را برای Microservices ترکیب کنید.
- **Correlation ID (شناسهٔ همبستگی)** و **Trace ID (شناسهٔ ردیابی)** را در کل زنجیره Propagate (منتشر) کنید.
- **RED** و **USE** را برای Service و Resource انتخاب کنید.
- **SLI/SLO/SLA** و **Error Budget** را تعریف و با Release Policy (سیاست انتشار) پیوند دهید.
- **Structured Logging** طراحی و از **Cardinality** بالا اجتناب کنید.
- با **درخت تصمیم** Latency و Error را بدون حدس‌زدن عیب‌یابی کنید.

> **قاعده:** اگر نمی‌توانید یک درخواست User را از Gateway تا Database در Trace ببینید، Microservices شما عملاً Monolith توزیع‌شدهٔ کور است.

---

## پیش‌نیازها

- [فصل ۱۰: Resilience](10-resilience-patterns-and-fault-tolerance.md) — Timeout، Retry، Circuit Breaker.
- [فصل ۱۱: Mesh و Health](11-service-discovery-config-and-mesh.md) — Sidecar Telemetry.
- [فصل ۶: ارتباط Sync](06-synchronous-communication-rest-grpc-graphql.md) — HTTP/gRPC و Header.

---

## Observability در برابر Monitoring

### Monitoring (پایش)

- **سؤال:** «آیا چیز شناخته‌شده خراب شده؟»
- **ابزار:** Dashboard (داشبورد) از Metric از پیش تعریف‌شده، Alert (هشدار) Threshold (آستانه).
- **محدودیت:** Black Box (جعبهٔ سیاه) — Symptom (علامت) را می‌بیند نه Root Cause (علت ریشه‌ای).

### Observability (مشاهده‌پذیری)

- **سؤال:** «چرا این Symptom رخ داده؟»
- **تعریف:** توانایی پرس‌وجو از **Output (خروجی)** سیستم برای فهم رفتار داخلی بدون Deploy کد جدید.
- **نیاز:** Log، Metric، Trace **با Correlation**؛ Context (زمینه) غنی.

در Microservices **Observability بخشی از Definition of Done (تعریف اتمام)** است — نه Ticket بعد از Launch.

---

## سه ستون: Log، Metric، Trace

```mermaid
flowchart TB
 subgraph Pillars["Three Pillars"]
 LOG[Logs<br/>رویداد گسسته]
 MET[Metrics<br/>عدد سری زمانی]
 TRA[Traces<br/>مسیر درخواست]
 end
 REQ[User Request] --> GW[Gateway]
 GW --> S1[Service A]
 S1 --> S2[Service B]
 S1 --> LOG
 S1 --> MET
 S1 --> TRA
 S2 --> LOG
 S2 --> MET
 S2 --> TRA
```

### Logs (گزارش‌ها)

- **چیست:** رویداد با Timestamp (برچسب زمان) و Context.
- **قدرت:** جزئیات خطا، Business Event، Audit.
- **ضعف:** حجم بالا؛ جستجوی Cross-service بدون ID سخت.
- **ابزار:** ELK/EFK، Loki، CloudWatch Logs.

### Metrics (معیارها)

- **چیست:** عدد Aggregated (تجمیع‌شده) در زمان — Counter، Gauge، Histogram.
- **قدرت:** Alert سریع؛ Trend (روند)؛ SLO Burn Rate.
- **ضعف:** جزئیات تک‌Request را از دست می‌دهد.
- **ابزار:** Prometheus، Datadog، Grafana Mimir.

### Traces (ردیابی‌ها)

- **چیست:** Span (بازه)های مرتبط یک Request — Parent/Child.
- **قدرت:** Bottleneck (گلوگاه) Latency در زنجیره.
- **ضعف:** Sampling (نمونه‌برداری)؛ هزینهٔ Storage.
- **ابزار:** Jaeger، Tempo، Zipkin، OpenTelemetry Collector.

### چه زمانی کدام؟

| نیاز | ابزار اول |
|------|-----------|
| «چند خطا در دقیقه؟» | Metric |
| «Stack trace این Exception؟» | Log |
| «کدام Hop ۸۰۰ms گرفت؟» | Trace |
| «User X چه کرد؟» | Log + Trace ID |

---

## Correlation ID و Trace ID

### Correlation ID

- **شناسهٔ Business** — یک User Action یا Job.
- ممکن است Client تولید کند: `X-Correlation-Id: ord-20250802-abc`.
- در **همهٔ Log** و Message (Kafka) تکرار شود.

### Trace ID (OpenTelemetry)

- **شناسهٔ فنی** Distributed Trace — W3C `traceparent` Header.
- **Span ID** هر واحد کار در سرویس.

```
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
```

### Propagation (انتشار)

```mermaid
sequenceDiagram
 participant C as Client
 participant G as Gateway
 participant O as orders
 participant P as payment

 C->>G: traceparent + correlation-id
 G->>O: propagate headers
 O->>P: propagate headers
 Note over O,P: Same trace_id, new span_id per hop
```

### Baggage (بار)

Key-Value اختیاری در Trace Context — `tenant_id`، `user_tier`. **مراقب PII** — Baggage در همهٔ Span کپی می‌شود.

### Anti-Pattern

- Trace ID فقط در Gateway — زنجیره قطع.
- Correlation ID random per Retry — یک User Action چند ID.

---

## Golden Signals (سیگنال‌های طلایی)

Google SRE چهار **Golden Signal** تعریف می‌کند:

| Signal | معنی | Metric نمونه |
|--------|------|--------------|
| **Latency (تأخیر)** | زمان پاسخ | p50، p95، p99 |
| **Traffic (ترافیک)** | بار | RPS (Request per Second) |
| **Errors (خطا)** | نرخ شکست | 5xx، timeout، business error |
| **Saturation (اشباع)** | چقدر پر است | CPU، queue depth، connection pool |

در Microservices **هر سرویس** و **هر Dependency (وابستگی)** این چهار Signal را داشته باشد.

---

## RED و USE

### RED — برای Request-driven Service

| حرف | معنی | مثال Prometheus |
|-----|------|-----------------|
| **R**ate | نرخ درخواست | `http_requests_total` |
| **E**rrors | نرخ خطا | `5xx / total` |
| **D**uration | توزیع Latency | `http_request_duration_seconds` histogram |

```promql
# Error rate
sum(rate(http_requests_total{status=~"5.."}[5m]))
/
sum(rate(http_requests_total[5m]))

# p99 latency
histogram_quantile(0.99,
  sum(rate(http_request_duration_seconds_bucket[5m])) by (le))
```

### USE — برای Resource (CPU، Disk، DB)

| حرف | معنی |
|-----|------|
| **U**tilization | درصد استفاده |
| **S**aturation | کار در صف |
| **E**rrors | خطای Resource |

مثال: Database — CPU Utilization، Connection Pool Saturation، Replication Error.

### انتخاب

- API Service → **RED**.
- Database، Cache، Queue → **USE**.
- **هر دو** در Dashboard سرویس.

---

## SLI، SLO و SLA

### SLI (Service Level Indicator — شاخص سطح سرویس)

**Metric قابل اندازه‌گیری** که کیفیت را نشان می‌دهد.

مثال‌ها:

- «درصد Request موفق HTTP که Latency < 300ms»
- «درصد Message Consumer که در ۶۰s پردازش شده»
- «Availability (دسترس‌پذیری) بر اساس Synthetic Probe (پروب مصنوعی)»

### SLO (Service Level Objective — هدف سطح سرویس)

**Target (هدف)** روی SLI — معمولاً بازهٔ زمانی ۲۸ یا ۳۰ روز.

مثال: «۹۹٫۹٪ درخواست‌های `GET /orders` در ۲۸ روز زیر ۳۰۰ms (p99)».

### SLA (Service Level Agreement — توافق سطح سرویس)

**قرارداد** با Customer — نقض SLO → Credit (اعتبار) یا جریمه. SLA معمولاً **سخت‌گیرتر از SLO داخلی** نیست؛ SLO Buffer (حاشیه) دارد.

### SLI نمونه برای Microservices

| سرویس | SLI | SLO پیشنهادی |
|-------|-----|--------------|
| Gateway | Availability | 99.95% |
| orders API | Latency p99 | < 500ms |
| payment | Success rate | 99.99% |
| async consumer | Processing lag | p95 < 30s |

---

## Error Budget (بودجهٔ خطا)

**Error Budget = 100% − SLO**

برای SLO 99.9% در ۳۰ روز:

- Allowed Downtime ≈ 43 دقیقه در ماه (تقریباً).
- یا 0.1% Request می‌تواند Fail باشد.

### کاربرد Error Budget

| Budget باقی‌مانده | Policy |
|-------------------|--------|
| زیاد | Feature Release سریع، Experiment |
| کم | Freeze Feature؛ Focus Reliability (قابلیت اطمینان) |
| تمام شده | Incident Review؛ فقط Fix |

### Burn Rate Alert (نرخ سوختن)

Multi-window Alert — SLO 99.9% اگر در ۱h Burn Rate طوری باشد که کل Budget ۶h تمام شود → Page (فراخوان).

```promql
# مفهومی: fast burn
(1 - slo_success_ratio[1h]) / (1 - 0.999) > 14.4
```

Error Budget **پل بین SRE و Product** است — «چقدر می‌توانیم بشکنیم و هنوز قابل قبول باشیم؟»

---

## Structured Logging (ثبت ساخت‌یافته)

### Plain Text vs Structured

**بد:**

```
Order 12345 failed payment for user 678
```

**خوب (JSON):**

```json
{
  "timestamp": "2026-08-02T14:30:00.123Z",
  "level": "ERROR",
  "service": "orders",
  "trace_id": "4bf92f3577b34da6",
  "span_id": "00f067aa0ba902b7",
  "correlation_id": "ord-20250802-abc",
  "event": "payment_failed",
  "order_id": "12345",
  "user_id": "678",
  "error_code": "PAYMENT_DECLINED",
  "message": "Payment provider returned decline"
}
```

### فیلدهای استاندارد

- `timestamp`، `level`، `service`، `version`، `environment`
- `trace_id`، `span_id`، `correlation_id`
- `event` — نام ثابت Machine-readable
- Context Business — `order_id`، `tenant_id`
- **نه** Password، Token کامل، PAN (شمارهٔ کارت)

### Log Level

| Level | کاربرد |
|-------|--------|
| ERROR | نیاز اقدام؛ User Impact |
| WARN | غیرمنتظره ولی Recover شده |
| INFO | Business Milestone |
| DEBUG | فقط Dev/Staging |

Production DEBUG سراسری = هزینه و Risk افشا.

### OpenTelemetry Logs

Log با Trace Link — کلیک از Log به Trace در Grafana/Datadog.

---

## Cardinality (تعداد مقادیر یکتا) و دام‌ها

**Cardinality:** تعداد Time Series (سری زمانی) منحصربه‌فرد — Label (برچسب) × مقادیر.

### مثال انفجار Cardinality

```promql
http_requests_total{user_id="12345", path="/orders/12345"}
```

میلیون User → میلیون Series → Prometheus Crash، Query کند، هزینهٔ Cloud بالا.

### Label مناسب vs خطرناک

| Label خوب | Label بد |
|-----------|----------|
| `service`, `method`, `status_class` | `user_id` |
| `route_template="/orders/{id}"` | `order_id` |
| `deployment_version` | `request_id` (در Metric) |

**Request ID** در **Trace/Log** — نه Label Metric.

### Histogram Bucket

Bucket زیاد + Label زیاد = Cardinality مضاعف. Bucket استاندارد HTTP کافی است.

### Sampling Trace

100% Trace در Production پرحجم غیرعملی است. **Head-based** یا **Tail-based** (خطا/کند را نگه دار).

---

## درخت تصمیم عیب‌یابی Latency و Error

### Symptom: Latency بالا

```
Latency بالا گزارش شده
│
├─ آیا فقط یک Endpoint است؟
│  ├─ بله → Trace همان Endpoint؛ DB Query؟ External API؟
│  └─ خیر → Infrastructure مشترک؟ (Network، Mesh، DNS)
│
├─ Trace: کدام Span بیشترین زمان؟
│  ├─ DB Span → Slow Query، Lock، Connection Pool Exhaust
│  ├─ HTTP Downstream → آن سرویس را باز کن
│  ├─ Queue Wait → Consumer Lag، Under-provisioned
│  └─ Gateway/Auth → Token Introspection کند
│
├─ Metric Saturation?
│  ├─ CPU Throttling → Limit/K8s
│  ├─ GC Pause → JVM tuning
│  └─ Thread Pool Full → Bulkhead
│
└─ تغییر اخیر Deploy/Config/Flag?
   └─ Rollback یا Compare Golden Signals pre/post
```

### Symptom: Error Rate بالا

```
Error Rate Spike
│
├─ HTTP Status?
│  ├─ 4xx → Client/Auth/Validation؛ Deploy Client؟
│  ├─ 5xx → Server؛ Stack در Log
│  └─ 503 → Circuit Open، Overload، Readiness Fail
│
├─ همهٔ Instance یا subset?
│  ├─ subset → Bad Pod؛ AZ؛ Version Canary
│  └─ همه → Dependency Down (DB، Broker، IdP)
│
├─ Correlation با Traffic Spike?
│  ├─ بله → Rate Limit، Scale، DDoS
│  └─ خیر → Bug، Config، Data
│
└─ Async: DLQ (Dead Letter Queue) depth?
   └─ Poison Message؛ Schema Change
```

### Runbook کوتاه

1. **Dashboard Golden Signal** — کدام سرویس؟
2. **Trace نمونهٔ کند/خطا** — Bottleneck.
3. **Log با trace_id** — Exception.
4. **Deploy/Change Timeline** — همبستگی زمانی.
5. **Dependency Health** — USE روی DB/Cache.
6. **Rollback** اگر Error Budget می‌سوزد و Root Cause نامشخص.

---

## خطاهای رایج Observability

### ۱. Metric بدون Label `service`

در Dashboard تجمیعی Grep نمی‌کنید — هر Metric `service` داشته باشد.

### ۲. Log بدون Trace ID

«جستجو در ۵ Index» ساعت‌ها طول می‌کشد.

### ۳. Alert روی Symptom نادر

Flapping (روشن/خاموش) — Alert خستگی. **SLO-based Alert**.

### ۴. Dashboard ۲۰۰ Panel

کسی نگاه نمی‌کند. **Golden Dashboard per Service** — ۱۰ Panel.

### ۵. PII در Log/Trace

GDPR Incident. **Scrubber (پاک‌ساز)** در Pipeline.

### ۶. Retry بدون Observability

Retry Metric جدا — «خطای واقعی» vs «موفق در Retry دوم».

---

## تمرین‌های عملی

### تمرین ۱ — SLI/SLO

برای `POST /checkout` سه SLI و SLO ۲۸ روزه بنویسید. Error Budget را محاسبه کنید.

### تمرین ۲ — RED Dashboard

Query Prometheus برای Rate، Error %، p95 Latency یک سرویس فرضی.

### تمرین ۳ — Structured Log

یک Exception Handler بنویسید که JSON با `trace_id` و `event` ثابت Log کند.

### تمرین ۴ — Cardinality Audit

۵ Label Metric پروژهٔ خود را Review کنید؛ کدام خطرناک است؟

### تمرین ۵ — Incident Simulation

«payment p99 از ۲۰۰ms به ۲s رسید» — درخت تصمیم را گام‌به‌گام پر کنید.

---

## جمع‌بندی

- **Observability** از Log، Metric و Trace با **Correlation** ساخته می‌شود.
- **Golden Signals** و **RED/USE** چارچوب اندازه‌گیری‌اند.
- **SLI/SLO** هدف قابل سنجش؛ **SLA** قرارداد؛ **Error Budget** Policy Release.
- **Structured Logging** جستجو و Automation را ممکن می‌کند.
- **Cardinality** پایین در Metric؛ جزئیات در Trace/Log.
- **درخت تصمیم** Latency/Error از Symptom به Root Cause هدایت می‌کند.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. سه Pillar را برای Stack خود پیاده یا Review کنید.
2. W3C Trace Context را در زنجیره Propagate کنید.
3. SLO و Error Budget برای یک API تعریف کنید.
4. Dashboard RED برای هر سرویس طراحی کنید.
5. Incident Latency/Error را با Runbook سیستماتیک Preliminary (اولیه) تشخیص دهید.

---

← [فصل قبل: امنیت و Zero Trust](12-security-identity-and-zero-trust.md) | [فصل بعد: Container، Orchestration و Deployment](14-containers-orchestration-and-deployment.md) →
