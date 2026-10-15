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

# ۱۸. مدل تهدید، رخداد و Anti-Patternها

این فصل Microservices را از زاویهٔ **Threat Model (مدل تهدید)**، **Incident (رخداد)** و **Anti-Pattern (الگوی اشتباه)** می‌بیند. امنیت فصل ۱۲ و Observability فصل ۱۳ را پیش‌فرض می‌گیرد و روی شکست‌های معماری، سازمانی و عملیاتی تمرکز می‌کند — به‌ویژه تشخیص زودهنگام **Distributed Monolith**.

> **اصل:** مهاجم و خرابی هر دو از Weakest Link (ضعیف‌ترین حلقه) وارد می‌شوند: اغلب Identity بین‌سرویسی سست، Shared Database، Chatty Sync بدون Deadline، یا تیم بدون Owner. مدل تهدید را برای مسیر واقعی بنویسید، نه برای «معماری به‌طور کلی».

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [روش ساخت Threat Model برای Microservices](#روش-ساخت-threat-model-برای-microservices)
4. [دارایی‌ها و مرزهای اعتماد](#داراییها-و-مرزهای-اعتماد)
5. [سناریوهای تهدید رایج](#سناریوهای-تهدید-رایج)
6. [Incident Response در سیستم توزیع‌شده](#incident-response-در-سیستم-توزیعشده)
7. [کاتالوگ Anti-Patternها](#کاتالوگ-anti-patternها)
8. [تشخیص Distributed Monolith](#تشخیص-distributed-monolith)
9. [Playbookهای نمونه](#playbookهای-نمونه)
10. [خطاهای رایج در پاسخ و طراحی](#خطاهای-رایج-در-پاسخ-و-طراحی)
11. [تمرین‌های عملی](#تمرین‌های-عملی)
12. [جمع‌بندی](#جمع‌بندی)
13. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- Threat Model را برای یک مسیر درخواست End-to-End بسازید.
- دارایی، Trust Boundary و مهاجم را در سطح سرویس و Platform مشخص کنید.
- رخداد توزیع‌شده را با Containment بدون نابودکردن شواهد مدیریت کنید.
- Anti-Patternهای معماری و سازمانی را قبل از Production تشخیص دهید.
- Distributed Monolith را با نشانه‌های عینی از Microservices واقعی تفکیک کنید.
- Playbook کوتاه برای نشت Secret، Poison Message و Cascade Failure بنویسید.

---

## پیش‌نیازها

- [فصل ۱۲: امنیت، Identity و Zero Trust](12-security-identity-and-zero-trust.md)
- [فصل ۱۳: Observability، SLO و عیب‌یابی](13-observability-slo-and-troubleshooting.md)
- [فصل ۵ و ۹ و ۱۰](05-decomposition-strategies-and-service-boundaries.md) برای مرز، داده و Resilience
- [فصل ۱۷](17-operations-platform-cost-and-evolution.md) برای مالکیت و Platform

---

## روش ساخت Threat Model برای Microservices

گام‌ها (مشابه STRIDE کاربردی، بدون وسواس فرمول):

1. **دامنه:** کدام Use Case؟ مثلاً `Checkout` از Client تا Payment.
2. **دارایی:** پول، PII، Inventory صحت، Availability فروش.
3. **نقشهٔ جریان:** Gateway → سرویس‌ها → DB/Broker → سیستم خارجی.
4. **مرز اعتماد:** User، Edge، Service Mesh، Data Store، Vendor.
5. **مهاجم:** External، Insider، Supply Chain، همسایهٔ شبکه‌ای در Cluster.
6. **سوءاستفاده:** Spoofing، Tampering، Repudiation، Info Disclosure، DoS، Elevation.
7. **کنترل و شکاف:** چه چیزی هست، چه چیزی فقط روی کاغذ است.
8. **ریسک باقیمانده:** پذیرفته با Owner و تاریخ بازبینی.

```mermaid
flowchart LR
 User -->|HTTPS| GW[API Gateway]
 GW -->|mTLS?| O[Order]
 O -->|Event| B[Broker]
 O -->|HTTP| P[Payment]
 P -->|API Key?| PSP[Payment Provider]
 O --> ODB[(Order DB)]
```

برای هر فلش بپرسید: احراز هویت چیست؟ مجوز چیست؟ اگر طرف خراب یا مخرب باشد چه می‌شود؟

---

## دارایی‌ها و مرزهای اعتماد

### دارایی‌ها (فراتر از Database)

- Token کاربر، Refresh، Session
- Service Identity (SPIFFE/cert، API Key داخلی)
- Secret در Vault و نسخهٔ قدیمی در Memory/Log
- Schema و Contract API/Event
- پیام در Broker (PII در Payload؟)
- Backup و Snapshot
- Pipeline و Artifact Registry (Supply Chain)
- Feature Flag و Config که رفتار امنیتی را عوض می‌کند
- کلید رمزنگاری Projection/ES (Crypto-shredding)

### مرزهای اعتماد متداول

| مرز | خطر اگر سست باشد |
|-----|-------------------|
| اینترنت ↔ Gateway | Auth فقط روی UI؛ API مستقیم باز |
| Gateway ↔ Services | Flat Network؛ هر Pod به همه |
| Service ↔ Service | Trust به IP داخلی |
| Service ↔ Broker | Topic بدون ACL؛ هر Consumer همه را می‌خواند |
| Service ↔ DB | Credential مشترک یا Network Policy ندارد |
| CI ↔ Prod | Deploy با اجازهٔ بیش از حد |
| Vendor ↔ شما | Callback بدون Verify امضا |

Zero Trust اینجا شعار نیست: **هر hop هویت و مجوز مستقل می‌خواهد.**

---

## سناریوهای تهدید رایج

### ۱. Lateral Movement داخل Cluster

یک سرویس کم‌اهمیت RCE می‌شود؛ بدون Network Policy و mTLS به DB پرداخت می‌رسد.

**کنترل:** Identity workload، least privilege، Policy شبکه، Secret محدود per-service.

### ۲. Token سرقت‌شده و Replay

JWT کاربر از Log یا XSS؛ سرویس‌های Downstream فقط Signature را چک می‌کنند بدون Audience/Scope.

**کنترل:** Short-lived token، Audience، Binding، لغو، عدم Log کردن Authorization خام.

### ۳. Poison / Malicious Message

Producer مخرب یا باگ دار Payload عظیم یا Event جعلی با `orderId` دیگران می‌فرستد.

**کنترل:** Schema validation، ACL تولید، Idempotency با مالکیت، DLQ + Alert، اندازهٔ محدود.

### ۴. Supply Chain

Image پایه یا Library آلوده؛ Pipeline بدون Sign/Scan.

**کنترل:** SBOM، Scan، Sign، Admission Policy، Pin digest.

### ۵. Dependency DoS و Cascading Failure

سرویس کند بدون Timeout؛ Retry طوفان؛ Circuit باز نمی‌شود — از کار انداختن غیرعمدی کل Checkout.

**کنترل:** فصل ۱۰ به‌عنوان کنترل امنیتی Availability؛ Rate Limit؛ Bulkhead؛ Load Shedding.

### ۶. Insider و Over-privileged CI

Token Deploy می‌تواند Secret همهٔ Namespaceها را بخواند.

**کنترل:** تفکیک محیط، OIDC کوتاه‌عمر، Approval برای Prod، Audit.

---

## Incident Response در سیستم توزیع‌شده

### تفاوت با Monolith Incident

- علائم در یک سرویس است؛ ریشه در دیگری.
- Rollback یک سرویس ممکن است Contract را بشکند.
- «قطع همه» ممکن است Compensation و صف را خراب‌تر کند.

### چرخهٔ کوتاه

1. **Detect:** Alert مبتنی بر SLO / نشانهٔ امنیتی
2. **Triage:** Severity، User Impact، Blast Radius
3. **Contain:** Flag، Traffic Shed، Isolate Namespace، Revoke Credential
4. **Diagnose:** Trace ID، Correlation، Change Timeline
5. **Eradicate / Mitigate:** Fix، Rotate، Replay کنترل‌شده
6. **Recover:** Restore ترافیک، تأیید SLO
7. **Learn:** Postmortem بدون سرزنش + Action با Owner

```text
در ۳۰ دقیقهٔ اول:
- Bridge باز کن و Incident Commander تعیین کن
- Timeline تغییرات ۲ ساعت اخیر را بکش
- یک Trace نمونهٔ شکست را ذخیره کن
- تصمیم Containment را ثبت کن (چرا این و نه آن)
```

### حفظ شواهد

- قبل از Delete گستردهٔ Pod/Log، Snapshot یا Export بگیرید.
- Secret را Rotate کنید اما زمان Compromise را در Timeline نگه دارید.
- پیام‌های DLQ را بدون هماهنگی پاک نکنید.

---

## کاتالوگ Anti-Patternها

### معماری و داده

| Anti-Pattern | نشانه | درمان اولیه |
|--------------|-------|-------------|
| Shared Database | چند سرویس JOIN روی یک Schema | مالکیت داده + API/Event |
| Distributed Monolith | Deploy همزمان اجباری | مرز و Contract مستقل |
| Chatty Sync | ۱۰+ RPC برای یک Click | Aggregate بهتر / Async / BFF |
| Nano-services | صد سرویس ۲۰ خطی | Merge تا مرز دامنه |
| Gateway God | تمام منطق کسب‌وکار در Gateway | Gateway نازک؛ منطق در سرویس |
| Event as RPC | انتظار پاسخ اجباری همه‌جا | Sync برای Query فوری؛ Event برای Fact |
| Dual Write بدون Outbox | DB و Broker ناهم‌خوان | Transactional Outbox |
| Shared Library دامنه | نسخهٔ Library کل ناوگان را قفل می‌کند | Contract عمومی؛ منطق داخل سرویس |

### امنیت و عملیات

| Anti-Pattern | نشانه | درمان اولیه |
|--------------|-------|-------------|
| Perimeter Trust | «داخل Cluster امن است» | mTLS + AuthZ |
| Secret در Image/Git | Leak در History | Vault + Scan |
| Observability بعدی | Debug با SSH به Prod | سه Pillar از روز اول |
| E2E به‌عنوان تور نجات | Pipeline همیشه قرمز/فلکی | Contract + Pyramid |
| Platform Ticket Hell | صف هفته‌ای | Self-Service |
| Ignore Error Budget | Deploy روی سیستم سوخته | Policy فصل ۱۳/۱۷ |

### سازمانی

| Anti-Pattern | نشانه | درمان |
|--------------|-------|--------|
| Conways Accident | سرویس = کپی ساختار سیاسی بدون دامنه | هم‌ترازی عمدی تیم/مرز |
| Ownership مبهم | Alert بدون صفحه | Catalog اجباری |
| Big Bang Rewrite | دو سال پروژه بدون Cutover | Strangler |
| Resume-Driven Design | انتخاب فناوری برای CV | ADR با معیار کسب‌وکار |

---

## تشخیص Distributed Monolith

چک‌لیست عینی — اگر چند مورد «بله» است، نام Microservices گمراه‌کننده است:

1. آیا تغییر یک فیلد اغلب چند سرویس را هم‌زمان Deploy می‌کند؟
2. آیا Test فقط وقتی همه با هم در یک Environment بالا باشند سبز می‌شود؟
3. آیا Database مشترک یا Schema بدون مالک دارید؟
4. آیا Timeout/Retry تعریف نشده و یک سرویس کند همه را می‌خواباند؟
5. آیا تیم‌ها برای Release هفتگی «قطار Deploy» هماهنگ می‌کنند چون وابستگی سخت دارند؟
6. آیا Service Catalog و Owner واقعی نیست؟
7. آیا Contract Test وجود ندارد و فقط E2E شکننده هست؟

```mermaid
flowchart TB
 Q1{Deploy مستقل؟}
 Q1 -->|خیر| DM[Distributed Monolith]
 Q1 -->|بله| Q2{داده مالک جدا؟}
 Q2 -->|خیر| DM
 Q2 -->|بله| Q3{Failure ایزوله؟}
 Q3 -->|خیر| Risk[ریسک بالا / نزدیک DM]
 Q3 -->|بله| MS[Microservice سالم‌تر]
```

درمان: ابتدا مرز و داده و Contract؛ نه افزودن Mesh به‌عنوان سرپوش.

---

## Playbookهای نمونه

### Playbook A — نشت Service Token

1. شدت: High/Critical بر اساس Scope
2. Contain: Revoke فوری Token/Cert؛ قطع مسیر مشکوک
3. شناسایی: Audit دسترسی؛ Trace فراخوانی‌های غیرعادی
4. Rotate همه Secretهای هم‌تراز
5. Patچ مسیر Leak (Log، Bundle، Issue)
6. Postmortem و تست جلوگیری از Commit Secret

### Playbook B — Cascade Timeout در Checkout

1. Symptom: Error Rate Gateway و p99 بالا
2. Identify: کدام Dependency کند است (Dependency dashboard)
3. Contain: Circuit باز، Fallback، غیرفعال کردن ویژگی غیرحیاتی
4. Scale یا Rollback مقصر
5. تأیید Idempotency برای Retry طوفان
6. Action: Deadline Propagation اجباری در Template

### Playbook C — Poison Message و Lag صف

1. Lag Consumer و DLQ رشد
2. نمونه پیام را در محیط امن بررسی کنید (PII!)
3. Fix Consumer یا Schema؛ Replay کنترل‌شده
4. اگر حمله: ACL و Auth Producer را سخت کنید
5. Alert روی DLQ depth و Poison rate

### قالب حداقل Playbook

```text
Name:
Service Tier:
Triggers (Alert/Symptom):
Severity mapping:
Immediate actions (contain):
Diagnostics checklist:
Rollback / Flag options:
Communication (who/when):
Escalation:
Recovery validation:
Postmortem deadline:
```

---

## خطاهای رایج در پاسخ و طراحی

### ۱. Restart به‌عنوان تنها ابزار

بدون فهم State و صف، Restart ممکن است Duplicate و ناسازگاری بسازد.

### ۲. سرزنش فرد به‌جای سیستم

بدون Blameless، سیگنال واقعی Incident پنهان می‌شود.

### ۳. Threat Model یک‌بار برای همیشه

پس از افزودن Broker یا Vendor جدید، مدل کهنه است.

### ۴. Anti-Pattern را با ابزار براق پوشاندن

Mesh روی Shared DB همچنان Distributed Monolith است.

### ۵. نبود معیار خروج از بحران

«سبز شد» بدون چک SLO و صف و Compensation یعنی عود مجدد.

---

## تمرین‌های عملی

### تمرین ۱ — Threat Model Checkout

نمودار اعتماد و ۵ تهدید برتر با کنترل موجود/غایب.

### تمرین ۲ — Anti-Pattern Audit

سیستم فعلی یا فرضی را با جدول Anti-Pattern امتیاز دهید (۰–۲ هر ردیف).

### تمرین ۳ — Distributed Monolith Quiz

۷ سؤال چک‌لیست را برای یک پروژهٔ واقعی جواب دهید؛ اگر ≥۳ بله، طرح اصلاح ۹۰ روزه بنویسید.

### تمرین ۴ — Playbook

یک Playbook برای «Payment Provider 5xx طولانی» شامل Flag و پیام کاربر.

### تمرین ۵ — Tabletop

با تیم ۳۰ دقیقه Tabletop: Token سرویس Analytics نشت کرده — Timeline را روی کاغذ پر کنید.

---

## جمع‌بندی

- Threat Model مسیر واقعی و مرز اعتماد می‌خواهد، نه اسلاید کلی.
- Availability و Cascade بخشی از مدل تهدیدند.
- Incident توزیع‌شده با Containment، Timeline و شواهد پیش می‌رود.
- Anti-Patternها اغلب سازمانی/داده‌ای‌اند قبل از اینکه «کمبود Kafka» باشند.
- Distributed Monolith با نشانه‌های Deploy، داده و Test تشخیص داده می‌شود.
- Playbook کوتاه و تمرین‌شده از ابزار جدید بدون Owner مفیدتر است.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. Threat Model یک Use Case را در یک جلسه بنویسید.
2. حداقل سه Playbook عملیاتی/امنیتی برای سیستم خود داشته باشید.
3. Anti-Patternهای فعال را اولویت‌بندی و به ADR/Backlog وصل کنید.
4. Distributed Monolith را با معیار عینی تشخیص دهید.
5. Tabletop Incident را بدون Production واقعی اجرا کنید.

---

← [فصل قبل: عملیات، Platform و تکامل](17-operations-platform-cost-and-evolution.md) | [فصل بعد: آزمایشگاه‌ها و پروژه‌های Expert](19-hands-on-labs-and-expert-projects.md) →
