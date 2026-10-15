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

# پیش‌نیازها و مبانی سیستم‌های توزیع‌شده

این فصل پایهٔ ذهنی لازم برای فهم **Microservices (ریزسرویس‌ها)** را می‌سازد؛ پیش از آنکه دربارهٔ مرز سرویس یا Kubernetes صحبت کنیم، باید بدانیم وقتی دو **Process (فرایند)** به‌جای فراخوانی درون‌حافظه‌ای از طریق **Network (شبکه)** با هم صحبت می‌کنند، چه قوانین جدیدی حاکم می‌شود. هنوز طراحی Microservice نداریم؛ فقط انگیزه و هزینهٔ توزیع‌شدگی را روشن می‌کنیم.

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [فرایند درون‌ماشین در برابر ارتباط شبکه‌ای](#۲-فرایند-درونماشین-در-برابر-ارتباط-شبکهای)
3. [HTTP و API به‌عنوان قرارداد بین فرایندها](#۳-http-و-api-بهعنوان-قرارداد-بین-فرایندها)
4. [Latency، Bandwidth و مدل ذهنی تأخیر](#۴-latency-bandwidth-و-مدل-ذهنی-تأخیر)
5. [Partial Failure و Fallacies of Distributed Computing](#۵-partial-failure-و-fallacies-of-distributed-computing)
6. [Timeout، Retry و Idempotency مقدماتی](#۶-timeout-retry-و-idempotency-مقدماتی)
7. [Consistency در برابر Availability](#۷-consistency-در-برابر-availability)
8. [Container در برابر VM](#۸-container-در-برابر-vm)
9. [Logs، Metrics و Traces](#۹-logs-metrics-و-traces)
10. [چرا سیستم‌های توزیع‌شده سخت‌اند](#۱۰-چرا-سیستمهای-توزیعشده-سختاند)
11. [مثال‌های عملی و آزمایش فکری](#۱۱-مثالهای-عملی-و-آزمایش-فکری)
12. [خطاهای رایج مبتدیان](#۱۲-خطاهای-رایج-مبتدیان)
13. [تمرین‌ها](#۱۳-تمرینها)
14. [جمع‌بندی](#۱۴-جمعبندی)
15. [خروجی پایان فصل](#۱۵-خروجی-پایان-فصل)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- تفاوت فراخوانی تابع درون یک Process و فراخوانی **Remote Procedure Call (RPC/فراخوانی دور)** از طریق شبکه را با مثال توضیح دهید؛
- ساختار یک درخواست **HTTP (پروتکل انتقال ابرمتن)** و مفهوم **REST (سبک معماری)** را در سطح کاربردی بشناسید؛
- **Latency (تأخیر)** و **Bandwidth (پهنای باند)** را از هم تفکیک کنید و اثر آن‌ها بر طراحی API را بیان کنید؛
- **Partial Failure (خرابی جزئی)** را تعریف کنید و توضیح دهید چرا «یا همه چیز درست است یا هیچ‌چیز» در شبکه برقرار نیست؛
- **Timeout (مهلت زمانی)**، **Retry (تلاش مجدد)** و **Idempotency (یک‌بار‌اجرایی منطقی)** را به‌عنوان ابزار اولیهٔ طراحی نام ببرید؛
- شهود **Consistency (سازگاری)** در برابر **Availability (دسترس‌پذیری)** را در سناریوی ساده توضیح دهید؛
- تفاوت **Container (کانتینر)** و **Virtual Machine (ماشین مجازی)** را برای استقرار سرویس‌ها بیان کنید؛
- تفاوت **Log (گزارش)**، **Metric (معیار)** و **Trace (ردیابی)** را تشخیص دهید؛
- حداقل پنج دلیل اصلی سختی **Distributed System (سیستم توزیع‌شده)** را فهرست کنید.

## پیش‌نیاز

این فصل اول مجموعه است و به فصل قبلی نیاز ندارد. آشنایی ابتدایی با برنامه‌نویسی، مفهوم Server/Client و Database Transaction (تراکنش پایگاه‌داده) مفید است؛ اگر این مفاهیم برایتان تازه است، هم‌زمان با مطالعهٔ این فصل، مبانی HTTP و SQL را از منابع عمومی تکمیل کنید.

برای نقشهٔ کامل مجموعه به [راهنمای Microservices](00-README.md) مراجعه کنید.

## ۲. فرایند درون‌ماشین در برابر ارتباط شبکه‌ای

### ۲.۱ Process چیست؟

**Process** یک برنامهٔ در حال اجرا با حافظهٔ مجزا، فایل‌توصیف‌گر و شناسهٔ سیستم‌عامل است. وقتی در یک Monolith (یک‌پارچه) تابع `calculateTotal()` را صدا می‌زنید:

1. پارامترها در **Stack (پشته)** یا Heap (انباره) همان Process کپی می‌شوند؛
2. کنترل به آدرس تابع می‌رود؛
3. نتیجه در میکروثانیه یا میلی‌ثانیه برمی‌گردد؛
4. اگر تابع Exception (استثنا) بیندازد، Stack Trace (رد پشته) در همان Process قابل مشاهده است.

این مدل **In-Process Communication (ارتباط درون‌فرایندی)** نامیده می‌شود. فرض‌های ضمنی:

- فراخوانی یا موفق می‌شود یا با خطای هم‌زمان شکست می‌خورد؛
- حالت «نمی‌دانم موفق شد یا نه» تقریباً وجود ندارد؛
- هزینهٔ ارتباط ناچیز است؛
- همهٔ کد از یک **Memory Space (فضای حافظه)** استفاده می‌کند.

### ۲.۲ وقتی Process دیگر روی ماشین یا میزبان جدا است

در **Inter-Process Communication (IPC/ارتباط بین‌فرایندی)** از طریق شبکه:

1. داده باید **Serialize (سریال‌سازی)** شود؛
2. از Kernel (هسته) شبکه عبور کند؛
3. ممکن است از Router (مسیریاب)، Load Balancer (متعادل‌کنندهٔ بار) و Firewall (فایروال) بگذرد؛
4. در Process مقصد **Deserialize (وا‌سریال‌سازی)** شود؛
5. پاسخ مسیر برگشت را طی کند.

```mermaid
sequenceDiagram
 participant A as Service A (Process)
 participant N as Network
 participant B as Service B (Process)
 A->>N: Serialize + Send Request
 Note over N: Latency, Packet Loss, Timeout
 N->>B: Deliver (maybe)
 B->>N: Serialize + Send Response
 N->>A: Response (maybe)
 Note over A: Was it success? Unknown if timeout
```

### ۲.۳ جدول مقایسهٔ ذهنی

| ویژگی | In-Process | Over Network |
|--------|------------|--------------|
| تأخیر | میکروثانیه–میلی‌ثانیه | میلی‌ثانیه–ثانیه |
| قطعیت نتیجه | بله/خیر | بله/خیر/**نامعلوم** |
| اشتراک حافظه | بله | خیر |
| Scaling مستقل | خیر (معمولاً) | بله |
| Deploy مستقل | خیر | بله (هدف Microservices) |
| Debugging | Stack Trace واحد | چند سیستم، Trace لازم |

> Microservices معماری شبکه‌محور است. هر «فراخوانی سادهٔ سرویس» در واقع یک قرارداد شبکه با هزینه و ریسک است.

### ۲.۴ Localhost توهم امنیت نیست

حتی `http://localhost:8080` هنوز شبکه است؛ فقط Latency کمتر دارد. در Production، سرویس‌ها روی Host (میزبان)های مختلف، Zone (ناحیه)های Availability و حتی Region (منطقه)های جغرافیایی جدا قرار می‌گیرند. طراحی را برای شبکهٔ واقعی انجام دهید، نه فقط برای لپ‌تاپ توسعه‌دهنده.

## ۳. HTTP و API به‌عنوان قرارداد بین فرایندها

### ۳.۱ HTTP در یک نگاه

**HTTP** پروتکل متنی/باینری برای درخواست–پاسخ است. یک درخواست معمولاً شامل:

- **Method (متد)**: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`؛
- **URL (نشانی)**: مسیر منبع؛
- **Headers (سرآیندها)**: metadata مثل `Content-Type`, `Authorization`؛
- **Body (بدنه)**: payload اختیاری (مثلاً JSON).

پاسخ شامل **Status Code (کد وضعیت)**، Headers و Body است.

| کد | معنی رایج | نکتهٔ Microservices |
|----|-----------|---------------------|
| 200 | موفق | برای Query |
| 201 | ایجاد شد | پس از Create |
| 400 | درخواست نامعتبر | Validation سمت Client |
| 401/403 | احراز هویت/مجوز | Identity بین سرویس‌ها |
| 404 | یافت نشد | مرز API یا Routing |
| 409 | تعارض | Race در داده |
| 429 | محدودیت نرخ | Backpressure |
| 500 | خطای سرور | ممکن است Retry شود |
| 503 | سرویس موقتاً در دسترس نیست | Circuit Breaker |

### ۳.۲ REST به‌عنوان قرارداد

**REST** منابع را با URL شناسایی می‌کند و با HTTP Method معنی می‌دهد:

```http
GET    /orders/42          → خواندن سفارش
POST   /orders             → ایجاد سفارش
PUT    /orders/42          → جایگزینی کامل
PATCH  /orders/42          → به‌روزرسانی جزئی
DELETE /orders/42          → حذف
```

**API (Application Programming Interface/رابط برنامه‌نویسی)** قراردادی است که سرویس به بیرون اعلام می‌کند. در Microservices، API مرز مالکیت است؛ Client نباید به Database داخلی سرویس دسترسی داشته باشد.

### ۳.۳ JSON به‌عنوان lingua franca

بیشتر APIهای REST از **JSON (JavaScript Object Notation)** استفاده می‌کنند:

```json
{
  "orderId": "ord-2026-001",
  "customerId": "cust-88",
  "items": [
    { "sku": "BOOK-101", "quantity": 2, "unitPrice": 29.99 }
  ],
  "status": "PENDING_PAYMENT"
}
```

قرارداد باید Version (نسخه)‌پذیر باشد؛ فیلدهای جدید را معمولاً می‌توان بدون شکستن Client قدیمی اضافه کرد، اما حذف یا تغییر معنای فیلد نیازمند Versioning است (فصل‌های بعد).

### ۳.۴ Sync در برابر Async (پیش‌نمایش)

- **Synchronous (هم‌زمان)**: Caller منتظر پاسخ می‌ماند؛ مدل HTTP کلاسیک.
- **Asynchronous (ناهم‌زمان)**: Caller پیام می‌فرستد و بعداً نتیجه را از Event یا Callback می‌گیرد.

هر دو در Microservices رایج‌اند؛ انتخاب بعداً عمیق‌تر می‌شود. نکتهٔ این فصل: هر Call شبکه‌ای Sync، Latency زنجیره‌ای می‌سازد.

## ۴. Latency، Bandwidth و مدل ذهنی تأخیر

### ۴.۱ تعریف

- **Latency**: زمان رفت‌وبرگشت یک درخواست (RTT).
- **Bandwidth**: حجم دادهٔ قابل انتقال در واحد زمان.

Latency برای تجربهٔ کاربر و Timeout مهم‌تر است؛ Bandwidth برای انتقال فایل بزرگ یا Payload سنگین.

### ۴.۲ Latency در زنجیره

فرض کنید هر Call شبکه‌ای ۵۰ms Latency دارد (optimistic برای WAN):

| تعداد Hop | Latency تجمعی (فقط شبکه) |
|-----------|--------------------------|
| 1 | 50ms |
| 3 | 150ms |
| 10 | 500ms |

اگر هر سرویس ۲۰ms پردازش CPU هم داشته باشد، ۱۰ سرویس Sync ≈ ۷۰۰ms فقط برای یک User Request. این دلیل **API Composition (ترکیب API)**، **Caching (کش)** و **Async** است.

### ۴.۳ Chatty API Anti-Pattern

«Chatty» یعنی API که برای یک عمل کاربر، ده‌ها Call کوچک می‌خواهد:

```
GET /users/1
GET /users/1/orders
GET /orders/5/items
GET /products/101
...
```

در Monolith یک JOIN SQL؛ در Microservices فاجعهٔ Latency. راه‌حل‌ها (بعداً): BFF، GraphQL، Aggregate API، Event-Carried State Transfer.

### ۴.۴ Payload Size

Bandwidth محدود است. ارسال ۵MB JSON در هر Request:

- فشار روی Network و Serialization؛
- فشار روی GC (Garbage Collection) در JVM/Runtime؛
- Log و Trace سنگین.

**Pagination (صفحه‌بندی)**، **Field Filtering** و **Compression (فشرده‌سازی)** از مبانی طراحی API هستند.

## ۵. Partial Failure و Fallacies of Distributed Computing

### ۵.۱ Partial Failure

در Monolith، اگر Database down شود، کل Application معمولاً down است. در سیستم توزیع‌شده:

- سرویس A سالم، B down؛
- A پاسخ داد ولی Message Broker پیام را از دست داد؛
- درخواست به B رسید و پردازش شد ولی پاسخ در مسیر برگشت Timeout شد.

**Partial Failure** یعنی بخشی از سیستم کار می‌کند و بخشی نه؛ و Caller ممکن است نتیجه را ندانست.

### ۵.۲ Fallacies of Distributed Computing

این باورهای غلط رایج‌اند (Peter Deutsch و دیگران):

1. **شبکه قابل اعتماد است** — قطع، Packet Loss و Partition رخ می‌دهد.
2. **Latency صفر است** — نیست.
3. **Bandwidth بی‌نهایت است** — نیست.
4. **شبکه امن است** — نیست؛ TLS و Auth لازم است.
5. **Topology (توپولوژی) ثابت است** — سرویس‌ها جابه‌جا و Scale می‌شوند.
6. **یک Administrator وجود دارد** — تیم‌ها و سیاست‌های متفاوت.
7. **Transport هزینهٔ صفر دارد** — Serialization و Firewall هزینه دارند.
8. **شبکه همگن است** — پروتکل‌ها، نسخه‌ها و SLA متفاوت‌اند.

### ۵.۳ Network Partition

**Network Partition (پارتیشن شبکه)** وضعیتی است که دو گروه Node (گره) یکدیگر را نمی‌بینند ولی هر دو زنده‌اند. تصمیم «کدام طرف درست است» بدون Trade-off ممکن نیست؛ پایهٔ CAP (فصل بعد).

```mermaid
graph TB
 subgraph ZoneA[Zone A]
 A1[Service A]
 A2[DB Primary]
 end
 subgraph ZoneB[Zone B]
 B1[Service B]
 B2[DB Replica]
 end
 A1 -.x.- B1
 A2 -.x.- B2
```

## ۶. Timeout، Retry و Idempotency مقدماتی

### ۶.۱ Timeout

بدون **Timeout**، Thread (رشته) یا Connection (اتصال) برای همیشه Block (مسدود) می‌ماند؛ **Cascading Failure (خرابی زنجیره‌ای)**:

```
User → Gateway (wait) → Order (wait) → Payment (hang forever)
```

همهٔ Connection Poolها پر می‌شوند و کل سیستم از کار می‌افتد.

**قاعدهٔ اول**: هر Call شبکه‌ای Timeout داشته باشد. Timeout باید از SLA End-to-End کوچک‌تر باشد و در زنجیره **Propagate (منتقل)** شود.

```python
# مثال مفهومی — Deadline در زنجیره
import requests

def call_payment(deadline_ms: int):
    remaining = calculate_remaining(deadline_ms)
    return requests.post(
        "https://payment/api/charge",
        json={"amount": 100},
        timeout=remaining / 1000.0  # seconds
    )
```

### ۶.۲ Retry

**Retry** وقتی منطقی است که:

- خطا **Transient (گذرا)** باشد (503، Timeout شبکه)؛
- عملیات **Idempotent** باشد یا **Idempotency Key** داشته باشید.

Retry بدون Idempotency:

```
POST /payments  → Timeout (شاید پرداخت انجام شده)
Retry POST      → دوبار پرداخت!
```

### ۶.۳ Idempotency

**Idempotency**: اجرای چندبارهٔ یک درخواست، همان اثر یک‌بار اجرا را دارد.

| Method | Idempotent معمولاً؟ |
|--------|---------------------|
| GET | بله |
| PUT | بله (با ID ثابت) |
| DELETE | بله |
| POST | خیر (مگر Key) |

**Idempotency Key** در Header:

```http
POST /payments
Idempotency-Key: pay-req-abc-123
Content-Type: application/json

{"orderId": "ord-1", "amount": 50000}
```

سرویس Payment اولین بار پردازش می‌کند؛ Retry با همان Key همان پاسخ ذخیره‌شده را برمی‌گرداند.

### ۶.۴ Retry با Backoff

**Exponential Backoff (پس‌رفت نمایی)** + **Jitter (پراکندگی تصادفی)** از Thundering Herd (هجوم هم‌زمان Retry) جلوگیری می‌کند:

```
Attempt 1: wait 100ms ± jitter
Attempt 2: wait 200ms ± jitter
Attempt 3: wait 400ms ± jitter
Max attempts: 3
```

## ۷. Consistency در برابر Availability

### ۷.۱ CAP Theorem (شهود)

**CAP** می‌گوید در حضور **Partition**، بین **Consistency** قوی و **Availability** باید Trade-off کنید:

- **Consistency (C)**: همهٔ Clientها دادهٔ یکسان ببینند.
- **Availability (A)**: هر درخواست پاسخ (موفق/خطا) بگیرد، نه Timeout بی‌پایان.
- **Partition tolerance (P)**: سیستم با قطع شبکه کار کند.

در عمل P اجباری است؛ پس یا C یا A فداء می‌شود.

### ۷.۲ مثال بانکی ساده

دو Replica؛ Partition بین آن‌ها:

- **CP**: یک طرف Write را رد می‌کند تا Split Brain نشود؛ Availability کم می‌شود.
- **AP**: هر دو Write می‌پذیرند؛ بعداً Reconciliation (آشتی) لازم است.

Microservices معمولاً **Eventual Consistency (سازگاری نهایی)** می‌پذیرند: داده در نهایت هم‌خوان می‌شود، نه لحظه‌ای.

### ۷.۳ ACID در Monolith در برابر BASE در توزیع

| Monolith DB | Distributed |
|-------------|-------------|
| ACID Transaction | Saga، Outbox، Compensating Action |
| یک Commit | چند سرویس، چند Commit |
| Rollback ساده | جبران دستی/خودکار |

این فصل فقط شهود می‌دهد؛ Saga در فصل ۹.

### ۷.۴ PACELC

توسعهٔ CAP: اگر Partition نباشد، بین **Latency (L)** و **Consistency (C)** Trade-off وجود دارد. بسیاری از سیستم‌های Production در حالت عادی Latency را فدای C می‌کنند (Read Replica با Lag).

## ۸. Container در برابر VM

### ۸.۱ Virtual Machine

**VM** شامل Guest OS کامل روی **Hypervisor** است:

- ایزolation قوی؛
- Boot و Memory سنگین‌تر؛
- مناسب Multi-Tenant با نیاز امنیتی سخت.

### ۸.۲ Container

**Container** Processهای ایزوله با **Namespace** و **Cgroup** روی Kernel مشترک Host:

- Start سریع‌تر؛
- Image کوچک‌تر؛
- Density (تراکم) بالاتر روی یک Host.

Microservices اغلب در Container Deploy می‌شوند؛ VM هنوز برای Edge یا Legacy رایج است.

### ۸.۳ Image و Orchestration (پیش‌نمایش)

- **Image**: فایل‌سیستم لایه‌ای + Metadata (مثلاً OCI).
- **Pod/Container**: یک یا چند Process در Runtime.
- **Orchestrator** (مثل Kubernetes): Scheduling، Health Check، Scaling.

Container «Microservice» نمی‌سازد؛ فقط Packaging و Deploy را آسان‌تر می‌کند.

| | VM | Container |
|---|-----|-----------|
| ایزolation | سخت‌افزار/مجازی کامل | Kernel مشترک |
| زمان Start | دقیقه | ثانیه |
| سربار OS | Guest OS کامل | فقط App deps |
| Use case | Legacy، Compliance | Microservices، CI |

## ۹. Logs، Metrics و Traces

### ۹.۱ Logs

**Log** رویداد گسسته با Timestamp و Context:

```
2026-08-02T14:32:01Z INFO order-service orderId=42 status=CREATED userId=88
```

در توزیع‌شده، Log پراکنده است؛ **Centralized Logging (لاگ متمرکز)** لازم است. **Structured Log (JSON)** Query را آسان می‌کند.

### ۹.۲ Metrics

**Metric** عدد سری زمانی:

- Request rate (RPS)
- Error rate
- Latency p50, p95, p99
- Queue depth
- CPU/Memory

**Alert (هشدار)** روی Metric (مثلاً Error rate > 1% برای 5 دقیقه).

### ۹.۳ Traces

**Distributed Trace** مسیر یک Request در چند سرویس:

```
TraceID: abc123
  Gateway     12ms
    Order     45ms
      Payment 120ms
      Inventory 30ms
```

**Correlation ID** / **Trace ID** باید بین سرویس‌ها Propagate شود. بدون Trace، Debug «کند بود» غیرممکن است.

### ۹.۴ سه ستون Observability

| ستون | سوال | ابزار نمونه |
|------|------|-------------|
| Logs | چه اتفاقی افتاد؟ | ELK، Loki |
| Metrics | سیستم چ how است؟ | Prometheus، Datadog |
| Traces | کجا کند/خراب شد؟ | Jaeger، Zipkin |

Observability پیش‌نیاز Microservices است، نه Phase 2.

## ۱۰. چرا سیستم‌های توزیع‌شده سخت‌اند

### ۱۰.۱ دلایل اصلی

1. **عدم قطعیت**: Timeout ≠ Failure قطعی.
2. **Clock Skew**: زمان سرورها یکسان نیست؛ ترتیب Event سخت.
3. **Concurrency (هم‌زمانی)**: Race بین سرویس‌ها بدون Transaction مشترک.
4. **Version Skew**: سرویس A v2 با B v1 صحبت می‌کند.
5. **Operational Surface**: Deploy، Config، Secret، Certificate برای N سرویس.
6. **Testing**: محیط Integration شکننده؛ Contract Test لازم.
7. **Security**: Attack Surface بزرگ‌تر؛ Trust بین سرویس‌ها.
8. **Data Ownership**: JOIN بین DBها ممکن نیست؛ Denormalization و Event.

### ۱۰.۲ Distributed Systems Are a UX Problem Too

کاربر انتظار Monolith دارد («بعد از Pay، فوراً Invoice»). در Eventual Consistency ممکن است چند ثانیه تأخیر باشد. UX و Copy (متن UI) باید واقعیت را توضیح دهند.

### ۱۰.۳ چک‌لیست «آیا آمادهٔ توزیع هستیم؟»

- [ ] Timeout روی همهٔ Callهای خروجی
- [ ] Correlation/Trace ID در Header
- [ ] Log متمرکز با Search
- [ ] Metric برای Latency و Error هر Endpoint
- [ ] Runbook برای Partial Failure
- [ ] Idempotency برای عملیات مالی/حساس
- [ ] Health Check (`/health`, `/ready`) برای هر سرویس

## ۱۱. مثال‌های عملی و آزمایش فکری

### ۱۱.۱ آزمایش Timeout

دو سرویس Mock بسازید؛ Payment عمداً ۱۰ ثانیه Sleep کند. Gateway با Timeout 2s:

- User چه می‌بیند؟
- آیا Order ایجاد شده؟
- آیا Payment انجام شده؟

بدون Idempotency و Saga، پاسخ «شاید» است — این واقعیت است.

### ۱۱.۲ آزمایش Partial Failure با `curl`

```bash
curl -v --max-time 3 http://order-service:8080/orders \
  -H "Content-Type: application/json" \
  -d '{"customerId":"c1","items":[{"sku":"X","qty":1}]}'
```

`--max-time` همان Timeout Client است. در Production Client Library و Service Mesh هم Deadline دارند.

### ۱۱.۳ مدل ذهنی «Envelope»

هر Call شبکه‌ای را یک پاکت در نظر بگیرید:

```
[TraceID | Auth | Payload | Deadline]
```

اگر یکی از این‌ها Missing باشد، Debug و Security هر دو suffer می‌کنند.

## ۱۲. خطاهای رایج مبتدیان

| خطا | چرا بد است | جایگزین |
|-----|------------|---------|
| بدون Timeout | Cascading Failure | Timeout + Circuit Breaker |
| Retry روی POST بدون Key | Duplicate Side Effect | Idempotency Key |
| فرض Success بعد از Timeout | دادهٔ ناسازگ | Query وضعیت، Saga |
| Log فقط در stdout بدون جمع‌آوری | Debug در Prod غیرممکن | Central Log |
| اندازه Payload بزرگ | Latency و Cost | Pagination |
| `localhost` در Config Production | شکست در Deploy | Service Name/DNS |
| یک Metric «CPU» برای همه | Blind Spot | RED/USE per service |

## ۱۳. تمرین‌ها

### تمرین ۱ — Latency Budget

User SLA: ۳۰۰ms. Gateway 20ms، ۳ Call Sync هر کدام 50ms شبکه + 30ms CPU. آیا در Budget می‌گیرید؟ اگر نه، چه تغییری پیشنهاد می‌دهید؟

### تمرین ۲ — Idempotency Design

عملیات «رزرو موجودی» با POST. Timeout بعد از Retry. چه Key و چه Response Cache لازم است؟

### تمرین ۳ — CAP Scenario

دو Datacenter؛ Partition ۵ دقیقه. سفارش در هر دو ثبت شود. چه Consistency به User نشان می‌دهید؟

### تمرین ۴ — Observability

یک Trace با ۵ Span طراحی کنید: Browser → Gateway → Order → Payment → Notification. چه Span Name و Attribute می‌گذارید؟

<details>
<summary>راهنمای کوتاه (کلیک برای باز کردن)</summary>

**تمرین ۱**: 20 + 3×(50+30) = 260ms — در Budget، ولی حاشیه کم؛ Cache یا Parallel Call.

**تمرین ۲**: Key مثل `reserve-{orderId}`؛ Store نتیجه ۲۴h؛ Retry همان پاسخ.

**تمرین ۳**: AP با Reconciliation؛ UI «در حال پردازش»؛ CP با Reject یک طرف.

**تمرین ۴**: `http.server` attributes: `http.method`, `http.status_code`, `order.id`.

</details>

## ۱۴. جمع‌بندی

Microservices روی **Network** بنا می‌شود؛ هر Call ساده در Monolith در توزیع‌شده شامل Serialization، Latency، احتمال Partial Failure و نیاز به Timeout/Idempotency است. **HTTP/REST** قرارداد رایج Sync است؛ **Logs، Metrics و Traces** سه ستون Observability‌اند. **Consistency** و **Availability** در Partition با هم Trade-off دارند. **Container** Packaging را سبک می‌کند اما پیچیدگی توزیع را حذف نمی‌کند.

قبل از «شکستن Monolith»، این Fallacies و ابزارهای پایه را بپذیرید؛ در غیر این صورت Distributed Monolith با Debug غیرممکن می‌سازید.

## ۱۵. خروجی پایان فصل

پس از این فصل:

- می‌دانید چرا «فقط HTTP بزن بین دو سرویس» ساده‌انگارانه است؛
- Timeout، Retry و Idempotency را در هر طراحی شبکه‌ای یادآوری می‌کنید؛
- Log/Metric/Trace را از هم تفکیک و Correlation ID را الزامی می‌دانید؛
- برای CAP و Eventual Consistency شهود دارید و آمادهٔ [فصل ۲](02-monolith-soa-and-microservices-landscape.md) هستید.

---

**قبلی:** [راهنمای مجموعه](00-README.md)  
**بعدی:** [منظرهٔ Monolith، SOA و Microservices](02-monolith-soa-and-microservices-landscape.md)
