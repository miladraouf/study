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

# ۱۱. Service Discovery (کشف سرویس)، Config (پیکربندی) و Service Mesh (شبکهٔ سرویس)

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [چرا Discovery و Config در Microservices حیاتی‌اند؟](#چرا-discovery-و-config-در-microservices-حیاتی‌اند)
4. [Client-side Discovery (کشف سمت کلاینت)](#client-side-discovery-کشف-سمت-کلاینت)
5. [Server-side Discovery (کشف سمت سرور)](#server-side-discovery-کشف-سمت-سرور)
6. [DNS و Kubernetes Service (سرویس کوبرنتیز)](#dns-و-kubernetes-service-سرویس-کوبернتیز)
7. [Externalized Configuration (پیکربندی بیرونی‌شده)](#externalized-configuration-پیکربندی-بیرونی‌شده)
8. [Secret (راز) در برابر Config (پیکربندی)](#secret-راز-در-برابر-config-پیکربندی)
9. [Feature Flag (پرچم قابلیت) به‌اختصار](#feature-flag-پرچم-قابلیت-به‌اختصار)
10. [Service Mesh (شبکهٔ سرویس)؛ مفاهیم Istio و Linkerd](#service-mesh-شبکهٔ-سرویس-مفاهیم-istio-و-linkerd)
11. [mTLS، Traffic Management و Observability Sidecar](#mtls-traffic-management-و-observability-sidecar)
12. [چه زمانی Mesh اضافه است؟](#چه-زمانی-mesh-اضافه-است)
13. [Health Check (بررسی سلامت)؛ Liveness و Readiness](#health-check-بررسی-سلامت-liveness-و-readiness)
14. [خطاهای رایج و دام‌های عملیاتی](#خطاهای-رایج-و-دام‌های-عملیاتی)
15. [تمرین‌های عملی](#تمرین‌های-عملی)
16. [جمع‌بندی](#جمع‌بندی)
17. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- تفاوت **Client-side Discovery** (کشف سمت کلاینت) و **Server-side Discovery** (کشف سمت سرور) را با Trade-off (موازنه) توضیح دهید.
- نقش **DNS (Domain Name System)**، **Load Balancer (متعادل‌کنندهٔ بار)** و **Kubernetes Service** را در مسیر درخواست ترسیم کنید.
- **Externalized Configuration** (پیکربندی بیرونی‌شده) را از Secret (راز) تفکیک و هر کدام را درست مدیریت کنید.
- مفاهیم **Service Mesh** (شبکهٔ سرویس) شامل **Sidecar (پروکسی کناری)**، **mTLS (TLS متقابل)** و **Traffic Policy (سیاست ترافیک)** را در سطح تصمیم‌گیری بفهمید.
- **Liveness Probe (پروب زنده‌بودن)** و **Readiness Probe (پروب آمادگی)** را طوری تنظیم کنید که Deploy (استقرار) پایدار و Rollout (گسترش تدریجی) ایمن بماند.
- تشخیص دهید چه زمانی Mesh ارزش هزینهٔ عملیاتی دارد و چه زمانی Overkill (بیش از حد) است.

> **قاعدهٔ طراحی:** در Microservices، آدرس سرویس‌ها **دادهٔ پویا** است؛ نه ثابت در کد. هر جا IP یا Hostname سخت‌کد شده باشد، Scale (مقیاس‌دهی) و Recovery (بازیابی) شکسته می‌شود.

---

## پیش‌نیازها

- [فصل ۱۰: الگوهای Resilience و Fault Tolerance](10-resilience-patterns-and-fault-tolerance.md) — Timeout، Retry، Circuit Breaker و Bulkhead.
- [فصل ۶: ارتباط هم‌زمان](06-synchronous-communication-rest-grpc-graphql.md) — HTTP/gRPC و Load Balancing در سطح Application (برنامه).
- آشنایی پایه با Container (کانتینر) و مفاهیم Kubernetes (کوبرنتیز) مفید است؛ جزئیات عمیق در [فصل ۱۴](14-containers-orchestration-and-deployment.md) تکمیل می‌شود.

---

## چرا Discovery و Config در Microservices حیاتی‌اند؟

در Monolith (یک‌پارچه)، یک Process (فرآیند) و یک Deployment Unit (واحد استقرار) دارید؛ آدرس‌ها ثابت‌اند. در Microservices:

1. **Instance (نمونه)**ها می‌آیند و می‌روند — Auto Scaling (مقیاس‌دهی خودکار)، Crash (خرابی) و Rolling Update (به‌روزرسانی تدریجی).
2. **چند نسخه** هم‌زمان ممکن است در Production باشند — Canary (استقرار آزمایشی) یا Blue-Green.
3. **محیط‌ها** (Development، Staging، Production) پیکربندی متفاوت دارند بدون Build (ساخت) مجدد Image (تصویر).
4. **سرویس‌ها** به یکدیگر وابسته‌اند؛ Client باید بداند «الان کجا سرویس X را پیدا کند؟».

سه مسئلهٔ جدا اما مرتبط:

| مسئله | سؤال | ابزار/الگوی رایج |
|-------|------|------------------|
| **Discovery (کشف)** | آدرس Instanceهای سالم کدام‌اند؟ | Registry، DNS، K8s Service، Mesh |
| **Config (پیکربندی)** | Timeout، Feature، URL غیرسری چیست؟ | ConfigMap، Consul KV، Spring Cloud Config |
| **Secret (راز)** | Password، API Key، Certificate کجاست؟ | Vault، K8s Secret، Cloud Secret Manager |

---

## Client-side Discovery (کشف سمت کلاینت)

در این الگو، **Client (کلاینت)** — یا کتابخانهٔ Embedded (جاسازی‌شده) در Application — مسئول یافتن Instanceهای سالم و انتخاب یکی برای درخواست است.

### جریان کار

```mermaid
sequenceDiagram
 participant C as Client Service
 participant R as Service Registry
 participant P as Provider Instances

 C->>R: Query service "orders"
 R-->>C: List of healthy instances
 C->>C: Load balance locally
 C->>P: HTTP/gRPC request
 P-->>C: Response
 P->>R: Heartbeat / register
```

### مثال مفهومی

Client از Registry (ثبت‌نام‌گاه) لیست `orders-service: [10.0.1.5:8080, 10.0.1.7:8080]` می‌گیرد؛ با Round Robin (چرخشی) یا Least Connections (کمترین اتصال) یکی را انتخاب می‌کند.

### مزایا

- **کنترل در Application:** الگوریتم Load Balance، Retry روی Instance دیگر، و Circuit Breaker در همان لایه.
- **کم‌ترین Hop (پرش) شبکه** نسبت به Proxy اضافی — اگر Registry Cache (کش) داشته باشید.
- **شفافیت** برای تیم توسعه در صورت استفاده از SDK (کیت توسعه) استاندارد.

### معایب

- **Coupling (جفت‌شدگی)** Client به Registry و پروتکل Discovery — هر زبان/فریم‌ورک باید پشتیبانی شود.
- **منطق شبکه در کد کسب‌وکار** — اگر مراقب نباشید، Business Logic (منطق کسب‌وکار) با Infrastructure (زیرساخت) قاطی می‌شود.
- **به‌روزرسانی Registry** باید سریع و قابل‌اعتماد باشد؛ Cache Stale (کهنه) باعث درخواست به Instance مرده می‌شود.

### پیاده‌سازی‌های رایج

- **Netflix Eureka** + Ribbon (در اکوسیستم JVM).
- **Consul** با Agent Sidecar یا Client Library.
- **etcd** + custom client (در Kubernetes control plane).

---

## Server-side Discovery (کشف سمت سرور)

در این الگو Client به **یک آدرس ثابت** (Load Balancer یا Virtual IP) درخواست می‌زند؛ لایهٔ میانی Instance مناسب را انتخاب می‌کند.

### جریان کار

```mermaid
sequenceDiagram
 participant C as Client
 participant LB as Load Balancer / Router
 participant R as Registry
 participant P as Provider Instances

 C->>LB: Request to stable endpoint
 LB->>R: Optional health lookup
 LB->>P: Forward to healthy instance
 P-->>LB: Response
 LB-->>C: Response
```

### مزایا

- **Client ساده** — فقط یک URL می‌داند؛ مناسب Mobile App و Third-party Client.
- **متمرکزسازی Policy** — TLS Termination (پایان TLS)، Rate Limit (محدودیت نرخ)، WAF (فایروال برنامه) در یک نقطه.
- **زبان‌agnostیک** — نیازی به Library Discovery در هر سرویس نیست.

### معایب

- **Single Point of Failure (نقطهٔ تک‌خرابی)** اگر Load Balancer HA (با دسترس‌پذیری بالا) نباشد.
- **Hop اضافی** و گاه Latency (تأخیر) بیشتر.
- **Observability** ممکن است در Proxy پنهان شود مگر Header و Trace Propagation (انتشار ردیابی) درست باشد.

### مثال‌ها

- **AWS ELB/ALB** + Target Group.
- **NGINX / HAProxy** جلوی Pool (مجموعه) Instance.
- **Kubernetes Service** + kube-proxy یا dataplane مدرن (eBPF، IPVS).

---

## DNS و Kubernetes Service (سرویس کوبرنتیز)

### DNS به‌عنوان Discovery

**DNS (Domain Name System)** نام را به IP (یا CNAME) تبدیل می‌کند. در Microservices:

- `orders.internal` → Virtual IP یا Load Balancer.
- **TTL (Time To Live)** کوتاه = به‌روزرسانی سریع‌تر اما Query (پرس‌وجو) بیشتر.
- **SRV Record** می‌تواند Port و Weight (وزن) بدهد؛ در عمل کمتر از HTTP/gRPC Registry استفاده می‌شود.

محدودیت DNS:

- **Cache** در Client و Resolver باعث تأخیر در حذف Instance مرده می‌شود.
- **Health Check** ندارد؛ فقط Resolution (تبدیل نام).
- برای **Stateful (حالت‌دار)** یا **Shard-aware (آگاه از پارتیشن)** Routing کافی نیست.

### Kubernetes Service

در Kubernetes، **Service** یک Abstraction (انتزاع) برای دسترسی پایدار به Pod (پاد)های پشت Label Selector (انتخابگر برچسب) است.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: orders-service
  namespace: production
spec:
  selector:
    app: orders
    version: stable
  ports:
    - name: http
      port: 80
      targetPort: 8080
  type: ClusterIP
```

- **ClusterIP:** آدرس داخلی Cluster؛ `orders-service.production.svc.cluster.local`.
- **Headless Service (`clusterIP: None`):** DNS مستقیم به IP هر Pod — برای StatefulSet یا Client-side Discovery.
- **NodePort / LoadBalancer:** دسترسی خارج Cluster.

**kube-proxy** (یا جایگزین Cilium/Calico) ترافیک Virtual IP را به Endpoint (نقطهٔ پایانی) سالم هدایت می‌کند. **EndpointSlice** لیست Podهای آماده را نگه می‌دارد؛ با Readiness Probe هم‌راستا است.

### DNS در Cluster

CoreDNS (یا kube-dns) نام Service را Resolve می‌کند:

```
orders-service.production.svc.cluster.local → 10.96.45.123 (ClusterIP)
```

Pod دیگر فقط Hostname ثابت می‌زند؛ Kubernetes Discovery را انجام می‌دهد — نوعی **Server-side Discovery** در سطح Platform.

---

## Externalized Configuration (پیکربندی بیرونی‌شده)

**Externalized Configuration** یعنی رفتار Application از **Environment Variable (متغیر محیط)**، **Config Server (سرور پیکربندی)** یا **Key-Value Store (مخزن کلید-مقدار)** خوانده شود؛ نه فقط از فایل داخل Image.

### اصول

1. **Build once, deploy many** — یک Image برای همهٔ محیط‌ها؛ تفاوت در Config.
2. **تغییر بدون Rebuild** — Timeout یا Feature را با Restart/Rollout عوض کنید.
3. **Audit (ممیزی)** — چه کسی چه Configی را تغییر داد؟
4. **Versioning (نسخه‌بندی)** — Rollback Config مانند Rollback Code.

### لایه‌های Config

| لایه | مثال | تغییرپذیری |
|------|------|------------|
| **Default (پیش‌فرض)** | داخل کد یا `application.yaml` | با Release |
| **Environment** | `SPRING_PROFILES_ACTIVE=prod` | Deploy |
| **Remote** | Consul، etcd، AWS AppConfig | Runtime |
| **Override موقت** | Feature Flag، Emergency Toggle | فوری |

### الگوی ۱۲-Factor

[Twelve-Factor App](https://12factor.net/config) Config را در Environment نگه می‌دارد. در Container:

```yaml
env:
  - name: ORDERS_TIMEOUT_MS
    value: "3000"
  - name: PAYMENT_BASE_URL
    valueFrom:
      configMapKeyRef:
        name: service-routes
        key: payment.url
```

### Spring Cloud Config / Consul / Nimbus

- **Git-backed Config Server:** تاریخچه، Review، Branch per Environment.
- **Consul KV:** Watch (نظارت) و Push به Application.
- **Kubernetes ConfigMap:** ساده و نزدیک به Cluster.

### نکات عملی

- **Hot Reload (بارگذاری داغ):** همهٔ Configها را Runtime عوض نکنید؛ برخی نیاز به Restart دارند.
- **Schema (طرح)** برای Config — Validation (اعتبارسنجی) در Startup؛ Config اشتباه به کل Cluster را خراب می‌کند.
- **Hierarchy (سلسله‌مراتب):** Global → Service → Instance Override.

---

## Secret (راز) در برابر Config (پیکربندی)

| ویژگی | Config | Secret |
|-------|--------|--------|
| **حساسیت** | غیرمحرمانه | Password، Key، Token، Cert |
| **ذخیره‌سازی** | ConfigMap، plain env | Secret Manager، encrypted etcd |
| **Log** | می‌توان در Debug دید | **هرگز** در Log نریزید |
| **Rotation (چرخش)** | کم‌فشار | دوره‌ای و اجباری |
| **دسترسی** | تیم Dev/Ops | Least Privilege (حداقل امتیاز) |

### Kubernetes Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: db-credentials
type: Opaque
stringData:
  username: orders_app
  password: "<generated-strong-password>"
```

> Secret در etcd به‌صورت Base64 است نه Encryption (رمزنگاری) واقعی مگر **Encryption at Rest** فعال باشد. برای Production از **External Secret Operator** + Vault یا Cloud Secret Manager استفاده کنید.

### External Secrets

- **HashiCorp Vault:** Dynamic Secret، Lease (اجاره)، Audit.
- **AWS Secrets Manager / GCP Secret Manager / Azure Key Vault.**
- **Sealed Secrets / SOPS:** Secret رمز شده در Git.

### Anti-Pattern (الگوی اشتباه)

- Secret در Image Layer (لایهٔ تصویر) — در Registry لو می‌رود.
- Secret در Git plain text — تاریخچهٔ Git پاک نمی‌شود.
- یک Secret مشترک برای همهٔ سرویس‌ها — نقض Least Privilege.

---

## Feature Flag (پرچم قابلیت) به‌اختصار

**Feature Flag (پرچم قابلیت)** Configی است که **رفتار کد** را بدون Deploy جدید روشن/خاموش می‌کند.

### انواع

- **Release Flag:** rollout تدریجی قابلیت جدید.
- **Ops Flag:** Kill Switch (کلید قطع) در Incident.
- **Experiment Flag:** A/B Test.

### در Microservices

- Flag در **Config Service** یا **LaunchDarkly / Unleash / Flagsmith**.
- **Consistency:** همهٔ Instance یک سرویس Flag یکسان ببینند؛ Cache TTL را در نظر بگیرید.
- **مرز سرویس:** Flag در سرویس A نباید قرارداد API سرویس B را ناخودآگاه بشکند.

Feature Flag جایگزین Versioning API نیست؛ برای تغییر Breaking (ناپایدار) همچنان Contract و Version لازم است.

---

## Service Mesh (شبکهٔ سرویس)؛ مفاهیم Istio و Linkerd

**Service Mesh (شبکهٔ سرویس)** لایهٔ Infrastructure برای **Traffic (ترافیک)**، **Security (امنیت)** و **Observability (مشاهده‌پذیری)** بین سرویس‌هاست — معمولاً با **Sidecar Proxy (پروکسی کناری)** در هر Pod.

### معماری Sidecar

```mermaid
flowchart LR
 subgraph PodA["Pod: orders"]
 APP1[orders-app]
 PROXY1[envoy/linkerd-proxy]
 APP1 --> PROXY1
 end
 subgraph PodB["Pod: payment"]
 APP2[payment-app]
 PROXY2[envoy/linkerd-proxy]
 APP2 --> PROXY2
 end
 PROXY1 <-- mTLS --> PROXY2
 CONTROL[Control Plane<br/>istiod / linkerd-destination]
 CONTROL -. policy .-> PROXY1
 CONTROL -. policy .-> PROXY2
```

- **Data Plane (صفحهٔ داده):** Proxy کنار هر Instance — Envoy (در Istio) یا Linkerd proxy.
- **Control Plane (صفحهٔ کنترل):** Policy، Certificate، Service Discovery را به Proxy می‌رساند.

### Istio (ایستیو)

- Control Plane: **istiod** — Pilot، Citadel (legacy naming)، Galley ادغام شده.
- **VirtualService / DestinationRule:** Routing، Subset، Retry، Timeout در لایه Mesh.
- **PeerAuthentication / RequestAuthentication:** mTLS و JWT.
- **Telemetry:** Trace و Metric از Proxy.

### Linkerd (لینkerd)

- Proxy سبک‌تر (Rust micro-proxy).
- Control Plane ساده‌تر؛ تمرکز بر **zero-config mTLS** و Observability.
- CRD کمتر از Istio؛ منحنی یادگیری ملایم‌تر برای بسیاری از تیم‌ها.

### مقایسهٔ کوتاه

| معیار | Istio | Linkerd |
|-------|-------|---------|
| **پیچیدگی** | بالاتر | متوسط-پایین |
| **انعطاف Traffic** | بسیار بالا | خوب |
| **منابع** | سنگین‌تر | سبک‌تر |
| **اکوسیستم** | گسترده | متمرکز |

---

## mTLS، Traffic Management و Observability Sidecar

### mTLS (Mutual TLS — TLS متقابل)

- هر Sidecar **Certificate (گواهی)** از Control Plane می‌گیرد.
- ارتباط Pod-to-Pod **رمزنگاری** و **دوطرفه احراز هویت** می‌شود.
- Application نیازی به پیاده‌سازی TLS بین سرویس‌ها ندارد — **اما** باید بداند Trust Boundary (مرز اعتماد) کجاست.

### Traffic Management (مدیریت ترافیک)

- **Retry / Timeout** یکنواخت در Mesh — مراقب Retry Storm (طوفان تکرار) باشید؛ با فصل ۱۰ هماهنگ کنید.
- **Traffic Split:** ۹۰٪ v1، ۱۰٪ v2 — Canary بدون تغییر Client.
- **Fault Injection (تزریق خطا):** تست Resilience در Staging.
- **Circuit Breaking** در Envoy — هم‌پوشانی با کتابخانهٔ Application.

### Observability Sidecar

Sidecar می‌تواند بدون Instrumentation (ابزارسازی) در کد:

- **Metric:** Request rate، Latency، Error per Service pair.
- **Trace:** Span (بازه) برای هر Hop — با **Trace Context Propagation**.
- **Access Log:** هر Request ورودی/خروجی از Pod.

> Mesh Observability جایگزین **Business Metric** و **Log ساخت‌یافتهٔ Application** نیست؛ مکمل است.

---

## چه زمانی Mesh اضافه است؟

### Mesh مناسب است وقتی

- **ده‌ها سرویس** و **چند تیم**؛ Policy امنیت و Traffic باید یکنواخت باشد.
- **mTLS everywhere** الزام Compliance (انطباق) است.
- **Canary و Multi-cluster** بدون تغییر همهٔ Codebase.
- Platform Team (تیم سکو) ظرفیت Operate (به‌ره‌برداری) Control Plane را دارد.

### Mesh Overkill است وقتی

- **۵ سرویس** و یک Cluster؛ Kubernetes Service + NetworkPolicy + کتابخانه Observability کافی است.
- تیم هنوز **Config و Secret** را درست مدیریت نمی‌کند — Mesh پیچیدگی را چند برابر می‌کند.
- **Latency حساس** و Overhead Sidecar (هر Request از Proxy) قابل‌قبول نیست.
- **Debug (اشکال‌زدایی)** سخت می‌شود — «مشکل در App است یا Proxy؟»

### جایگزین‌های سبک‌تر

- **Library:** resilience4j، OpenTelemetry SDK.
- **Ingress Gateway (دروازهٔ ورود)** + **Network Policy (سیاست شبکه)**.
- **eBPF-based** observability بدون Sidecar per Pod (فناوری در حال تکامل).

---

## Health Check (بررسی سلامت)؛ Liveness و Readiness

Orchestrator (هماهنگ‌کننده) و Load Balancer باید بدانند Instance **زنده** است یا **آمادهٔ دریافت ترافیک**.

### Liveness Probe (پروب زنده‌بودن)

- **سؤال:** Process گیر نکرده؟ Deadlock (قفل مرگ) ندارد؟
- **شکست →** Container **Restart** می‌شود.
- **Endpoint:** `/health/live` — چک سبک؛ بدون وابستگی سنگین.

```yaml
livenessProbe:
  httpGet:
    path: /health/live
    port: 8080
  initialDelaySeconds: 30
  periodSeconds: 10
  failureThreshold: 3
```

### Readiness Probe (پروب آمادگی)

- **سؤال:** آیا می‌توانم Traffic بفرستم؟ DB و Cache وصل‌اند؟
- **شکست →** Instance از **Service Endpoint** حذف می‌شود؛ Restart نمی‌شود.
- **Endpoint:** `/health/ready` — چک وابستگی‌ها.

```yaml
readinessProbe:
  httpGet:
    path: /health/ready
    port: 8080
  periodSeconds: 5
  failureThreshold: 2
```

### Startup Probe (پروب راه‌اندازی)

- برای Application با **Startup طولانی** — Liveness زودتر Fail نشود.

### اشتباهات رایج

| اشتباه | پیامد |
|--------|-------|
| Liveness به DB وابسته | Restart Loop (حلقهٔ راه‌اندازی) |
| Readiness همیشه 200 | Traffic به Instance نیمه‌آماده |
| Probe سنگین | CPU مصرفی و Latency |
| یک Endpoint برای همه | تشخیص نادرست |

### gRPC Health Checking Protocol

برای gRPC از `grpc.health.v1.Health/Check` استفاده کنید — یکسان در Kubernetes و Mesh.

---

## خطاهای رایج و دام‌های عملیاتی

### ۱. Stale Registry

Instance مرده هنوز در لیست — Client Timeout می‌خورد. **Heartbeat**، **TTL** و **Deregistration on Shutdown (Graceful)** ضروری است.

### ۲. Thundering Herd (گلهٔ رعدآسا)

همهٔ Client پس از Expire Cache هم‌زمان Registry را Query می‌کنند. **Cache با Jitter (پراکندگی)** و **Watch** به‌جای Poll (نظرسنجی) مداوم.

### ۳. Config Drift (انحراف پیکربندی)

محیط‌ها بدون Git یا Audit diverge (واگرا) می‌شوند. **Infrastructure as Code** و **Config در Version Control**.

### ۴. Secret در ConfigMap

Password در ConfigMap — Incident امنیتی. جدا نگه دارید؛ RBAC (کنترل دسترسی مبتنی بر نقش) متفاوت.

### ۵. Mesh بدون Runbook

Control Plane Down — آیا ترافیک Pass-through می‌شود؟ قبل از Production سناریو را مستند کنید.

### ۶. Readiness در Rolling Update

Pod جدید Ready اعلام می‌شود قبل از Warm-up Cache — Error Spike (جهش خطا). **minReadySeconds** و **PreStop Hook** برای Drain (تخلیه).

---

## تمرین‌های عملی

### تمرین ۱ — Client vs Server Discovery

سه سرویس `gateway`، `catalog`، `inventory` دارید. برای هر سناریو الگو را انتخاب و دلیل بیاورید:

1. Mobile App مستقیم به Backend.
2. سرویس داخلی JVM به سرویس Go.
3. Third-party Partner با IP ثابت.

### تمرین ۲ — Kubernetes Service

یک Deployment با ۳ Replica و Service ClusterIP بسازید. از Pod دیگر `curl` بزنید؛ یک Pod را Delete کنید و مشاهده کنید DNS/Service همچنان پاسخ می‌دهد. Readiness را Fail کنید و EndpointSlice را بررسی کنید.

### تمرین ۳ — Config و Secret

`application.yaml` را به ConfigMap و DB Password را به Secret (یا Vault mock) منتقل کنید. Image را بدون Secret Build کنید و با env تزریق کنید.

### تمرین ۴ — Health Probes

Liveness را عمداً به Endpoint کند وصل کنید — Restart Loop بسازید و با Startup Probe یا اصلاح Liveness حل کنید.

### تمرین ۵ — تصمیم Mesh

برای سیستم ۸ سرویس، ۲ تیم، الزام mTLS داخلی — Istio، Linkerd، یا «بدون Mesh»؟ جدول Trade-off بنویسید.

---

## جمع‌بندی

- **Discovery** آدرس پویا را مدیریت می‌کند؛ Client-side کنترل بیشتر، Server-side سادگی Client.
- **DNS و Kubernetes Service** پایهٔ Server-side در Container Platform هستند؛ Health با Readiness ترکیب می‌شود.
- **Config بیرونی** استقلال Deploy را کامل می‌کند؛ **Secret** جدا، رمز شده و با Rotation.
- **Feature Flag** برای rollout و Kill Switch؛ نه جایگزین Contract Versioning.
- **Service Mesh** Policy یکنواخت mTLS، Traffic و Telemetry می‌دهد؛ هزینهٔ عملیاتی و پیچیدگی دارد.
- **Liveness / Readiness / Startup** برای Stable Rollout حیاتی‌اند.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. برای Stack خود Client-side یا Server-side Discovery را با استدلال انتخاب کنید.
2. Service Kubernetes با Probe درست تعریف کنید.
3. Config و Secret را تفکیک و Externalize کنید.
4. توضیح دهید Mesh چه مشکلی حل می‌کند و چه زمانی اضافه است.
5. Checklist Health و Registry برای Production بنویسید.

---

← [فصل قبل: Resilience و Fault Tolerance](10-resilience-patterns-and-fault-tolerance.md) | [فصل بعد: امنیت، Identity و Zero Trust](12-security-identity-and-zero-trust.md) →
