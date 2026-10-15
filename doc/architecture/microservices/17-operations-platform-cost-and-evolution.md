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

# ۱۷. عملیات، Platform، هزینه و تکامل سیستم

معماری Microservices بدون **Operations (عملیات)**، **Platform (سکو)** و مدیریت **Cost (هزینه)** و **Evolution (تکامل)** پایدار نمی‌ماند. این فصل پس از Deploy و Observability، لایهٔ سازمانی و اقتصادی را پوشش می‌دهد: تیم Platform، Self-Service، FinOps، Cognitive Load، Strangler Fig، و تصمیم Merge/Split سرویس‌ها.

> **اصل:** پیچیدگی Platform باید با تعداد تیم‌ها، نرخ تغییر و هزینهٔ Incident توجیه شود. ابزار بیشتر بدون Self-Service و استاندارد مشترک، فقط Cognitive Load (بار شناختی) را بالا می‌برد.

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [عملیات در دنیای چندسرویسی](#عملیات-در-دنیای-چندسرویسی)
4. [Platform Engineering و Self-Service](#platform-engineering-و-self-service)
5. [شناخت هزینه: Compute، Data، Network، People](#شناخت-هزینه-compute-data-network-people)
6. [FinOps و تخصیص هزینه به سرویس](#finops-و-تخصیص-هزینه-به-سرویس)
7. [Cognitive Load و استانداردهای طلایی](#cognitive-load-و-استانداردهای-طلایی)
8. [تکامل: Strangler Fig و استخراج تدریجی](#تکامل-strangler-fig-و-استخراج-تدریجی)
9. [Merge، Split و Deprecation سرویس](#merge-split-و-deprecation-سرویس)
10. [Change Management و Error Budget Policy](#change-management-و-error-budget-policy)
11. [خطاهای رایج](#خطاهای-رایج)
12. [تمرین‌های عملی](#تمرین‌های-عملی)
13. [جمع‌بندی](#جمع‌بندی)
14. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- مدل عملیاتی You Build It / You Run It را با پشتیبانی Platform متعادل کنید.
- قابلیت‌های حداقل یک Internal Developer Platform را فهرست و اولویت‌بندی کنید.
- هزینهٔ واقعی Microservices را فراتر از صورتحساب Cloud محاسبه کنید.
- هزینه را به سرویس/تیم Allocate کنید و تصمیم معماری را با عدد تغذیه کنید.
- Cognitive Load تیم را با Golden Path کاهش دهید.
- مهاجرت از Monolith با Strangler Fig را برنامه‌ریزی کنید.
- معیار Merge/Split/Deprecate سرویس را مستند کنید.

---

## پیش‌نیازها

- [فصل ۳: Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)
- [فصل ۱۳: Observability و SLO](13-observability-slo-and-troubleshooting.md)
- [فصل ۱۴: Container، Orchestration و Deployment](14-containers-orchestration-and-deployment.md)
- آشنایی با مفهوم Team Topologies یا حداقل مرز تیم محصول

---

## عملیات در دنیای چندسرویسی

### تفاوت با Monolith عملیاتی

| موضوع | Monolith | Microservices |
|-------|----------|---------------|
| واحد Deploy | یک Artifact | ده‌ها/صدها |
| On-call | یک سیستم | چند سرویس + وابستگی‌ها |
| Config | یک مجموعه | Config پراکنده + Secret |
| ظرفیت | یک Capacity Plan | per-service + shared infra |
| Incident | یک Stack Trace اغلب کافی | نیاز Trace سراسری |

### مدل‌های مالکیت

1. **You Build It, You Run It:** تیم محصول On-call سرویس خودش است.
2. **Ops مرکزی:** تیم عملیات همه را می‌گرداند — در مقیاس Microservices معمولاً گلوگاه می‌شود.
3. **Hybrid با Platform:** تیم محصول مالک سرویس است؛ Platform ابزار، Guardrail و مسیر طلایی می‌دهد.

```mermaid
flowchart TB
 ProdTeams[تیم‌های محصول] -->|مصرف| IDP[Internal Developer Platform]
 IDP --> CI[CI/CD Templates]
 IDP --> Obs[Observability Defaults]
 IDP --> Sec[Security Guardrails]
 IDP --> Cost[Cost Visibility]
 ProdTeams -->|مالکیت| Svcs[سرویس‌ها]
 PlatformTeam[تیم Platform] --> IDP
```

### Runbook حداقل

برای هر سرویس حیاتی:

- Owner و کانال Escalation
- SLO و Dashboard پیوند
- وابستگی‌های Upstream/Downstream
- Rollback و Feature Flag
- تماس‌های خارجی (Payment، SMS) و محدودیت‌ها

بدون Runbook، «استقلال Deploy» فقط به معنی «استقلال در خراب‌کردن Production» است.

---

## Platform Engineering و Self-Service

### Internal Developer Platform (IDP)

هدف IDP: مسیر از «ایدهٔ سرویس جدید» تا «Production با Observability و امنیت پایه» بدون Ticket چندروزه.

قابلیت‌های حداقلی پیشنهادی:

| قابلیت | مثال |
|--------|------|
| Scaffold | Template سرویس با Logging، Metrics، Health، Auth Client |
| Pipeline | CI با Lint، Test، Scan، Contract، Deploy |
| Environments | Dev/Stage/Prod با Policy یکسان |
| Secrets | تزریق از Vault/Cloud SM — نه در Git |
| Observability | Dashboard و Alert پایه خودکار |
| Catalog | Service Catalog: Owner، API، Tier |
| Self-service DB/Queue | Provision با سهمیه و Backup پیش‌فرض |

### Golden Path در برابر آزادی مطلق

- **Golden Path:** مسیر توصیه‌شده که ۹۰٪ نیازها را پوشش می‌دهد.
- **Escape Hatch:** برای نیاز خاص، با هزینهٔ نگهداری صریح روی تیم محصول.

اگر همه Escape Hatch شوند، Platform وجود ندارد — فقط Infrastructure مشترک شلوغ است.

### اندازه‌گیری موفقیت Platform

- زمان ایجاد سرویس جدید تا اولین Deploy امن (Lead Time)
- درصد سرویس‌هایی که از Template استاندارد استفاده می‌کنند
- تعداد Ticketهای تکراری به Platform
- MTTD/MTTR مرتبط با کمبود ابزار پیش‌فرض
- رضایت Developer (و نه فقط تعداد ابزار نصب‌شده)

---

## شناخت هزینه: Compute، Data، Network، People

هزینهٔ Microservices اغلب پنهان است.

### ۱. Compute و Orchestration

- Replicaهای حداقل برای HA در هر سرویس
- Overhead Sidecar (Mesh)، Agent، DaemonSet
- محیط‌های غیرتولیدی متعدد

### ۲. Data

- Database per Service → License/Instance بیشتر
- Backup، PITR، Storage رشد Event/Log
- Index و Read Model تکراری

### ۳. Network و Messaging

- Egress Cross-AZ/Region
- Broker Partition و Disk
- Serialization و Chatty API

### ۴. People (اغلب بزرگ‌ترین)

- On-call بیشتر
- دانش پراکنده
- زمان Coordination بین تیم‌ها
- هزینهٔ Incident طولانی به‌خاطر پیچیدگی

```text
TCO تقریبی ماهانه یک سرویس =
  infra + data + network share
  + (on-call hours × rate)
  + (platform share)
  + (incident tax متوسط)
```

عدد دقیق لازم نیست؛ **ترتیب بزرگی** و روند ماهانه کافی است تا تصمیم Split اشتباه گرفته نشود.

---

## FinOps و تخصیص هزینه به سرویس

### اصول

1. **Visibility:** بدون Tag/Label `service`, `team`, `env` تخصیص ممکن نیست.
2. **Allocation:** هزینهٔ Shared (Cluster، Mesh، Observability) با کلید عادلانه سرشکن شود.
3. **Accountability:** تیم Owner هزینه را در Review معماری می‌بیند.
4. **Optimization Loop:** Reserved/Spot، Right-sizing، خاموش‌کردن Idle Non-prod.

### برچسب‌گذاری حداقلی

```yaml
metadata:
  labels:
    app.kubernetes.io/name: order-service
    team: checkout
    service-tier: tier-1
    cost-center: retail
```

### تصمیم معماری با دادهٔ هزینه

| مشاهده | اقدام محتمل |
|--------|-------------|
| سرویس کم‌ترافیک با ۳ Replica و DB اختصاصی | Merge با همسایه یا Schema جدا در Instance مشترکِ مدیریت‌شده با مرز منطقی سخت |
| ۸۰٪ هزینه = Cross-AZ chatty sync | Async یا Cache یا هم‌مکانی |
| Stage همیشه روشن = ۴۰٪ Non-prod | Schedule خاموشی / Ephemeral Env |
| یک تیم ۱۰ سرویس Tiny دارد | کاهش تعداد واحد Deploy |

FinOps جایگزین طراحی دامنه نیست؛ اما «سرویس خیلی کوچک برای اعتبار رزومه» را افشا می‌کند.

---

## Cognitive Load و استانداردهای طلایی

### سه نوع بار (الهام از Team Topologies)

- **Intrinsic:** پیچیدگی خود دامنه — اجتناب‌ناپذیر.
- **Extraneous:** پیچیدگی ابزار و فرایند اضافی — باید کم شود.
- **Germane:** یادگیری مفید برای رشد — هدفمند نگه دارید.

Microservices اگر Extraneous را منفجر کند، Intrinsic دامنه زیر آوار YAML گم می‌شود.

### کاهش بار

1. یک زبان/فریم‌ورک پیش‌فرض برای اکثر سرویس‌ها (Polyglot فقط با دلیل).
2. Library مشترک نازک برای Auth، Logging، Outbox — نه Framework خدا.
3. Catalog و امتیاز Tier سرویس (Tier-1 سخت‌گیرانه‌تر).
4. محدودیت تعداد تکنولوژی در Production (Technology Radar داخلی).

### ant الگوی «هر تیم یک Stack جدید»

هر Stack جدید یعنی On-call مشترک ضعیف‌تر، Platform گران‌تر، Hiring سخت‌تر. تنوع را پشت ADR و سقف تعداد نگه دارید.

---

## تکامل: Strangler Fig و استخراج تدریجی

### Strangler Fig Pattern

به‌جای Big Bang بازنویسی:

1. Facade/Gateway جلوی Monolith.
2. قابلیت جدید یا استخراج‌شده به سرویس می‌رود.
3. ترافیک به‌تدریج قطع می‌شود.
4. کد مردهٔ Monolith حذف می‌شود.

```mermaid
flowchart LR
 Client --> GW[Gateway / Facade]
 GW -->|هنوز| M[Monolith]
 GW -->|استخراج‌شده| S1[New Service]
 GW -.->|بعداً| S2[Next Extract]
```

### ترتیب استخراج پیشنهادی

1. مرز Bounded Context روشن ([فصل ۴ و ۵](04-ddd-bounded-contexts-and-ubiquitous-language.md))
2. قابلیت با نرخ تغییر بالا یا مقیاس متفاوت
3. وابستگی داده را با Anti-Corruption Layer و همگام‌سازی موقتی مدیریت کنید
4. Contract و Observability قبل از Cutover کامل
5. حذف کد و جدول‌های مرده — وگرنه هزینه دوگانه می‌ماند

### همزیستی داده در انتقال

- **Shared DB موقت** فقط با Ownership و زمان پایان مشخص (Expire Date در ADR)
- **CDC** از Monolith به سرویس جدید
- **Dual Write کوتاه** خطرناک است مگر با Outbox/CDC و Plan توقف

بدون تاریخ پایان، «موقت» دائمی می‌شود و Distributed Monolith شکل می‌گیرد.

---

## Merge، Split و Deprecation سرویس

### چه زمانی Split؟

- تیم‌های جدا با تعارض مداوم در Release
- مقیاس/SLA کاملاً متفاوت
- مرز دامنه پایدار و مالکیت داده قابل جدایی
- هزینهٔ هماهنگی > هزینهٔ عملیات دو سرویس

### چه زمانی Merge؟

- همیشه با هم Deploy می‌شوند
- Chatty و Transaction توزیع‌شدهٔ مصنوعی
- یک تیم مالک هر دو است و Cognitive Load بالا
- ترافیک پایین و هزینهٔ HA جدا توجیه‌پذیر نیست

### Deprecation مسئولانه

1. اعلام در Catalog و Changelog با تاریخ
2. Versioning و هدایت Consumerها ([فصل ۸](08-api-contracts-versioning-and-gateway.md))
3. Metric استفاده تا صفر
4. خاموشی در Stage سپس Prod
5. حذف DNS، Secret، Pipeline، Dashboard — تا زامبی نماند

```text
Service Lifecycle:
  Propose → Accept → Run → Evolve → Deprecate → Retire
```

---

## Change Management و Error Budget Policy

ارتباط با [فصل ۱۳](13-observability-slo-and-troubleshooting.md):

| وضعیت Error Budget | سیاست تغییر |
|--------------------|-------------|
| سالم | تغییر عادی، Canary سریع‌تر |
| در حال اتمام | Freeze ویژگی‌های پرریسک؛ تمرکز روی Reliability |
| تمام‌شده | فقط Fix و Rollback؛ Feature Flag خاموش |

### عملیات چندسرویسی برای یک Feature

- Expand/Contract و Flag ([فصل ۱۴](14-containers-orchestration-and-deployment.md))
- ترتیب Deploy مستند در RFC کوتاه
- Owner واحد برای Cross-service Release حتی اگر کد مال چند تیم باشد

### بازی‌های عملیاتی

- GameDay: قطع Broker، تأخیر DB، Revoke Credential
- بررسی فصلی Service Catalog و Orphan Resources
- بازبینی هزینه Top 10 سرویس‌ها

---

## خطاهای رایج

### ۱. Platform به‌عنوان Ticket Queue

هر تغییر Pipeline یک هفته انتظار — تیم‌ها Bypass می‌سازند و استاندارد می‌میرد.

### ۲. ابزار قبل از مسیر

نصب Mesh، Workflow Engine و سه نوع Broker قبل از Golden Path برای Deploy و Log.

### ۳. نادیده‌گرفتن هزینهٔ افراد

صورتحساب Cloud را بهینه می‌کنند؛ On-call و Coordination را نه.

### ۴. Strangler بدون حذف

سال‌ها Facade روی Monolith + سرویس‌ها؛ دو سیستم برای نگهداری.

### ۵. Split بر اساس لایهٔ فنی

`order-controller-service` و `order-repository-service` — مرز دامنه نیست.

### ۶. هیچ‌کس مالک هزینهٔ Shared نیست

Observability و Cluster بی‌صاحب رشد می‌کنند تا شوک بودجه‌ای بیاید.

---

## تمرین‌های عملی

### تمرین ۱ — حداقل IDP

برای سازمان ۱۰ تیمی، Backlog سه‌ماههٔ Platform را اولویت‌بندی کنید (حداکثر ۷ Epic).

### تمرین ۲ — TCO یک سرویس

هزینهٔ ماهانهٔ یک سرویس فرضی را با ۴ دستهٔ Compute/Data/Network/People تخمین بزنید.

### تمرین ۳ — Tagging Policy

Policy برچسب اجباری برای Kubernetes و Cloud و پیامد عدم‌رعایت را بنویسید.

### تمرین ۴ — Strangler Plan

یک Module از Monolith فروشگاهی را در ۵ گام استخراج کنید؛ معیار Done هر گام چیست؟

### تمرین ۵ — Merge or Split ADR

دو سرویس Chatty را توصیف و ADR برای Merge یا حفظ جدا بنویسید.

---

## جمع‌بندی

- عملیات Microservices بدون مالکیت روشن و Runbook، فقط سطح حمله را پخش می‌کند.
- **Platform** باید Self-Service و Golden Path بسازد، نه گلوگاه Ticket.
- **هزینه** شامل افراد و Incident است؛ Tagging پیش‌نیاز FinOps است.
- **Cognitive Load** با استاندارد و محدودیت تکنولوژی مدیریت می‌شود.
- **Strangler Fig** مسیر امن تکامل است اگر حذف نهایی داشته باشد.
- **Merge/Split/Deprecate** تصمیم‌های درجه یک معماری‌اند، نه جزئیات پیاده‌سازی.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. مدل عملیاتی و مرز Platform/محصول را طراحی کنید.
2. Backlog IDP را بر اساس درد واقعی تیم‌ها اولویت دهید.
3. هزینه را به سرویس Allocate و در تصمیم معماری استفاده کنید.
4. برنامهٔ Strangler با تاریخ پایان Shared موقت بنویسید.
5. معیار Merge/Split/Retire را در ADR ثبت کنید.

---

← [فصل قبل: Event-Driven و CQRS](16-event-driven-cqrs-and-advanced-architectures.md) | [فصل بعد: مدل تهدید، رخداد و Anti-Pattern](18-threat-model-incidents-and-anti-patterns.md) →
