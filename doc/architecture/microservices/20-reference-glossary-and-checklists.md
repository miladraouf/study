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

# ۲۰. مرجع فشرده، واژه‌نامه و چک‌لیست‌ها

این فصل برای **مراجعهٔ سریع** است: واژه‌نامه، ماتریس تصمیم، درخت عیب‌یابی، و چک‌لیست‌های معماری/امنیت/عملیات/آزمون. جای مطالعهٔ مفهومی فصل‌های ۱–۱۹ را نمی‌گیرد.

مسیر تمرین: [فصل ۱۹ — آزمایشگاه‌ها و پروژه‌های Expert](19-hands-on-labs-and-expert-projects.md)

## فهرست

1. [روش استفاده](#روش-استفاده)
2. [واژه‌نامه فشرده](#واژهنامه-فشرده)
3. [ماتریس تصمیم سریع](#ماتریس-تصمیم-سریع)
4. [درخت عیب‌یابی](#درخت-عیبیابی)
5. [چک‌لیست مرز و دامنه](#چکلیست-مرز-و-دامنه)
6. [چک‌لیست داده و Consistency](#چکلیست-داده-و-consistency)
7. [چک‌لیست Resilience و ارتباط](#چکلیست-resilience-و-ارتباط)
8. [چک‌لیست امنیت](#چکلیست-امنیت)
9. [چک‌لیست Observability و SLO](#چکلیست-observability-و-slo)
10. [چک‌لیست Deploy و Platform](#چکلیست-deploy-و-platform)
11. [چک‌لیست Testing](#چکلیست-testing)
12. [چک‌لیست Anti-Pattern و Ready for Expert](#چکلیست-anti-pattern-و-ready-for-expert)
13. [ارجاع متقابل فصل‌ها](#ارجاع-متقابل-فصلها)

---

## روش استفاده

- هنگام Design Review فقط چک‌لیست مرتبط را باز کنید.
- هنگام Incident از درخت عیب‌یابی شروع کنید؛ جزئیات را در فصل لینک‌شده بخوانید.
- واژه‌نامه برای هم‌زبانی تیم است؛ تعریف کامل در فصل اصلی است.
- اعداد SLO/Timeout نمونه هستند — با اندازه‌گیری محیط خود جایگزین کنید.

---

## واژه‌نامه فشرده

| اصطلاح | معنی کوتاه | فصل |
|--------|------------|-----|
| Microservice | سرویس مستقل Deploy حول دامنه | ۲، ۵ |
| Monolith | یک واحد Deploy یکپارچه | ۲ |
| Modular Monolith | یک Deploy با مرز ماژول قوی | ۲، ۳ |
| SOA | معماری سرویس‌گرا؛ اغلب ESB-محورتر | ۲ |
| Bounded Context | مرز زبانی/مدلی DDD | ۴ |
| Ubiquitous Language | زبان مشترک تیم و مدل | ۴ |
| Database per Service | هر سرویس مالک دادهٔ خود | ۹ |
| Shared Database | Anti-Pattern جفت‌شدگی داده | ۹، ۱۸ |
| API Gateway | ورودی متمرکز Client | ۸ |
| BFF | Backend اختصاصی یک تجربهٔ Client | ۸ |
| Sync / Async | انتظار پاسخ فوری در برابر پیام ناهم‌زمان | ۶، ۷ |
| Domain Event | واقعیت رخ‌داده داخل Context | ۷، ۱۶ |
| Integration Event | قرارداد رویداد بین Contextها | ۱۶ |
| Message Broker | میان‌افزار صف/استریم | ۷ |
| At-Least-Once | تحویل حداقل یک‌بار؛ نیاز Idempotency | ۷ |
| Outbox | انتشار Event هم‌تراکنش با Write | ۹ |
| Inbox | حذف Duplicate در Consumer | ۹ |
| Idempotency | تکرار بدون اثر مضاعف | ۹، ۱۰ |
| Saga | تراکنش توزیع‌شده با Compensation | ۹ |
| Choreography | هماهنگی با Event بدون Orchestrator مرکزی | ۹ |
| Orchestration | هماهنگی متمرکز Workflow | ۹ |
| CQRS | جداسازی مدل Command و Query | ۱۶ |
| Event Sourcing | State از تاریخچهٔ Event | ۱۶ |
| Projection / Read Model | View ساخته‌شده از Event | ۹، ۱۶ |
| Circuit Breaker | قطع فراخوانی به وابستگی ناپایدار | ۱۰ |
| Bulkhead | ایزوله کردن منابع در برابر Cascade | ۱۰ |
| Timeout / Deadline | مهلت؛ انتشار مهلت در زنجیره | ۱۰ |
| Service Discovery | یافتن Instance سالم | ۱۱ |
| Service Mesh | لایهٔ جانبی ترافیک و Policy | ۱۱ |
| Zero Trust | عدم اعتماد پیش‌فرض به شبکه | ۱۲ |
| mTLS | هویت و رمز دوسویه | ۱۲ |
| SLI / SLO / SLA | شاخص، هدف داخلی، قرارداد خارجی | ۱۳ |
| Error Budget | بودجهٔ خطای مجاز برای تغییر | ۱۳، ۱۷ |
| Trace / Span | ردگیری درخواست توزیع‌شده | ۱۳ |
| Contract Test | آزمون سازگاری Producer/Consumer | ۱۵ |
| Strangler Fig | استخراج تدریجی از Monolith | ۱۷ |
| Distributed Monolith | چند فرایند با جفت‌شدگی سخت Deploy/داده | ۵، ۱۸ |
| Golden Path | مسیر استاندارد Platform | ۱۷ |
| Cognitive Load | بار شناختی تیم | ۱۷ |
| Poison Message | پیام غیرقابل‌پردازش مکرر | ۷، ۱۸ |
| DLQ | صف نامهٔ مرده | ۷ |

---

## ماتریس تصمیم سریع

### Monolith در برابر Microservices

| اگر… | متمایل به |
|------|-----------|
| تیم کوچک، دامنه نه‌چندان روشن | Modular Monolith |
| نیاز مقیاس تیمی و Deploy مستقل واقعی | Microservices |
| فقط جدا کردن Repository بدون آمادگی Ops | نکنید — پیچیدگی بدون سود |

### Sync در برابر Async

| نیاز | انتخاب |
|------|--------|
| پاسخ فوری کاربر / اعتبارسنجی قوی | Sync |
| Fan-out، Buffer، Temporal Decoupling | Async Event/Command |
| Workflow طولانی با Compensation | Saga (اغلب Async) |

### Choreography در برابر Orchestration

| پیچیدگی Flow کم، تیم‌ها مستقل | Choreography |
| Branching/Timeout زیاد، دید متمرکز لازم | Orchestration / Process Manager |

### CQRS / Event Sourcing

| فقط Query Cross-Service | Read Model / CQRS سبک |
| Audit و Replay عمیق ضروری | Event Sourcing برای همان Context |
| CRUD ساده | نه ES، نه CQRS اجباری |

---

## درخت عیب‌یابی

### Latency یا Timeout زنجیره‌ای

```text
p99 بالاست؟
├─ Trace کدام Span طولانی است؟
│  ├─ DB → Query/Index/Pool
│  ├─ Dependency HTTP → Timeout؟ Retry طوفان؟ Circuit؟
│  └─ Queue lag → Consumer کند / Poison / Scale
└─ همه Spanها کم ولی کلی زیاد؟ → Serialization / Mesh / فاصلهٔ AZ
```

جزئیات: [فصل ۶، ۱۰، ۱۳](13-observability-slo-and-troubleshooting.md)

### ناسازگاری داده بین سرویس‌ها

```text
Dual Write؟
├─ بله بدون Outbox → همان را Fix کنید
└─ Outbox هست؟
   ├─ Publisher گیر کرده؟
   ├─ Consumer بدون Inbox Duplicate می‌سازد؟
   └─ Projection lag / ترتیب Event؟
```

جزئیات: [فصل ۹، ۱۶](09-data-per-service-consistency-and-saga.md)

### Discovery / Config

```text
Instance در Load Balancing نیست؟
├─ Readiness Fail
├─ ثبت نادرست در Registry/DNS
└─ Config/Secret کهنه پس از Deploy
```

جزئیات: [فصل ۱۱](11-service-discovery-config-and-mesh.md)

### Auth بین سرویس‌ها

```text
401/403 بین‌سرویسی؟
├─ Clock skew روی JWT
├─ Audience/Scope غلط
├─ Cert منقضی / Trust bundle
└─ Gateway Token را به پایین Propagate نمی‌کند
```

جزئیات: [فصل ۱۲](12-security-identity-and-zero-trust.md)

### Deploy / Rollback

```text
پس از Release خطا؟
├─ Contract شکسته → Rollback + Fix Version
├─ Migration ناسازگار → Expand/Contract اضطراری
└─ فقط یک AZ/Node → ظرفیت و Probe
```

جزئیات: [فصل ۱۴](14-containers-orchestration-and-deployment.md)

### مشکوک به Distributed Monolith

```text
آیا Deploy مستقل ممکن است؟ خیر → DM
آیا داده مالک جدا دارد؟ خیر → DM
آیا Failure ایزوله است؟ خیر → ریسک DM
```

جزئیات: [فصل ۵، ۱۷، ۱۸](18-threat-model-incidents-and-anti-patterns.md)

---

## چک‌لیست مرز و دامنه

- [ ] زبان Ubiquitous برای Context نوشته شده است
- [ ] مرز سرویس از دامنه است نه از لایهٔ فنی
- [ ] Owner تیم و کانال Escalation مشخص است
- [ ] API عمومی و رویدادهای Integration فهرست شده‌اند
- [ ] وابستگی‌های Sync حیاتی کمتر از حد قابل‌تحمل‌اند
- [ ] ADR برای تصمیم‌های مرزی وجود دارد

---

## چک‌لیست داده و Consistency

- [ ] هیچ JOIN مستقیمی به DB سرویس دیگر نیست
- [ ] Outbox یا CDC معادل برای Dual Write
- [ ] Inbox / Idempotency Key روی Consumer و Command
- [ ] Saga و Compensation برای جریان چندسرویسی نوشتن
- [ ] انتظار Eventual Consistency به محصول/پشتیبانی توضیح شده
- [ ] Backup و مالکیت Schema روشن است
- [ ] Projection در صورت وجود قابل Rebuild است

---

## چک‌لیست Resilience و ارتباط

- [ ] Timeout صریح روی همهٔ فراخوانی‌های شبکه
- [ ] Retry فقط روی خطاهای امن + Jitter + سقف
- [ ] Circuit Breaker / Bulkhead روی وابستگی‌های شکننده
- [ ] Deadline Propagation در زنجیره
- [ ] محدودیت اندازه و Schema Validation برای پیام
- [ ] DLQ + Alert برای Poison
- [ ] Idempotency در برابر At-Least-Once

---

## چک‌لیست امنیت

- [ ] AuthN کاربر در Edge؛ AuthZ در سرویس‌ها تکرار یا متمرکز کنترل‌شده
- [ ] هویت Workload به Workload (mTLS یا معادل)
- [ ] Secret خارج از Git/Image؛ چرخش‌پذیر
- [ ] Least privilege برای DB، Broker ACL، CI
- [ ] PII در Log/Trace/Event حداقل و Mask شده
- [ ] Threat Model برای مسیرهای Tier-1 به‌روز است
- [ ] Supply Chain: Scan و Pin Image

---

## چک‌لیست Observability و SLO

- [ ] Log ساختاریافته با `trace_id` و `service`
- [ ] Metric RED/USE با Cardinality کنترل‌شده
- [ ] Tracing توزیع‌شده End-to-End
- [ ] SLO و Error Budget برای مسیرهای حیاتی
- [ ] Alert مبتنی بر Symptom/SLO نه فقط CPU
- [ ] Dashboard طلایی per service (کم‌حجم)
- [ ] Runbook از Alert لینک شده است

---

## چک‌لیست Deploy و Platform

- [ ] Pipeline مستقل per service با Quality Gate
- [ ] Image Immutable با Tag غیر `latest`
- [ ] استراتژی Deploy متناسب Tier (Rolling/Canary/…)
- [ ] Rollback تمرین‌شده برای App و آگاهی از Migration
- [ ] Expand/Contract برای تغییر ناسازگار
- [ ] Catalog سرویس: Owner، Tier، وابسته‌ها
- [ ] هزینه با Label/Tag قابل تخصیص است
- [ ] Golden Path برای سرویس جدید کمتر از Ticket طولانی

---

## چک‌لیست Testing

- [ ] هرم متوازن: Unit زیاد، E2E کم و حیاتی
- [ ] Consumer-Driven Contract در CI
- [ ] Integration با Testcontainers یا معادل ایزوله
- [ ] آزمون Idempotency و Compensation
- [ ] Flaky Test قرنطینه یا حذف می‌شود نه Ignore دائمی
- [ ] can-i-deploy یا معادل قبل از Prod

---

## چک‌لیست Anti-Pattern و Ready for Expert

### Anti-Pattern سریع

- [ ] Shared Database بین سرویس‌های «مستقل»
- [ ] Nano-services بدون مرز دامنه
- [ ] Gateway خدا
- [ ] Mesh/ابزار به‌جای رفع مرز
- [ ] E2E تنها تور نجات
- [ ] Trust به شبکهٔ داخلی
- [ ] Strangler بدون حذف نهایی
- [ ] Deploy قطاری اجباری برای همهٔ سرویس‌ها

### Ready for Expert (خودارزیابی)

- [ ] تفاوت Microservice و Distributed Monolith را با مثال می‌گویم
- [ ] برای یک Use Case Sync/Async و Saga را طراحی می‌کنم
- [ ] Outbox/Inbox را پیاده یا Review کرده‌ام
- [ ] Trace یک شکست را بدون حدس SSH یافته‌ام
- [ ] Contract Test در Pipeline دیده‌ام
- [ ] Threat Model یک مسیر را نوشته‌ام
- [ ] هزینه و Cognitive Load را در یک ADR وارد کرده‌ام
- [ ] آزمایش‌های کلیدی [فصل ۱۹](19-hands-on-labs-and-expert-projects.md) را Pass کرده‌ام

اگر بیش از دو مورد Anti-Pattern فعال و بدون Owner اصلاح دارید، قبل از افزودن الگوی Expert جدید، بدهی معماری را پاک کنید.

---

## ارجاع متقابل فصل‌ها

| موضوع | فصل‌ها |
|-------|--------|
| مبانی توزیع‌شده و منظرهٔ معماری | ۱، ۲، ۳ |
| DDD و تجزیه | ۴، ۵ |
| ارتباط و قرارداد | ۶، ۷، ۸ |
| داده، Saga، Resilience، Discovery | ۹، ۱۰، ۱۱ |
| امنیت، Observability، Deploy، Test | ۱۲، ۱۳، ۱۴، ۱۵ |
| EDA/CQRS، Platform/هزینه، تهدید/Anti-Pattern | ۱۶، ۱۷، ۱۸ |
| تمرین و مرجع | ۱۹، ۲۰ |

---

## جمع‌بندی مجموعه

Microservices وقتی ارزشمند است که **مرز دامنه**، **استقلال Deploy**، **مالکیت داده**، **تاب‌آوری شبکه**، **هویت بین‌سرویسی**، **مشاهده‌پذیری** و **حداقل پیچیدگی Platform** هم‌زمان جدی گرفته شوند. الگوها ابزارند؛ Expert بودن یعنی Trade-off را قبل از Production بنویسید و Failure را طراحی کنید.

---

← [فصل قبل: آزمایشگاه‌ها و پروژه‌های Expert](19-hands-on-labs-and-expert-projects.md) | [فهرست مجموعه](00-README.md) →
