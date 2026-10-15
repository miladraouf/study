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

# منظرهٔ معماری: Monolith، SOA و Microservices

این فصل انواع معماری نرم‌افزار سازمانی را از **Classic Monolith (یک‌پارچهٔ کلاسیک)** تا **Microservices** مقایسه می‌کند. هدف نام‌گذاری درست و تشخیص این است که «چند Repository در Git» یا «استفاده از Docker» به‌تنهایی Microservice نیست.

## فهرست مطالب

1. [اهداف یادگیری](#۱-اهداف-یادگیری)
2. [Classic Monolith](#۲-classic-monolith)
3. [Modular Monolith](#۳-modular-monolith)
4. [SOA و ESB](#۴-soa-و-esb)
5. [Microservices تعریف و ویژگی‌ها](#۵-microservices-تعریف-و-ویژگیها)
6. [جدول مقایسهٔ جامع](#۶-جدول-مقایسهٔ-جامع)
7. [مسیر تکاملی معماری](#۷-مسیر-تکاملی-معماری)
8. [چه چیزی Microservice نیست](#۸-چه-چیزی-microservice-نیست)
9. [Shared Database Fallacy](#۹-shared-database-fallacy)
10. [Distributed Monolith](#۱۰-distributed-monolith)
11. [مثال‌های دنیای واقعی](#۱۱-مثالهای-دنیای-واقعی)
12. [خطاهای رایج](#۱۲-خطاهای-رایج)
13. [تمرین‌ها](#۱۳-تمرینها)
14. [جمع‌بندی](#۱۴-جمعبندی)
15. [خروجی پایان فصل](#۱۵-خروجی-پایان-فصل)

## ۱. اهداف یادگیری

پس از پایان این فصل می‌توانید:

- **Classic Monolith**، **Modular Monolith**، **SOA (Service-Oriented Architecture/معماری سرویس‌گرا)** و **Microservices** را با ویژگی‌های کلیدی تعریف کنید؛
- تفاوت **ESB (Enterprise Service Bus/گذرگاه سرویس سازمانی)** و ارتباط مستقیم سرویس‌ها را توضیح دهید؛
- جدول Trade-off بین سبک‌های معماری را برای یک Use Case پر کنید؛
- مسیر تکامل از Monolith به Modular Monolith و سپس استخراج سرویس را ترسیم کنید؛
- حداقل پنج نشانهٔ «ظاهر Microservice، باطن Monolith توزیع‌شده» را نام ببرید؛
- **Shared Database Fallacy (توهم پایگاه‌دادهٔ مشترک)** را تشخیص دهید و Risk آن را بیان کنید.

## پیش‌نیاز

[فصل ۱: پیش‌نیازها و مبانی سیستم‌های توزیع‌شده](01-prerequisites-and-distributed-foundations.md) — مفاهیم Process، Network، Timeout، Partial Failure و Observability.

## ۲. Classic Monolith

### ۲.۱ تعریف

**Classic Monolith** یک Application واحد است که:

- یک **Codebase (پایگاه کد)** (یا یک Solution بزرگ)؛
- یک **Deployment Unit (واحد استقرار)**؛
- معمولاً یک **Database** مشترک؛
- همهٔ قابلیت‌ها در یک Process یا Cluster همسان اجرا می‌شوند.

```mermaid
graph TB
 subgraph Monolith[Monolith Application]
 UI[Web UI Layer]
 BL[Business Logic]
 DA[Data Access]
 end
 DB[(Single Database)]
 UI --> BL --> DA --> DB
```

### ۲.۲ مزایا

| مزیت | توضیح |
|------|--------|
| سادگی Dev | Refactor درون IDE؛ Compile یکجا |
| Transaction ACID | یک Database، یک Commit |
| Debug | Stack Trace واحد |
| Performance | In-Process Call، JOIN SQL |
| Deploy ساده | یک Artifact |

### ۲.۳ معایب (در Scale سازمانی)

| معیب | توضیح |
|------|--------|
| Coupling | تغییر کوچک، Risk کل سیستم |
| Scaling | کل App Scale می‌شود، نه بخش پرترافیک |
| Technology Lock-in | یک Stack برای همه |
| Release Train | همه منتظر یک Release |
| Cognitive Load | Codebase بزرگ، Onboarding سخت |

### ۲.۴ کی Monolith عالی است؟

- تیم کوچک (مثلاً کمتر از ۸–۱۰ نفر)؛
- Product در مرحلهٔ **Product-Market Fit** و تغییر سریع Domain؛
- Traffic متوسط؛
- نیاز به Experimentation بالا.

> Monolith بد نیست؛ Monolith بدون مرز Module بد است.

## ۳. Modular Monolith

### ۳.۱ تعریف

**Modular Monolith** همان یک Deployment Unit است، اما:

- مرز **Module (پیمانه)** بر اساس Domain یا Business Capability؛
- Moduleها از API داخلی یا Interface عمومی Module استفاده می‌کنند، نه دسترسی مستقیم به Table یکدیگر؛
- Database ممکن است فیزیکی یکی باشد ولی **Schema (طرح)** یا Table Ownership تفکیک شده؛
- Build داخلی می‌تواند Module را جدا Compile کند (**Enforcement** با ArchUnit و مشابه).

```mermaid
graph TB
 subgraph ModularMonolith[Modular Monolith]
 M1[Orders Module]
 M2[Catalog Module]
 M3[Billing Module]
 end
 DB[(Database — schemas separated)]
 M1 --> DB
 M2 --> DB
 M3 --> DB
 M1 -.->|public API only| M2
```

### ۳.۲ چرا پلهٔ مهم است؟

Sam Newman و بسیاری از معماران: **Modular Monolith** بهترین نقطهٔ شروع قبل از Microservices. مرز Domain را درون یک Process تمرین می‌کنید؛ وقتی Module واقعاً مستقل شد، استخراج به سرویس شبکه‌ای کم‌Risk‌تر است.

### ۳.۳ نشانهٔ Modular Monolith خوب

- Import مستقیم از `internal` Package Module دیگر ممنوع (Lint/CI)؛
- هر Module Owner تیم مشخص (یا حداقل Code Owner)؛
- Migration و Schema per Module؛
- Test Contract بین Moduleها.

### ۳.۴ Anti-Pattern: Monolith با Package به‌نام Module

فقط پوشهٔ `orders/` و `catalog/` بدون Rule Enforcement، همان Monolith Spaghetti با نام تمیز است.

## ۴. SOA و ESB

### ۴.۱ SOA

**SOA** معماری‌ای است که قابلیت کسب‌وکار را به‌صورت **Service** با قرارداد مشخص (اغلب **SOAP/WSDL**) ارائه می‌دهد. تمرکز روی **Reuse (بازاستفاده)** سرویس‌های سازمانی و **Interoperability (هم‌عملی‌پذیری)** بین سیستم‌های heterogene (ناهمگون).

ویژگی‌های تاریخی SOA:

- سرویس‌های درشت‌تر (Coarse-grained)؛
- استانداردهای سنگین (WS-*, XML)؛
- Governance (حاکمیت) مرکزی قوی؛
- اغلب **Orchestration (هماهنگ‌سازی)** متمرکز.

### ۴.۲ ESB

**ESB** لایهٔ میانی است که:

- Message Routing، Transformation، Protocol Bridging انجام می‌دهد；
- سرویس‌ها مستقیم به هم وصل نیستند؛ همه از Bus عبور می‌کنند.

```mermaid
graph LR
 S1[Service A] --> ESB[Enterprise Service Bus]
 S2[Service B] --> ESB
 S3[Service C] --> ESB
 ESB --> S1
 ESB --> S2
 ESB --> S3
```

### ۴.۳ مشکلات ESB-centric

| مشکل | اثر |
|------|-----|
| Smart Pipe | منطق Business در Bus — Bottleneck |
| Single Point of Failure | Bus down → همه down |
| Versioning Hell | Transformation برای هر نسخه |
| Slow Change | تغییر نیازمند تیم Integration |

### ۴.۴ SOA در برابر Microservices

Microservices از SOA الهام گرفته اما:

- سرویس‌های کوچک‌تر با **Autonomous Team (تیم خودمختار)**؛
- **Smart Endpoints, Dumb Pipes** (Smart Endpoint/نقطهٔ پایان هوشمند، لولهٔ ساده) — منطق در سرویس، Bus فقط Message؛
- HTTP/JSON یا gRPC به‌جای SOAP؛
- **Decentralized Governance**؛
- **Database per Service**.

SOA ≠ Microservices؛ ولی هر دو Service-Oriented‌اند.

## ۵. Microservices تعریف و ویژگی‌ها

### ۵.۱ تعریف کاربردی

**Microservices** سبکی است که سیستم را به مجموعه‌ای از سرویس‌های:

1. **Small enough (به‌اندازهٔ کافی کوچک)** — معمولاً یک Bounded Context یا Business Capability؛
2. **Independently Deployable (مستقل قابل استقرار)**؛
3. **Loosely Coupled (س loosely جفت)** — از طریق API/Message؛
4. **Organized around Business Capabilities (سازمان‌یافته حول قابلیت کسب‌وکار)**؛
5. **Owned by a Team (متعلق به یک تیم)**.

تعریف Martin Fowler / James Lewis (خلاصه): معماری که سرویس‌ها را به‌صورت مجموعه‌ای کوچک و مستقل Deploy می‌کند، هر کدام در Process خود، با ارتباط سبک (HTTP/Message).

### ۵.۲ ویژگی‌های کلیدی (نه الزام فنی)

| ویژگی | معنی عملی |
|--------|-----------|
| Independent Deploy | Deploy سرویس A بدون Redeploy B |
| Polyglot | زبان/DB متفاوت per service (با احتیاط) |
| Decentralized Data | DB per service |
| Design for Failure | Timeout، Circuit Breaker |
| Infrastructure Automation | CI/CD، IaC |

### ۵.۳ اندازهٔ «Micro»

Micro به معنی «۱۰ خط کد» نیست. معیار:

- یک تیم دو‑پizza (۵–۹ نفر) می‌تواند مالک باشد؛
- Domain را در سر بگنجاند (Cognitive Load)؛
- در یک Sprint قابل فهم و تغییر.

سرویس ۵۰۰۰۰۰ LOC با ۴۰ Endpoint god service است، نه Micro.

### ۵.۴ ارتباط

- **Sync**: REST، gRPC
- **Async**: Kafka، RabbitMQ، SNS/SQS
- **API Gateway** برای Client خارجی

## ۶. جدول مقایسهٔ جامع

| معیار | Classic Monolith | Modular Monolith | SOA (+ ESB) | Microservices |
|--------|------------------|------------------|-------------|---------------|
| Deploy Unit | 1 | 1 | چند، اغلب سنگین | Many small |
| Data | DB واحد | DB واحد / Schema split | اغلب مشترک/Integrated | DB per service |
| Coupling | بالا | متوسط (با Rule) | متوسط–بالا (Bus) | پایین (با هزینه شبکه) |
| Team Structure | یک تیم | چند Module Owner | مرکزی + Integration | Team per service |
| Transaction | ACID | ACID (محدود cross-module) | Distributed TX سنگین | Saga / Eventual |
| Tech Stack | یکی | عمدتاً یکی | heterogene | Polyglot ممکن |
| Operational Cost | پایین | پایین–متوسط | بالا | بالا |
| Time to Market اولیه | سریع | سریع | کند | کندتر |
| Scale Independent | خیر | محدود | تا حدی | بله |
| Best When | Startup، MVP | رشد با مرز Domain | Enterprise Legacy Integration | Scale تیم/Traffic، مرز روشن |

## ۷. مسیر تکاملی معماری

### ۷.۱ Strangler Fig Pattern (پیش‌نمایش)

**Strangler Fig** یعنی تدریجاً قابلیت را از Monolith بیرون بکشید و Route ترافیک را عوض کنید؛ Monolith تا خشک شدن باقی می‌ماند.

```mermaid
graph LR
 Client --> Proxy[Reverse Proxy / Gateway]
 Proxy -->|new paths| MS[New Microservice]
 Proxy -->|legacy paths| Mono[Legacy Monolith]
```

### ۷.۲ مسیر پیشنهادی

```
Phase 1: Classic Monolith (MVP)
    ↓
Phase 2: Modular Monolith (enforce boundaries)
    ↓
Phase 3: Extract hottest / most independent capability
    ↓
Phase 4: More services + Platform (Observability, CI)
    ↓
Phase 5: Retire Monolith pieces
```

### ۷.۳ Big Bang Rewrite خطرناک

«کل سیستم را ۱۸ ماه Microservice می‌کنیم» معمولاً:

- Feature Freeze؛
- Business از دست می‌رود؛
- پروژه Cancel.

استخراج تدریجی با Strangler امن‌تر است (فصل ۳ و ۱۷).

### ۷.۴ معیار استخراج اول

کاندید اول معمولاً:

- Traffic بالا، نیاز Scale مستقل؛
- Release Cycle متفاوت از Core؛
- Team جدا آماده؛
- مرز Domain واضح؛
- کمترین Cross-Transaction با بقیه.

## ۸. چه چیزی Microservice نیست

### ۸.۱ چک‌لیست «نه Microservice»

| ادعا | واقعیت |
|------|--------|
| «هر Entity یک سرویس» | Nano-services؛ هزینه شبکه >> منطق |
| «سه Repo داریم» | Repo ≠ Service boundary |
| «Kubernetes داریم» | Orchestration ≠ Architecture |
| «Docker Compose با ۱۰ container» | ممکن است Distributed Monolith |
| «Team Backend و Team Frontend جدا» | Split تیم ≠ Split Domain |
| «Layer Split: API / BL / DB services» | Split فنی، نه Business |

### ۸.۲ Layer-based Split

```
api-service      → فقط Controller
business-service → فقط Logic
data-service     → فقط Repository
```

هر Feature یک Call زنجیره‌ای Cross-Layer می‌خواهد؛ Coupling بدتر، Latency بیشتر، مالکیت مبهم.

### ۸.۳ CRUD Microservices

سرویس «UserCreate»، «UserRead»، «UserUpdate» جدا — Database مشترک — Anti-Pattern کلاسیک.

## ۹. Shared Database Fallacy

### ۹.۱ توهم

«سرویس‌ها جدا‌اند ولی همه به یک PostgreSQL وصل‌اند؛ فقط Table متفاوت.»

اگر:

- سرویس A مستقیم `SELECT` از Table سرویس B بزند؛
- Migration بدون هماهنگی همه را بشکند؛
- Transaction Cross-Table بین «سرویس‌ها» با DB Constraint انجام شود؛

**شما Monolith توزیع‌شده دارید**، نه Microservices.

### ۹.۲ چرا خطرناک است؟

```mermaid
graph TB
 S1[Order Service]
 S2[Inventory Service]
 S3[Payment Service]
 DB[(Shared Database)]
 S1 --> DB
 S2 --> DB
 S3 --> DB
 S1 -.->|direct SQL to inventory table| DB
```

- Deploy مستقل وهم است (Schema Lock)؛
- Scaling DB یک نقطهٔ Bottleneck؛
- هیچ Team مالک Schema کامل نیست؛
- Refactor به سرویس واقعی سخت می‌شود.

### ۹.۳ راه درست (پیش‌نمایش)

- هر سرویس فقط به Schema/DB خودش؛
- دادهٔ دیگر از API یا Event؛
- **Anti-Corruption Layer (لایهٔ ضد فساد)** برای Legacy (فصل ۴).

### ۹.۴ استثناءهای محدود

- **Modular Monolith** با Schema جدا در یک DB Instance (مرحلهٔ گذار)؛
- Read Replica فقط برای Reporting با Lag پذیرفته‌شده؛
- Legacy Monolith هنوز Source of Truth تا Strangler کامل شود.

## ۱۰. Distributed Monolith

### ۱۰.۱ تعریف

**Distributed Monolith**: چند Deploy Unit شبکه‌ای که:

- باید با هم Release شوند؛
- Database یا Schema مشترک دارند؛
- Sync Call زنجیره‌ای اجباری؛
- Failure یکی همه را down می‌کند.

بدترین حالت: پیچیدگی Microservices + Coupling Monolith.

### ۱۰.۲ نشانه‌ها

- «Deploy سرویس Payment بدون Order ممکن نیست»
- Integration Test ۱۵ سرویس برای هر PR
- Circular Dependency بین سرویس‌ها
- DBA یک نفر برای «همه Microservices»
- Version Contract هر هفته Breaking

### ۱۰.۳ درمان

- برگشت به Modular Monolith موقت؛
- Merge سرویس‌های Coupled؛
- Async و Event برای Decouple؛
- مرز Domain را دوباره ترسیم (فصل ۴–۵).

## ۱۱. مثال‌های دنیای واقعی

### ۱۱.۱ E-commerce (ساده‌شده)

| سبک | شکل |
|-----|-----|
| Monolith | یک App: catalog + cart + order + payment |
| Modular | Module جدا، یک Deploy |
| Microservices | `catalog-service`, `order-service`, `payment-service`, ... |

### ۱۱.۲ Netflix (تاریخچه)

از Monolith به Microservices برای Scale و Velocity تیم؛ هزینه: Platform Engineering عظیم (Chaos Monkey، Spinnaker، ...). درس: Microservices بدون Platform = درد.

### ۱۱.۳ Shopify

Modular Monolith at scale — Monolith بزرگ ولی Module‌بندی قوی؛ استخراج انتخابی. درس: همه به Microservices نیاز ندارند.

## ۱۲. خطاهای رایج

| خطا | پیامد |
|-----|--------|
| Microservices برای Resume | Over-engineering |
| کپی Netflix در Startup ۵ نفره | Bankruptcy عملیاتی |
| نادیده گرفتن Modular Monolith | مرز ضعیف از روز اول |
| ESB دوباره با نام «Platform Team» | Bottleneck جدید |
| Shared DB با نام سرویس جدا | Distributed Monolith |

## ۱۳. تمرین‌ها

### تمرین ۱

سیستم با ۴ Repo، یک PostgreSQL، Foreign Key بین Tableهای سرویس‌های مختلف. نام معماری واقعی چیست؟ سه Risk بنویسید.

### تمرین ۲

برای SaaS B2B با تیم ۶ نفره، Monolith / Modular / Microservices را توصیه کنید با دلیل.

### تمرین ۳

Diagram یک Modular Monolith فروشگاه با Moduleهای Order، Catalog، Shipping.draw با mermaid یا ASCII.

### تمرین ۴

سه سوال بپرسید تا بفهمید ادعای «ما Microservices داریم» درست است یا نه.

<details>
<summary>راهنمای کوتاه</summary>

**۱**: Distributed Monolith؛ Schema coupling، Deploy وابسته، Scaling DB.

**۲**: Modular Monolith یا Classic Monolith؛ تیم کوچک، مرز Module از الان.

**۳**: (نمونه) Proxy → Modules با interface عمومی؛ DB schemas جدا.

**۴**: آخرین بار یک سرویس بدون بقیه Deploy شد؟ DB مشترک؟ تیم per service؟

</details>

## ۱۴. جمع‌بندی

**Classic Monolith** ساده و برای شروع اغلب درست است.**Modular Monolith** مرز Domain را بدون هزینهٔ کامل شبکه تمرین می‌دهد.**SOA** سرویس‌گرا اما اغلب با ESB و سرویس درشت.**Microservices** استقلال Deploy و تیم را با هزینهٔ Operational و دادهٔ توزیع‌شده می‌خرد.

Microservice واقعی: مرز Business، DB مالکیت‌شده، Deploy مستقل. **Shared Database** و **Layer Split** Anti-Pattern‌اند. مسیر تکامل: MVP Monolith → Modular → Strangler Extract.

## ۱۵. خروجی پایان فصل

- چهار سبک معماری را مقایسه و Use Case هر کدام را نام می‌برید؛
- Distributed Monolith را از Microservice واقعی تشخیص می‌دهید؛
- Shared DB Fallacy را در طراحی رد می‌کنید؛
- آمادهٔ [فصل ۳: Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md) هستید.

---

**قبلی:** [پیش‌نیازها و مبانی توزیع‌شده](01-prerequisites-and-distributed-foundations.md)  
**بعدی:** [چه زمانی استفاده کنیم؛ Trade-off و سازمان](03-when-to-use-tradeoffs-and-organization.md)
