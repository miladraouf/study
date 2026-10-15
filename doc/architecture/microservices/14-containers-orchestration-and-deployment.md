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

# ۱۴. Container (کانتینر)، Orchestration (هماهنگ‌سازی) و Deployment (استقرار)

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [Container Image (تصویر کانتینر)؛ Best Practice](#container-image-تصویر-کانتینر-best-practice)
4. [مفاهیم Orchestration](#مفاهیم-orchestration)
5. [Desired State (حالت مطلوب)، Probe و Resource](#desired-state-حالت-مطلوب-probe-و-resource)
6. [استراتژی‌های Deploy: Rolling، Blue-Green، Canary](#استراتژی‌های-deploy-rolling-blue-green-canary)
7. [Independent Deployability (استقرار مستقل)](#independent-deployability-استقرار-مستقل)
8. [CI/CD برای چند سرویس](#cicd-برای-چند-سرویس)
9. [Rollback (بازگشت)](#rollback-بازگشت)
10. [Config و Secret در Deploy](#config-و-secret-در-deploy)
11. [هماهنگی Release چندسرویسی بدون قفل همه‌جا](#هماهنگی-release-چندسرویسی-بدون-قفل-همه‌جا)
12. [خطاهای رایج Deploy](#خطاهای-رایج-deploy)
13. [تمرین‌های عملی](#تمرین‌های-عملی)
14. [جمع‌بندی](#جمع‌بندی)
15. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- **Container Image** امن و کوچک با **Best Practice** بسازید.
- **Orchestrator (هماهنگ‌کننده)** را با **Desired State**، **Probe** و **Resource Limit** توضیح دهید.
- **Rolling Update**، **Blue-Green** و **Canary** را انتخاب و Trade-off بدهید.
- **Independent Deployability** را در Pipeline و Contract حفظ کنید.
- **CI/CD** برای ده‌ها سرویس بدون Monolithic Pipeline طراحی کنید.
- **Rollback** سریع و **Config/Secret** در Deploy را درست مدیریت کنید.
- **Multi-service Release** را بدون Deploy هم‌زمان همهٔ سرویس‌ها هماهنگ کنید.

> **اصل Microservices:** هدف «یک دکمه همه را Deploy کند» نیست؛ هدف «هر سرویس بدون هماهنگی دستی با ۲۰ سرویس دیگر Deploy شود» است — با Contract Versioning.

---

## پیش‌نیازها

- [فصل ۱۱: Discovery و Health](11-service-discovery-config-and-mesh.md) — Probe و ConfigMap.
- [فصل ۸: API Versioning](08-api-contracts-versioning-and-gateway.md) — سازگاری قرارداد.
- [فصل ۱۳: SLO](13-observability-slo-and-troubleshooting.md) — Error Budget و Rollback Decision.

---

## Container Image (تصویر کانتینر)؛ Best Practice

### Image چیست؟

**Container Image (تصویر کانتینر)** لایه‌های Read-only (فقط‌خواندنی) Filesystem + Metadata — **Runtime (زمان اجرا)** Instance می‌سازد.

### Dockerfile اصول

```dockerfile
# 1. Base image مشخص و minimal
FROM eclipse-temurin:21-jre-alpine@sha256:abc123...

# 2. Non-root user
RUN addgroup -S app && adduser -S app -G app
WORKDIR /app

# 3. Dependency layer cache-friendly
COPY target/orders-service.jar app.jar
RUN chown app:app app.jar
USER app

# 4. Metadata
LABEL org.opencontainers.image.source="https://github.com/org/orders"
EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
```

### Best Practice

| موضوع | توصیه |
|-------|-------|
| **Base Image** | Official، Minimal (distroless/alpine)، Pin digest |
| **Layer** | Copy dependency قبل از source؛ Cache Build |
| **Secret** | هرگز در Image — BuildKit secret mount |
| **User** | Non-root؛ `readOnlyRootFilesystem` |
| **Size** | Multi-stage Build؛ JRE نه JDK در Runtime |
| **Tag** | Semantic Version + Git SHA؛ نه فقط `latest` |
| **Scan** | Trivy/Grype در CI — CVE Block |
| **SBOM** | Software Bill of Materials برای Supply Chain |

### Multi-stage Build

```dockerfile
FROM golang:1.22 AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /out/payment .

FROM gcr.io/distroless/static-debian12
COPY --from=builder /out/payment /payment
USER nonroot:nonroot
ENTRYPOINT ["/payment"]
```

### Immutability (تغییرناپذیری)

Image Deploy شده **تغییر نمی‌کند** — Fix = Image جدید + Deploy جدید. Debug در Production با `kubectl debug` Ephemeral Container — نه `docker exec` و نصب Package در Running Container.

---

## مفاهیم Orchestration

**Orchestration (هماهنگ‌سازی)** مدیریت Lifecycle (چرخهٔ حیات) Container در Cluster:

- Schedule (زمان‌بندی) روی Node (گره).
- Scale Replica.
- Self-heal — Pod Crash → Restart.
- Rolling Update.
- Service Discovery و Load Balance.

### Kubernetes اجزای کلیدی

```mermaid
flowchart TB
 subgraph Control["Control Plane"]
 API[API Server]
 SCH[Scheduler]
 CM[Controller Manager]
 ETCD[etcd]
 end
 subgraph Worker["Worker Node"]
 KUBELET[kubelet]
 PROXY[kube-proxy / CNI]
 subgraph Pods
 P1[Pod orders]
 P2[Pod payment]
 end
 end
 API --> KUBELET
 KUBELET --> P1
 KUBELET --> P2
```

| Resource | نقش |
|----------|-----|
| **Deployment** | ReplicaSet + Rolling Update Strategy |
| **StatefulSet** | Identity پایدار، Disk |
| **DaemonSet** | یک Pod per Node — Agent |
| **Job/CronJob** | Batch |
| **Service** | Stable Network Endpoint |
| **Ingress/Gateway API** | HTTP Routing خارج Cluster |

### Declarative (اعلامی) vs Imperative (دستوری)

```yaml
# Declarative — Desired State
spec:
  replicas: 3
  template:
    spec:
      containers:
        - name: orders
          image: registry/orders:2.4.1
```

Controller **Actual State** را به **Desired** می‌رساند — Drift (انحراف) دستی eventual reconcile (هماهنگ‌سازی).

---

## Desired State (حالت مطلوب)، Probe و Resource

### Desired State

- `replicas: 5` — همیشه ۵ Pod سالم (با توجه به Readiness).
- `image: orders:2.4.1` — Version مطلوب.
- `resources` — CPU/Memory Request و Limit.

### Resource Request و Limit

```yaml
resources:
  requests:
    cpu: "250m"
    memory: "512Mi"
  limits:
    cpu: "1000m"
    memory: "1Gi"
```

- **Request:** Scheduler برای Placement؛ QoS.
- **Limit:** سقف؛ OOM Kill اگر Memory تجاوز کند.
- **بدون Request:** BestEffort — اول Kill در فشار Node.

### Probe — مراجعه به فصل ۱۱

| Probe | عمل شکست |
|-------|-----------|
| **startupProbe** | Wait قبل از Liveness |
| **livenessProbe** | Restart Container |
| **readinessProbe** | حذف از Service Endpoint |

### PodDisruptionBudget (PDB)

حداقل Available در Maintenance:

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: orders-pdb
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: orders
```

---

## استراتژی‌های Deploy: Rolling، Blue-Green، Canary

### Rolling Update (به‌روزرسانی تدریجی)

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

- Pod جدید بالا می‌آید؛ Readiness OK → Pod قدیمی Terminate.
- **مزیت:** بدون Resource دوبرابر؛ پیوسته.
- **ریسک:** دو Version هم‌زمان — Contract Backward Compatible لازم.

```mermaid
flowchart LR
 V1[v1 Pod]
 V1b[v1 Pod]
 V2[v2 Pod]
 V1 --> V2
 V1b --> V2b[v2 Pod]
```

### Blue-Green

- **Blue:** Production فعلی.
- **Green:** Environment موازی با Version جدید.
- Switch Traffic یکجا — Load Balancer/Ingress.
- **مزیت:** Rollback فوری — Switch back.
- **هزینه:** دو Environment کامل؛ Database Migration سخت‌تر.

### Canary (استقرار آزمایشی)

- ۵٪ Traffic به Version جدید؛ Metric OK → ۲۵٪ → ۱۰۰٪.
- **ابزار:** Flagger، Argo Rollouts، Istio VirtualService، Mesh.
- **Metric Gate:** Error Rate، Latency SLO قبل از Promote.

| استراتژی | Rollback | هزینه | Risk Exposure |
|----------|----------|-------|---------------|
| Rolling | کندتر | پایین | متوسط |
| Blue-Green | سریع | بالا | کوتاه |
| Canary | تدریجی | متوسط | کنترل‌شده |

---

## Independent Deployability (استقرار مستقل)

**Independent Deployability** یعنی Deploy سرویس A بدون Deploy هم‌زمان B، C، D — **اگر Contract رعایت شود**.

### پیش‌شرط‌ها

1. **Database per Service** — Migration مستقل.
2. **Backward Compatible API** — فصل ۸؛ Additive Change.
3. **Async Event Schema** — Version Topic یا Compatibility Mode.
4. **No Shared Library Breaking** — یا Version Pin داخلی.

### Anti-Pattern: Distributed Monolith Deploy

«همهٔ ۱۵ سرویس باید با Tag `release-2026-08-02` بروند» — Coupling پنهان.

### Consumer-Driven Contract

قبل از Deploy Provider، Contract Test در CI Consumer سبز باشد — [فصل ۱۵](15-testing-contracts-and-quality.md).

---

## CI/CD برای چند سرویس

### Monorepo vs Polyrepo

| مدل | CI/CD |
|-----|-------|
| **Monorepo** | Path filter — فقط سرویس تغییرکرده Build/Deploy |
| **Polyrepo** | Pipeline per Repo — مستقل |

### Pipeline مراحل استاندارد

```mermaid
flowchart LR
 C[Commit] --> L[Lint/Test Unit]
 L --> B[Build Image]
 B --> S[Scan Image]
 S --> P[Push Registry]
 P --> D[Deploy Staging]
 D --> CT[Contract + Integration]
 CT --> PR[Promote Prod]
```

### Per-service Pipeline

- **Trigger:** تغییر در `services/orders/**`.
- **Artifact:** `orders:2.4.1-sha-abc123`.
- **Deploy:** Helm/Kustomize overlay `production/orders`.
- **GitOps:** Argo CD/Flux — Manifest در Git؛ Cluster Sync.

### Quality Gate

- Unit Test سبز.
- Coverage حداقل (با احتیاط Metric).
- Contract Test.
- Security Scan — Block Critical CVE.
- Manual Approval فقط Production — نه Staging.

### Platform Team

Template Pipeline مشترک — سرویس فقط `service.yaml` می‌دهد:

```yaml
# .github/workflows/service-deploy.yaml — reusable
name: Deploy Service
on:
  workflow_call:
    inputs:
      service_name:
        required: true
      image_tag:
        required: true
```

---

## Rollback (بازگشت)

### انواع Rollback

| نوع | سرعت | دقت |
|-----|------|-----|
| **Kubernetes rollout undo** | ثانیه | Version قبلی Deployment |
| **GitOps revert** | دقیقه | Manifest Git |
| **Blue-Green switch** | ثانیه | Traffic برگشت |
| **Feature Flag off** | فوری | فقط Logic؛ نه Binary |
| **Database Migration rollback** | سخت | نیاز Script معکوس |

```bash
kubectl rollout undo deployment/orders -n production
kubectl rollout history deployment/orders -n production
kubectl rollout status deployment/orders -n production
```

### Rollback Decision

- **Error Budget Burn** — فصل ۱۳.
- **SLO Violation** پس از Deploy.
- **Automated Canary Abort** — Flagger.

### Database

**Expand/Contract Migration:**

1. Deploy کد سازگار با Schema قدیم و جدید (Expand).
2. Migrate Data.
3. Deploy کد فقط جدید (Contract).

Rollback بدون Expand = خطر Data Inconsistency.

---

## Config و Secret در Deploy

### ترتیب Deploy

1. **ConfigMap/Secret** جدید (اگر تغییر کرد).
2. **Rollout Restart** یا Deploy Image — Pod env جدید بگیرد.
3. **Feature Flag** در Config Server — مستقل از Image.

### Helm/Kustomize

```yaml
# values-production.yaml
orders:
  replicaCount: 5
  image:
    tag: "2.4.1"
  config:
    paymentTimeoutMs: 3000
  secrets:
    existingSecret: orders-db-credentials
```

### Config Versioning

Config در Git با Tag — Rollback Manifest = Rollback Config + Image هم‌راستا.

### ۱۲-Factor در K8s

- Config در env از ConfigMap.
- Secret از External Secrets Operator.
- **نه** `config/application-prod.yml` داخل Image.

---

## هماهنگی Release چندسرویسی بدون قفل همه‌جا

گاهی Feature به تغییر **چند سرویس** نیاز دارد — بدون Big Bang Deploy.

### الگوی ۱: Expand/Contract API

1. **orders** فیلد جدید `shippingTier` optional اضافه می‌کند — Deploy.
2. **shipping** Logic جدید — Deploy.
3. **orders** فیلد required می‌کند — Deploy بعدی.

### الگوی ۲: Feature Flag

Flag off — کد جدید در Production ولی غیرفعال؛ سرویس‌ها یک‌یک Deploy؛ Flag on.

### الگوی ۳: Strangler / Parallel Run

مسیر قدیم و جدید؛ Traffic تدریجی.

### الگوی ۴: Event Schema Version

Topic `order.created.v2`؛ Consumer dual-write یا dual-read موقت.

### Release Train (قطار انتشار)

- **زمان‌بندی** هماهنگ — نه **Deploy اجباری هم‌زمان**.
- هر سرویس در Window خود Commit می‌کند؛ Integration Test در Staging کامل.
- **Risk:** Train Delay — یک سرویس Block نکند همه را؛ Contract Mock.

### جدول تصمیم

| سناریو | راه‌حل |
|--------|--------|
| Breaking API | Version `/v2` + Deprecation Period |
| DB Column جدید | Expand/Contract |
| Logic Cross-service | Flag + Async Event |
| Emergency Fix | Single Service Hotfix Pipeline |

---

## خطاهای رایج Deploy

### ۱. `:latest` در Production

Node Image متفاوت Cache — رفتار غیرقابل پیش‌بینی. **Pin Tag + Digest**.

### ۲. Rolling بدون maxUnavailable: 0

Capacity نصف — Latency Spike.

### ۳. Migration قبل از Backward Compatible Code

Column NOT NULL — سرویس قدیم Crash.

### ۴. Secret در Helm values plain

Git Leak. **Sealed Secret / External Secret**.

### ۵. No Resource Limit

Noisy Neighbor — یک Pod Cluster را فشار می‌دهد.

### ۶. Deploy جمعه عصر

Error Budget برای Recovery نیست. **Change Window + On-call**.

---

## تمرین‌های عملی

### تمرین ۱ — Dockerfile

Dockerfile سرویس خود را با Multi-stage، non-root و Scan CI بازنویسی کنید.

### تمرین ۲ — Rolling vs Canary

برای Payment با SLO 99.99% کدام استراتژی؟ Metric Gate چیست؟

### تمرین ۳ — GitOps

Manifest Deployment با image tag از CI؛ Rollback با Git revert شبیه‌سازی کنید.

### تمرین ۴ — Expand/Contract

اضافه کردن فیلد `currency` به Order — سه فاز Deploy را بنویسید.

### تمرین ۵ — Pipeline

Monorepo با ۵ سرویس — Path-based Trigger طراحی کنید.

---

## جمع‌بندی

- **Image** کوچک، امن، Immutable و Scan‌شده.
- **Orchestration** Desired State را با Probe و Resource enforce می‌کند.
- **Rolling / Blue-Green / Canary** Trade-off سرعت Rollback و Risk.
- **Independent Deploy** نیازمند Contract و Migration Discipline.
- **CI/CD per service** با Quality Gate — نه Deploy دستی Monolith.
- **Rollback** Plan برای App و Database جدا.
- **Multi-service Feature** با Expand/Contract، Flag و Version — نه قفل همه‌جا.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. Dockerfile Production-ready بنویسید.
2. Deployment Kubernetes با Probe و Resource تعریف کنید.
3. استراتژی Deploy مناسب SLO انتخاب کنید.
4. Pipeline CI/CD مستقل per service طراحی کنید.
5. Release چندسرویسی را با Expand/Contract برنامه‌ریزی کنید.

---

← [فصل قبل: Observability و SLO](13-observability-slo-and-troubleshooting.md) | [فصل بعد: Testing، Contract و کیفیت](15-testing-contracts-and-quality.md) →
