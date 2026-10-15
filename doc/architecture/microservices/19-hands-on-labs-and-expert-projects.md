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

# ۱۹. آزمایشگاه‌های عملی و پروژه‌های سطح Expert

این فصل مسیر **دست‌به‌کیبورد** مجموعهٔ Microservices است: از مرز سرویس تا Saga، Observability، CQRS و یک پروژهٔ Expert پایانی. هدف، تمرین در محیط ایزوله با داده و Credential غیرواقعی است — نه آزمایش روی Production.

مرجع سریع واژه‌ها و چک‌لیست‌ها: [فصل ۲۰](20-reference-glossary-and-checklists.md)

> **هشدار ایمنی:** محیط را به اینترنت عمومی Publish نکنید. Portهای Broker، DB و Dashboard را روی `0.0.0.0` بدون Authentication باز نگذارید. Secret آزمایشگاه را در مخزن واقعی یا Cluster سازمانی کپی نکنید.

## فهرست

1. [اهداف و قرارداد آزمایشگاه](#اهداف-و-قرارداد-آزمایشگاه)
2. [توپولوژی پیشنهادی](#توپولوژی-پیشنهادی)
3. [آزمایش ۱ — مرز سرویس و استقلال Deploy](#آزمایش-۱--مرز-سرویس-و-استقلال-deploy)
4. [آزمایش ۲ — Sync API و Contract Test](#آزمایش-۲--sync-api-و-contract-test)
5. [آزمایش ۳ — Outbox، Inbox و Idempotency](#آزمایش-۳--outbox-inbox-و-idempotency)
6. [آزمایش ۴ — Saga با Compensation](#آزمایش-۴--saga-با-compensation)
7. [آزمایش ۵ — Resilience: Timeout، Retry، Circuit](#آزمایش-۵--resilience-timeout-retry-circuit)
8. [آزمایش ۶ — Observability سه‌ستونه و Trace](#آزمایش-۶--observability-سه‌ستونه-و-trace)
9. [آزمایش ۷ — Deploy مستقل و Rollback](#آزمایش-۷--deploy-مستقل-و-rollback)
10. [آزمایش ۸ — CQRS و Read Model](#آزمایش-۸--cqrs-و-read-model)
11. [آزمایش ۹ — Threat Model و Tabletop Incident](#آزمایش-۹--threat-model-و-tabletop-incident)
12. [پروژهٔ Expert پایانی](#پروژهٔ-expert-پایانی)
13. [الگوی گزارش و مسیر پیشرفت](#الگوی-گزارش-و-مسیر-پیشرفت)

---

## اهداف و قرارداد آزمایشگاه

### اهداف یادگیری عملی

- سه سرویس کوچک با Database جدا و ارتباط Sync/Async بسازید.
- Dual Write را با Outbox درست کنید و Duplicate را با Inbox مهار کنید.
- Saga شکست‌پذیر با Compensation را مشاهده کنید.
- Latency مصنوعی را با Timeout/Circuit مهار کنید.
- یک درخواست را از Gateway تا Consumer در Trace ببینید.
- یک Projection CQRS با Lag قابل اندازه‌گیری بسازید.

### قواعد

- Stack آزاد است (مثلاً Node/Java/Go + Postgres + RabbitMQ/Kafka + OTel). تمرکز روی الگوست نه فریم‌ورک.
- هر آزمایش Snapshot یا `docker compose down -v` قابل بازگشت داشته باشد.
- خروجی را با گزارش انتهای فصل ثبت کنید؛ Copy/Paste بدون مشاهدهٔ Failure کافی نیست.
- پس از فصل‌های ۵، ۹، ۱۳ و ۱۶ حداقل آزمایش متناظر را انجام دهید (۱؛ ۳–۴؛ ۶؛ ۸).

---

## توپولوژی پیشنهادی

```text
[Client / curl]
      |
 [API Gateway or reverse proxy]
      |
      +-- order-service  ---- Postgres (orders)
      +-- inventory-service -- Postgres (inventory)
      +-- payment-service ---- Postgres (payments)
      |
 [Message Broker]
      |
 [otel-collector] --> [Tempo/Jaeger] [Prometheus] [Loki/ME]
```

حداقل Compose سرویس‌ها (نام‌ها نمونه):

```yaml
# ساختار مفهومی — پورت و Image را با Stack خود تنظیم کنید
services:
  gateway:
    # proxies /orders -> order-service
  order-service:
  inventory-service:
  payment-service:
  postgres-order:
  postgres-inventory:
  postgres-payment:
  broker:
  otel-collector:
  jaeger:
  prometheus:
```

نشانی‌های نمونهٔ داخلی: `order:8081`، `inventory:8082`، `payment:8083`، `broker:5672` یا `9092`.

---

## آزمایش ۱ — مرز سرویس و استقلال Deploy

### هدف

پس از [فصل ۵](05-decomposition-strategies-and-service-boundaries.md): سه سرویس با API و DB جدا؛ بدون Shared Table.

### پیش‌نیاز

Docker/Compose یا Cluster محلی؛ آشنایی با HTTP.

### مراحل

1. برای هر سرویس Schema جدا بسازید (`orders`, `stock_items`, `payments`).
2. Endpointهای حداقلی:
   - `POST /orders`
   - `POST /inventory/reservations`
   - `POST /payments`
3. ثابت کنید از سرویس Order نمی‌توان مستقیم به جدول Inventory Query زد (فقط شبکهٔ API).
4. فقط `order-service` را Rebuild/Restart کنید؛ دو سرویس دیگر بدون قطعی بمانند.

### Failure تزریقی

عمداً یک View مشترک در یک Postgres واحد بسازید و در گزارش توضیح دهید چرا Anti-Pattern است؛ سپس حذف کنید.

### معیار موفقیت

- سه Database/Schema جدا با Owner مشخص
- Deploy یک سرویس بدون Build اجباری بقیه
- سند یک‌صفحه‌ای Bounded Context برای Checkout

---

## آزمایش ۲ — Sync API و Contract Test

### هدف

پس از [فصل ۶ و ۸ و ۱۵](06-synchronous-communication-rest-grpc-graphql.md): قرارداد پایدار و Consumer-Driven Test.

### مراحل

1. OpenAPI برای `inventory` بنویسید: رزرو موفق و `409`/`404`.
2. Consumer Test سمت `order` برای این قرارداد (Pact یا معادل).
3. Provider Verify را در CI محلی یا اسکریپت اجرا کنید.
4. فیلد اجباری را بدون Version بشکنید؛ Verify باید Fail شود.
5. نسخهٔ سازگار (`v2` یا فیلد اختیاری) اضافه و Verify را سبز کنید.

### معیار موفقیت

- شکستن قرارداد بدون اطلاع Consumer در Pipeline دیده می‌شود
- مسیر Versioning مستند شده است

---

## آزمایش ۳ — Outbox، Inbox و Idempotency

### هدف

پس از [فصل ۹](09-data-per-service-consistency-and-saga.md): حذف Dual Write ناامن.

### مراحل

1. در `order`، در همان Transaction کسب‌وکار: ردیف Order + ردیف `outbox_events`.
2. Publisher جدا Event را به Broker ببرد و Outbox را Mark کند.
3. در `inventory` جدول `inbox` با `event_id` یکتا.
4. همان Event را دو بار Publish کنید؛ موجودی فقط یک‌بار کم شود.
5. Metric یا Log برای Duplicate Detect شده ثبت کنید.

### Failure تزریقی

پس از Commit DB، قبل از Publish فرایند را بکشید؛ پس از Restart، Outbox باید پیام را تحویل دهد.

### معیار موفقیت

- هیچ Publish مستقیمی خارج از Transaction بدون Outbox
- Duplicate بدون اثر دوبار روی State
- نمودار توالی در گزارش

---

## آزمایش ۴ — Saga با Compensation

### هدف

Checkout: Reserve Inventory → Charge Payment → Confirm؛ در شکست، Compensation.

### مراحل

1. Orchestrator ساده در `order` یا سرویس `checkout-saga` (سبک).
2. سناریوی موفق End-to-End.
3. Payment را Force-Fail کنید؛ Reserve باید Release شود.
4. Inventory را بعد از Payment موفق Fail کنید؛ Refund/Cancel Payment را اجرا کنید.
5. وضعیت‌های Order: `PENDING`, `CONFIRMED`, `CANCELLED` را مشاهده کنید.

```mermaid
sequenceDiagram
 participant O as Order/Saga
 participant I as Inventory
 participant P as Payment
 O->>I: Reserve
 I-->>O: OK
 O->>P: Charge
 P-->>O: Fail
 O->>I: Release
 O-->>O: CANCELLED
```

### معیار موفقیت

- حداقل دو مسیر Compensation تست‌شده با گزارش State نهایی
- Idempotent بودن Compensation اثبات شده

---

## آزمایش ۵ — Resilience: Timeout، Retry، Circuit

### هدف

پس از [فصل ۱۰](10-resilience-patterns-and-fault-tolerance.md).

### مراحل

1. در `payment` تأخیر مصنوعی ۵ ثانیه بگذارید.
2. Client Order با Timeout ۱ ثانیه؛ خطا را ببینید.
3. Retry با Jitter حداکثر ۲ بار؛ اثر Thundering Herd را با Log بشمارید.
4. Circuit Breaker را طوری تنظیم کنید که پس از N شکست باز شود و Fallback بدهد.
5. Latency را بردارید؛ Circuit باید نیمه‌باز و بازیابی را نشان دهد.

### معیار موفقیت

- بدون Timeout زنجیره Block نمی‌ماند
- نمودار تعداد تلاش‌ها قبل/بعد از Circuit
- Deadline یا `correlation-id` در Log هست

---

## آزمایش ۶ — Observability سه‌ستونه و Trace

### هدف

پس از [فصل ۱۳](13-observability-slo-and-troubleshooting.md).

### مراحل

1. W3C `traceparent` از Gateway تا Order تا Inventory/Payment Propagate شود.
2. Log ساختاریافته JSON با `trace_id`, `service`, `event`.
3. Metric RED برای `POST /orders`.
4. یک Dashboard حداقلی و یک Alert خطای ۵٪ روی پنجرهٔ کوتاه آزمایشی.
5. عمداً Payment را بشکنید؛ فقط با Trace ریشه را پیدا کنید (بدون SSH حدسی).

### معیار موفقیت

- یک Trace کامل در UI مشاهده شده و Screenshot/Export در گزارش
- زمان تشخیص ریشه < ۵ دقیقه در محیط آزمایش

---

## آزمایش ۷ — Deploy مستقل و Rollback

### هدف

پس از [فصل ۱۴](14-containers-orchestration-and-deployment.md).

### مراحل

1. Image با Tag غیر `latest` (مثلاً digest یا semver).
2. تغییر ناسازگار API در `inventory` را Deploy کنید؛ Contract/Canary باید مانع یا Rollback را نشان دهد.
3. تغییر سازگار + Expand/Contract فیلد اختیاری.
4. Rollback Image قبلی `order` بدون بازگردانی اجباری همه.
5. Probeهای Liveness/Readiness را با قطع DB تست کنید.

### معیار موفقیت

- Rollback مستند و تکرارپذیر
- توضیح کتبی چرا `latest` خطرناک است

---

## آزمایش ۸ — CQRS و Read Model

### هدف

پس از [فصل ۱۶](16-event-driven-cqrs-and-advanced-architectures.md).

### مراحل

1. Topic/Queue برای `order.placed` و `order.cancelled`.
2. Projector جدا جدول `order_read_view` را بسازد (نام مشتری + وضعیت + جمع؛ دادهٔ مشتری می‌تواند Stub باشد).
3. `GET /order-views/{id}` فقط از Read DB بخواند.
4. Lag را با تأخیر مصنوعی Consumer اندازه بگیرید و در UI یا Header نشان دهید.
5. Read DB را پاک کنید و از Replay/Outbox Archive بازسازی کنید.

### معیار موفقیت

- Query بدون JOIN به DBهای Write دیگران
- Rebuild موفق Projection
- عدد Lag در گزارش

---

## آزمایش ۹ — Threat Model و Tabletop Incident

### هدف

پس از [فصل ۱۲ و ۱۸](18-threat-model-incidents-and-anti-patterns.md).

### مراحل

1. برای Checkout یک Threat Model یک‌صفحه‌ای بنویسید.
2. Network را عمداً Flat فرض کنید؛ سه کنترل کمبود را فهرست کنید.
3. Tabletop ۳۰ دقیقه‌ای: «Token سرویس inventory در Log عمومی نشت کرد».
4. Playbook Containment را بدون اجرای مخرب واقعی روی کاغذ اجرا کنید.
5. یک Anti-Pattern سیستم خود را با طرح ۹۰ روزه اصلاح بنویسید.

### معیار موفقیت

- سند Threat + صورت‌جلسه Tabletop + Playbook به‌روز

---

## پروژهٔ Expert پایانی

### شرح

یک «فروشگاه آزمایشی» با الزامات زیر بسازید یا تکمیل کنید:

| الزام | جزئیات |
|-------|--------|
| سرویس‌ها | حداقل Order، Inventory، Payment + Gateway |
| داده | DB per service + Outbox/Inbox |
| جریان | Saga موفق و شکست‌خورده |
| خواندن | یک Read Model برای «سفارش‌های اخیر» |
| کیفیت | حداقل یک Contract Test در CI |
| مشاهده‌پذیری | Trace سراسری + RED + Alert آزمایشی |
| امنیت | هویت سرویس به سرویس (حتی Shared Secret چرخش‌پذیر یا mTLS محلی) |
| عملیات | سند Runbook و هزینهٔ تقریبی ماهانه محیط |
| تکامل | ADR برای «چرا ES کامل نیست / چرا CQRS سبک هست» |

### معیار پذیرش Expert

- داور مستقل (هم‌تیمی) با [چک‌لیست فصل ۲۰](20-reference-glossary-and-checklists.md) Pass می‌دهد.
- GameDay: قطع Broker به مدت ۲ دقیقه؛ سیستم بدون فساد داده Recover می‌شود.
- توضیح شفاهی ۱۵ دقیقه‌ای Trade-offها بدون اسلاید بازاری.

---

## الگوی گزارش و مسیر پیشرفت

```text
Lab:
Date / Operator:
Environment:
Objective:
Steps and commands:
Expected:
Actual:
Evidence (trace id / logs / screenshots):
Failure injected:
Root cause / learning:
Cleanup:
PASS / FAIL
```

### مسیر پیشنهادی

| سطح | آزمایش‌ها | فصل‌های پشتیبان |
|-----|-----------|------------------|
| مبانی | ۱–۲ | ۵، ۶، ۸، ۱۵ |
| داده و تاب‌آوری | ۳–۵ | ۹، ۱۰ |
| عملیات | ۶–۷ | ۱۳، ۱۴ |
| Expert | ۸–۹ + پروژه | ۱۶، ۱۷، ۱۸ |

پس از اتمام، برای مرور فشرده به [فصل ۲۰ — مرجع، واژه‌نامه و چک‌لیست‌ها](20-reference-glossary-and-checklists.md) بروید.

---

← [فصل قبل: مدل تهدید و Anti-Pattern](18-threat-model-incidents-and-anti-patterns.md) | [فصل بعد: مرجع فشرده و چک‌لیست‌ها](20-reference-glossary-and-checklists.md) →
