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

# چه زمانی Microservices؛ Trade-off و سازمان

Microservices راه‌حل همه‌جا نیست. این فصل معیار تصمیم، **Conway's Law (قانون کانوی)**، **Team Topologies (توپولوژی تیم)**، **Cognitive Load (بار شناختی)**، آمادگی Platform و **هزینه** را بررسی می‌کند. خروجی: چک‌لیست بگویید «الان Monolith/Modular کافی است» یا «Microservices توجیه دارد».

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Microservices کجا کمک می‌کند](#۲-microservices-کجا-کمک-میکند)
3. [Microservices کجا آسیب می‌زند](#۳-microservices-کجا-آسیب-میزند)
4. [Conway's Law و Inverse Conway Maneuver](#۴-conways-law-و-inverse-conway-maneuver)
5. [Team Topologies](#۵-team-topologies)
6. [Cognitive Load و اندازه تیم](#۶-cognitive-load-و-اندازه-تیم)
7. [آمادگی Platform و DevOps](#۷-آمادگی-platform-و-devops)
8. [هزینهٔ مالی و عملیاتی](#۸-هزینهٔ-مالی-و-عملیاتی)
9. [چک‌لیست تصمیم](#۹-چک‌لیست-تصمیم)
10. [Strangler Fig به‌عنوان گزینه](#۱۰-strangler-fig-بهعنوان-گزینه)
11. [سناریوهای تصمیم‌گیری](#۱۱-سناریوهای-تصمیمگیری)
12. [خطاهای رایج](#۱۲-خطاهای-رایج)
13. [تمرین‌ها](#۱۳-تمرینها)
14. [جمع‌بندی](#۱۴-جمعبندی)
15. [خروجی پایان فصل](#۱۵-خروجی-پایان-فصل)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- حداقل پنج شرطی که Microservices را **توجیه** می‌کند و پنج شرطی که **رد** می‌کند فهرست کنید؛
- **Conway's Law** را توضیح دهید و **Inverse Conway Maneuver** را در سازمان خود به کار ببرید؛
- نقش **Stream-aligned**، **Platform**، **Enabling** و **Complicated-subsystem** در Team Topologies را تشخیص دهید؛
- **Cognitive Load** را در اندازه سرویس و تیم لحاظ کنید؛
- چک‌لیست آمادگی Platform (CI/CD، Observability، Identity) را ارزیابی کنید؛
- هزینهٔ Hidden (Incident، On-call، Training) را در Trade-off وارد کنید؛
- **Strangler Fig Pattern** را به‌عنوان مسیر گذار بدون Big Bang توضیح دهید.

## پیش‌نیاز

- [فصل ۱: مبانی توزیع‌شده](01-prerequisites-and-distributed-foundations.md)
- [فصل ۲: Monolith، SOA و Microservices](02-monolith-soa-and-microservices-landscape.md)

## ۲. Microservices کجا کمک می‌کند

### ۲.۱ Scale مستقل

وقتی یک بخش **Traffic (ترافیک)** یا **Compute** vastly بیشتر از بقیه است:

- `recommendation-service` نیاز GPU/Scale بالا؛
- `billing-service` ترافیک کم ولی Compliance سخت؛
- Monolith مجبور است همه را Scale کند → هزینه.

Microservices: Scale فقط سرویس گلوگاه.

### ۲.۲ Velocity تیم مستقل

وقتی **چند تیم** (مثلاً ۴+ تیم Backend) روی یک Codebase:

- Merge Conflict و Release Train؛
- Fear of Change؛
- Regression در Module غیرمرتبط.

Deploy مستقل → Cycle Time کوتاه‌تر (با Platform درست).

### ۲.۳ Diversity فناوری (محدود)

وقتی یک Capability واقعاً به Stack خاص نیاز دارد:

- Graph DB برای Social Graph؛
- Rust برای Latency-critical Path؛
- Python برای ML Inference.

Polyglot هدفمند؛ نه «هر تیم یک زبان برای Fun».

### ۲.۴ Fault Isolation

خرابی Payment نباید Catalog را down کند (با Circuit Breaker و Degrade Graceful). در Monolith یک Exception unhandled همه را می‌برد (مگر Module isolation قوی).

### ۲.۵ Compliance و Boundary امنیتی

دادهٔ PCI (پرداخت) در Perimeter جدا؛ Audit Scope کوچک‌تر.

### ۲.۶ جدول «سیگنال مثبت»

| سیگنال | شدت |
|--------|-----|
| ۳+ تیم مستقل روی یک Monolith | قوی |
| نیاز Scale 10x روی یک Capability | قوی |
| Release هفتگی غیرممکن به‌خاطر Coupling | متوسط–قوی |
| Acquisition/integration با سیستم Legacy | متوسط |
| Regulatory Boundary | متوسط |
| «فقط مدیر خواست» | ضعیف/منفی |

## ۳. Microservices کجا آسیب می‌زند

### ۳.۱ تیم کوچک

Rule of thumb: کمتر از **۸–۱۰ Developer** Backend → Monolith/Modular Monolith. Operational Overhead Microservices برای هر سرویس:

- Repo، Pipeline، Monitoring، On-call Rotation، Runbook.

۵ نفر × ۱۰ سرویس = هر نفر ۲ سرویس On-call بدون Platform قوی = Burnout.

### ۳.۲ Domain نامشخص

اگر نمی‌دانید مرز Business کجاست، Microservices مرز اشتباه ** cement** می‌کند. Refactor در Monolith ارزان‌تر است.

### ۳.۳ بدون Platform

بدون:

- CI/CD خودکار؛
- Central Log/Metric/Trace؛
- Secret Management؛
- Service Discovery یا Convention ثابت؛

Microservices = Debug در تاریکی.

### ۳.۴ Strong Consistency everywhere

اگر Product «همه‌چیز باید ACID سراسری باشد» demand می‌کند، Distributed TX سنگین یا تجربهٔ بد. شاید Monolith یا Modular بهتر باشد تا Saga mature شود.

### ۳.۵ Latency حساس End-to-End

Chain Sync ۱۰ سرویس برای یک صفحه — بدون BFF/Caching — UX شکسته.

### ۳.۶ هزینهٔ Opportunity

۱۸ ماه Rewrite به‌جای Feature = از دست دادن Market.

## ۴. Conway's Law و Inverse Conway Maneuver

### ۴.۱ Conway's Law

> «سازمان‌ها سیستم‌هایی می‌سازند که ساختار ارتباطی سازمان را منعکس می‌کنند.»

(Melvin Conway، ۱۹۶۸)

تیم‌های جدا → Module/Services جدا (یا Coupling عجیب اگر معماری خلاف سازمان باشد).

```mermaid
graph TB
 subgraph Org[Organization]
 T1[Team Orders]
 T2[Team Catalog]
 end
 subgraph Sys[System]
 S1[Order Service]
 S2[Catalog Service]
 end
 T1 -.->|mirrors| S1
 T2 -.->|mirrors| S2
```

### ۴.۲ Inverse Conway Maneuver

**قبل** از Split فنی، ساختار تیم را طوری تغییر دهید که به معماری مطلوب برسید:

- Stream-aligned Team per Business Stream؛
- Platform Team برای Self-service Infrastructure؛
- Communication Pattern بین تیم‌ها → API Contract.

اگر تیم‌ها هنوز Silo عمودی (Frontend/Backend/DBA) هستند، Microservices افقی شکست می‌خورد.

### ۴.۳ مثال بد

سه تیم: «API Team»، «Business Team»، «DB Team» → Layer Microservices.

### ۴.۴ مثال بهتر

تیم «Checkout» مالک Order + Payment Integration؛ تیم «Catalog» مالک Product + Search.

## ۵. Team Topologies

Matthew Skelton و Manuel Pais، **Team Topologies** چهار نوع تیم:

### ۵.۱ Stream-aligned Team

جریان ارزش End-to-End (Feature → Production). مالک یک یا چند Microservice در آن Stream. **قلب Delivery**.

### ۵.۲ Platform Team

**Internal Platform (سکوی داخلی)**: CI، K8s abstraction، Observability stack، Golden Path templates. هدف: Stream Teams خودخدمت شوند (**Thinnest Viable Platform**).

### ۵.۳ Enabling Team

کمک موقت برای Upskill (مثلاً آموزش Testing، DDD workshop). نه مالک دائم Feature.

### ۵.۴ Complicated-subsystem Team

برای Domain بسیار تخصصی (مثلاً Pricing Engine، Fraud ML). Stream Teams از API آن استفاده می‌کنند.

```mermaid
graph TB
 ST1[Stream Team Checkout]
 ST2[Stream Team Catalog]
 PT[Platform Team]
 ET[Enabling Team]
 CS[Fraud Subsystem Team]
 PT --> ST1
 PT --> ST2
 ET -.->|coaching| ST1
 CS --> ST1
 CS --> ST2
```

### ۵.۵ Interaction Modes

- **Collaboration**: کشف مرز جدید (کوتاه‌مدت)
- **X-as-a-Service**: API پایدار Platform/Subsystem
- **Facilitating**: Enabling

Microservices پایدار نیازمند X-as-a-Service بین Stream و Platform است.

## ۶. Cognitive Load و اندازه تیم

### ۶.۱ Cognitive Load Types (Sweller)

| نوع | در Microservices |
|-----|------------------|
| Intrinsic | پیچیدگی Domain (Payment، Tax) |
| Extraneous | Tooling بد، Doc پراکنده |
| Germane | یادگیری الگوهای Saga، Event |

هدف Platform: Extraneous را کم کند تا Intrinsic جا باز کند.

### ۶.۲ Two-pizza Team

Amazon: تیمی که با دو پیتزا سیر شود (~۵–۹ نفر). یک سرویس (یا Cluster کوچک مرتبط) per Stream Team.

### ۶.۳ چند سرویس per Team؟

معمولاً ۱–۳ سرویس فعال per Team. بیشتر → Context Switch و On-call سنگین.

### ۶.۴ اندازه سرویس

سرویس باید در **Working Memory** تیم بگنجد:

- Domain Rules؛
- API Surface؛
- Failure Modes؛
- Dependencies.

God Service = Cognitive Overload.

## ۷. آمادگی Platform و DevOps

### ۷.۱ چک‌لیست Platform Minimum

| قابلیت | چرا لازم |
|--------|----------|
| CI/CD per service | Deploy مستقل واقعی |
| Container + Orchestration | Repeatable Env |
| Central Logging | Debug توزیع‌شده |
| Metrics + Alerting | SLO |
| Distributed Tracing | Latency Debug |
| Secret Management | امنیت |
| Service Discovery / DNS | Dynamic Endpoint |
| API Gateway / Ingress | Client Entry |
| IaC | Reproducible Infra |
| Policy: Timeout/Retry standard | Consistency |

### ۷.۲ Maturity Model (ساده)

| سطح | توصیف |
|-----|--------|
| 0 | Deploy دستی، Log SSH |
| 1 | CI، Staging، Script Deploy |
| 2 | CD، Metric، Runbook |
| 3 | Trace، Feature Flag، Auto Rollback |
| 4 | Chaos Engineering، SLO Error Budget |

Microservices با Level 0–1 = Pain. هدف حداقل Level 2 قبل از استخراج سرویس دوم.

### ۷.۳ Platform as Product

Platform Team باید **Internal Customers** (Developer) را بشنود؛ Backlog Platform ≠ Afterthought.

## ۸. هزینهٔ مالی و عملیاتی

### ۸.۱ هزینه‌های مستقیم

- بیشتر Instance/Cluster؛
- Message Broker، APM، Log Storage؛
- Network Egress؛
- License ابزار Enterprise.

### ۸.۲ هزینه‌های پنهان

| هزینه | توضیح |
|-------|--------|
| Incident | Cross-team Debug 3AM |
| Meeting | Sync Contract بین تیم‌ها |
| Duplication | کد مشابه در سرویس‌ها |
| Training | DDD، K8s، Kafka برای همه |
| Data Reconciliation | Eventual Consistency Bug |
| Slower Feature اولیه | Scaffold هر سرویس |

### ۸.۳ ROI (بازگشت سرمایه)

Microservices ROI وقتی Positive می‌شود که:

- Velocity تیم × N > Overhead Platform؛
- Scale Cost Saving > Infra اضافه؛
- Incident Frequency کاهش یابد (Fault Isolation واقعی).

در Startup، ROI اغلب Negative تا سال دوم.

### ۸.۴ Total Cost of Ownership (TCO)

```
TCO = Infra + People(Dev + Platform + SRE) + Incident + Opportunity Cost
```

## ۹. چک‌لیست تصمیم

### ۹.۱ استفاده کنید اگر (بیشتر «بله»)

- [ ] ۳+ Stream Teams مستقل
- [ ] مرز Domain (حداقل Draft) دارید — فصل ۴
- [ ] Platform Level ≥ 2
- [ ] نیاز Scale/Release مستقل اندازه‌گیری‌شده
- [ ] Leadership حاضر به Eventual Consistency
- [ ] Budget برای Platform Team
- [ ] Strangler Plan دارید، نه Big Bang

### ۹.۲ فعلاً نکنید اگر

- [ ] تیم < ۸ Dev و بدون Platform
- [ ] Domain در Flux شدید (Pivot هفتگی)
- [ ] مشکل اصلی «کد بد در Monolith» — Refactor اول
- [ ] فشار مدیر برای Buzzword
- [ ] بدون Observability
- [ ] همه Transaction باید ACID سراسری باشد

### ۹.۳ Decision Tree

```mermaid
flowchart TD
 A[مشکل چیست؟] --> B{Scale/تیم/Release؟}
 B -->|نه، فقط کد کثیف| C[Refactor Modular Monolith]
 B -->|بله| D{Platform آماده؟}
 D -->|نه| E[Platform اول یا صبر]
 D -->|بله| F{مرز Domain روشن؟}
 F -->|نه| G[DDD Workshop — فصل ۴]
 F -->|بله| H[Strangler Extract]
```

## ۱۰. Strangler Fig به‌عنوان گزینه

### ۱۰.۱ تعریف

**Strangler Fig**: Route تدریجی از Monolith به سرویس جدید؛ Legacy تا حذف کامل coexist می‌کند.

مراحل:

1. **Identify** Capability (مثلاً Notifications)
2. **Build** سرویس جدید + API
3. **Proxy** (Gateway) Route درصد ترافیک
4. **Migrate** Data تدریجی (Dual Write / Event)
5. **Retire** کد Legacy

### ۱۰.۲ مزایا

- ارزش زودتر Deliver؛
- Risk پایین‌تر از Rewrite؛
- Rollback آسان (Route برگردد).

### ۱۰.۳ پیش‌نیاز

- Reverse Proxy / Feature Flag؛
- Observability برای Compare Old vs New؛
- Contract Test.

جزئیات در فصل ۱۷.

## ۱۱. سناریوهای تصمیم‌گیری

### ۱۱.۱ Startup ۴ نفره، MVP

**توصیه**: Classic Monolith. Microservices: خیر.

### ۱۱.۲ Scale-up ۴۰ نفر، Monolith ۵ ساله

**توصیه**: Modular Monolith enforce + Strangler یک Capability. Microservices کامل: تدریجی.

### ۱۱.۳ Enterprise، Acquisition

**توصیه**: Anti-Corruption Layer + Integration Service؛ نه «یک Microservice برای همه Legacy».

### ۱۱.۴ تیم Platform قوی، Domain مبهم

**توصیه**: DDD و Bounded Context (فصل ۴) قبل از Split. Platform بدون مرز = سرعت ساخت Coupling.

### ۱۱.۵ «Kubernetes داریم پس Microservices»

**توصیه**: K8s لازم نه کافی. چک‌لیست فصل ۹.

## ۱۲. خطاهای رایج

| خطا | اصلاح |
|-----|--------|
| Architecture Driven by Org Chart قدیمی | Inverse Conway |
| Platform Team Bottleneck | Self-service Golden Path |
| ۲۰ Microservice، ۱ DevOps | کاهش سرویس یا استخدام Platform |
| Ignore Cognitive Load | Merge سرویس‌های کوچک |
| Big Bang | Strangler |
| Copy FAANG بدون Scale | Modular Monolith |

## ۱۳. تمرین‌ها

### تمرین ۱

شرکت ۱۲ Dev، ۲ تیم، Release ماهانه، Monolith ۸۰K LOC. Microservices؟ Modular؟ دلیل.

### تمرین ۲

Conway's Law در سازمان با DBA مرکزی و «همه Schema یکجا» چه معماری می‌سازد؟

### تمرین ۳

چک‌لیست Platform را برای تیم خود Score 0–3 بدهید. حداقل چه سه Item قبل Extract؟

### تمرین ۴

Strangler برای «Email Notification» از Monolith — ۵ Step Operation بنویسید.

<details>
<summary>راهنمای کوتاه</summary>

**۱**: Modular Monolith + Strangler بعداً؛ ۲ تیم هنوز کم برای Many Services.

**۲**: Shared DB، Deploy هماهنگ — Distributed Monolith.

**۳**: بستگی به Score؛ معمولاً CI/CD، Log، Trace.

**۴**: Proxy route → new service → dual send → migrate templates → delete old.

</details>

## ۱۴. جمع‌بندی

Microservices وقتی **Scale تیم/Traffic**، **استقلال Release** و **Fault Isolation** واقعی می‌خرید و **Platform** و **مرز Domain** آماده‌اند. **Conway's Law** و **Team Topologies** نشان می‌دهند معماری بدون سازمان کار نمی‌کند. **Cognitive Load** اندازه سرویس را محدود می‌کند. **هزینه** فقط Cloud نیست. **Strangler** جایگزین Big Bang است.

وقتی شک دارید: **Modular Monolith** + Platform + Observability → سپس Extract.

## ۱۵. خروجی پایان فصل

- Trade-off Microservices را برای سازمان خود ارزیابی می‌کنید؛
- چک‌لیست Go/No-Go دارید؛
- Inverse Conway و Team Topologies را در Planning به کار می‌برید؛
- آمادهٔ [فصل ۴: DDD و Bounded Context](04-ddd-bounded-contexts-and-ubiquitous-language.md) هستید.

---

**قبلی:** [Monolith، SOA و Microservices](02-monolith-soa-and-microservices-landscape.md)  
**بعدی:** [DDD، Bounded Context و زبان مشترک](04-ddd-bounded-contexts-and-ubiquitous-language.md)
