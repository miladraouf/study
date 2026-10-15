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

# ۱۲. امنیت، Identity (هویت) و Zero Trust (اعتماد صفر)

## فهرست

1. [اهداف یادگیری](#اهداف-یادگیری)
2. [پیش‌نیازها](#پیش‌نیازها)
3. [مدل تهدید Microservices](#مدل-تهدید-microservices)
4. [User Auth (احراز هویت کاربر) در برابر Service Auth (احراز هویت سرویس)](#user-auth-احراز-هویت-کاربر-در-برابر-service-auth-احراز-هویت-سرویس)
5. [JWT، OAuth2 و OIDC در Edge (لبه)](#jwt-oauth2-و-oidc-در-edge-لبه)
6. [mTLS بین سرویس‌ها](#mtls-بین-سرویس‌ها)
7. [Zero Trust؛ مدل ذهنی](#zero-trust-مدل-ذهنی)
8. [Least Privilege (حداقل امتیاز)](#least-privilege-حداقل-امتیاز)
9. [Secrets Management (مدیریت رازها)](#secrets-management-مدیریت-رازها)
10. [Confused Deputy (نمایندهٔ گیج)](#confused-deputy-نمایندهٔ-گیج)
11. [Token Propagation (انتشار توکن) در برابر Token Exchange (تبادل توکن)](#token-propagation-انتشار-توکن-در-برابر-token-exchange-تبادل-توکن)
12. [API Abuse (سوءاستفاده از API) و دفاع](#api-abuse-سوءاستفاده-از-api-و-دفاع)
13. [چک‌لیست امنیتی Microservices](#چک‌لیست-امنیتی-microservices)
14. [خطاهای رایج و Incident (رخداد)](#خطاهای-رایج-و-incident-رخداد)
15. [تمرین‌های عملی](#تمرین‌های-عملی)
16. [جمع‌بندی](#جمع‌بندی)
17. [خروجی پایان فصل](#خروجی-پایان-فصل)

---

## اهداف یادگیری

پس از مطالعهٔ این فصل می‌توانید:

- **User Authentication (احراز هویت کاربر)** و **Service Authentication (احراز هویت سرویس)** را تفکیک و برای هر کدام الگوی مناسب انتخاب کنید.
- جریان **OAuth2 (مجوزدهی)** و **OIDC (OpenID Connect)** را در **API Gateway (دروازهٔ API)** و BFF (Backend for Frontend) توضیح دهید.
- **mTLS (TLS متقابل)** را به‌عنوان لایهٔ Trust (اعتماد) بین Workload (بارکاری) پیاده یا از Mesh بهره ببرید.
- **Zero Trust (اعتماد صفر)** را به Policy (سیاست) عملیاتی — Verify Explicitly، Least Privilege، Assume Breach — تبدیل کنید.
- **Token Propagation** و **Token Exchange** را مقایسه و **Confused Deputy** را اجتناب کنید.
- در برابر **API Abuse** از Rate Limit، AuthZ (مجوزدهی) و Monitoring دفاع کنید.

> **اصل:** در Microservices، «داخل شبکهٔ داخلی امن است» یک فرض خطرناک است. هر Hop (پرش) باید **Identity** و **Authorization (مجوز)** داشته باشد.

---

## پیش‌نیازها

- [فصل ۸: قرارداد API و Gateway](08-api-contracts-versioning-and-gateway.md) — نقش Gateway و BFF.
- [فصل ۱۱: Discovery، Config و Mesh](11-service-discovery-config-and-mesh.md) — mTLS در Mesh و Secret.
- آشنایی پایه با HTTP، TLS و مفهوم Session/Token.

---

## مدل تهدید Microservices

### سطح حمله گسترش‌یافته

| Monolith | Microservices |
|----------|---------------|
| یک Perimeter (مرز) | چندین API، چند Database |
| یک Process | شبکهٔ East-West (شرق-غرب) پرترافیک |
| یک Log Stream | Trace بین سرویس‌ها |

### دارایی‌های حیاتی

1. **User Identity (هویت کاربر)** — JWT، Session، PII (اطلاعات شخصی).
2. **Service Identity (هویت سرویس)** — Certificate، SPIFFE ID، Client Credential.
3. **Data at Rest (داده در سکون)** — Database، Backup، Object Storage.
4. **Data in Transit (داده در حرکت)** — TLS بین Client، Gateway، Service.
5. **Secrets** — API Key، DB Password، Signing Key.
6. **Supply Chain (زنجیرهٔ تأمین)** — Image، Dependency، CI/CD Token.

### STRIDE در Context (زمینه) توزیع‌شده

- **Spoofing (جعل):** سرویس جعلی خود را `payment-service` معرفی کند.
- **Tampering (دستکاری):** Message در Broker تغییر کند بدون Integrity (یکپارچگی).
- **Repudiation (انکار):** عملیات بدون Audit Log.
- **Information Disclosure (افشا):** Log حاوی Token یا PII.
- **Denial of Service (انکار سرویس):** Retry Storm یا API Abuse.
- **Elevation of Privilege (ارتقای امتیاز):** Token کاربر برای Admin API استفاده شود.

---

## User Auth (احراز هویت کاربر) در برابر Service Auth (احراز هویت سرویس)

### User Auth

- **موضوع (Subject):** انسان یا Device (دستگاه) نهایی.
- **هدف:** «این کاربر کیست؟» و «چه مجوزی دارد؟»
- **مکانیزم:** Password + MFA (احراز چندمرحله‌ای)، OIDC Login، Passkey.
- **توکن:** معمولاً **JWT (JSON Web Token)** یا Opaque Session ID.
- **محل اعتبارسنجی:** Gateway، BFF، یا Resource Server (سرور منبع).

### Service Auth

- **موضوع:** Application، Pod، Cron Job، CI Pipeline.
- **هدف:** «این Workload مجاز است با سرویس X صحبت کند؟»
- **مکانیزم:** mTLS Certificate، OAuth2 **Client Credentials Grant**، API Key (با احتیاط).
- **توکن:** Access Token سرویس‌به‌سرویس یا Identity از Certificate.
- **محل اعتبارسنجی:** هر سرویس مقصد — نه فقط Gateway.

### چرا تفکیک مهم است؟

- **Lifetime (عمر):** User Token کوتاه؛ Service Credential بلندتر اما با Rotation.
- **Scope (دامنه):** User «سفارش خودش»؛ Service «همهٔ سفارش‌ها برای پردازش Batch».
- **Revocation (ابطال):** Logout کاربر ≠ Rotate Service Cert.
- **Audit:** باید بدانید عمل توسط User بود یا Automation.

```mermaid
flowchart TB
 USER[User / Browser]
 GW[API Gateway]
 BFF[BFF]
 ORDERS[orders-service]
 PAYMENT[payment-service]

 USER -->|OIDC Login| GW
 GW -->|User JWT| BFF
 BFF -->|User JWT or derived| ORDERS
 ORDERS -->|Service Token / mTLS| PAYMENT
```

---

## JWT، OAuth2 و OIDC در Edge (لبه)

### OAuth2 (چارچوب مجوزدهی)

**OAuth2** پروتکل **Authorization (مجوز)** است — «اجازهٔ دسترسی به Resource» — نه لزوماً Authentication.

**Grant Type (نوع اعطا)**های رایج:

| Grant | کاربرد | ریسک |
|-------|--------|------|
| **Authorization Code + PKCE** | SPA، Mobile، Web | پایین — استاندارد امروز |
| **Client Credentials** | Service-to-Service | متوسط — Scope محدود |
| **Device Code** | TV، IoT | متوسط |
| **Resource Owner Password** | Legacy | **بالا — اجتناب** |

### OIDC (لایهٔ Identity روی OAuth2)

**OIDC** **ID Token** می‌دهد — Claims (ادعاها) دربارهٔ User: `sub`، `email`، `name`.
**UserInfo Endpoint** برای Profile اضافی.

### JWT ساختار

```
Header.Payload.Signature
```

**Payload** نمونه:

```json
{
  "iss": "https://auth.example.com",
  "sub": "user-12345",
  "aud": "orders-api",
  "exp": 1735689600,
  "scope": "orders:read orders:write",
  "roles": ["customer"]
}
```

### اعتبارسنجی JWT در Resource Server

1. **Signature (امضا)** با Public Key از **JWKS (JSON Web Key Set)**.
2. **`exp` / `nbf`** — Clock Skew (انحراف ساعت) ± چند دقیقه.
3. **`aud`** — Token برای این API صادر شده؟
4. **`iss`** — از IdP (Identity Provider) مورد اعتماد؟
5. **Scope / Role** برای AuthZ.

### Gateway Pattern (الگوی دروازه)

- Gateway **TLS Termination** و **Token Validation** یکبار.
- Header داخلی: `X-User-Id`، `X-Scopes` — **فقط** اگر شبکهٔ داخلی Zero Trust است؛ در غیر این صورت Token را Propagate کنید یا Exchange کنید.
- **هرگز** JWT را در Query String نگذارید — Log و Referer لو می‌رود.

---

## mTLS بین سرویس‌ها

**mTLS (Mutual TLS)** هر دو طرف Certificate ارائه می‌دهند.

### مزایا

- **Encryption (رمزنگاری)** East-West.
- **Strong Authentication** — فقط Workload با Cert معتبر.
- **Identity** پایدار — SPIFFE: `spiffe://trust.domain/ns/production/sa/orders`.

### SPIFFE / SPIRE

- **SPIFFE ID** استاندارد Identity برای Workload.
- **SPIRE** Agent Certificate کوتاه‌عمر صادر می‌کند.
- Kubernetes، VM، Cloud — یک مدل واحد.

### پیاده‌سازی

1. **Application-level:** هر سرویس TLS Client Cert می‌خواهد.
2. **Mesh:** Istio/Linkerd Sidecar mTLS را Transparent (شفاف) می‌کند.
3. **Service Mesh + AuthorizationPolicy:** فقط `orders` → `payment` مجاز.

```yaml
# Istio AuthorizationPolicy مفهومی
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: payment-from-orders
spec:
  selector:
    matchLabels:
      app: payment
  action: ALLOW
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/production/sa/orders"]
```

### نکات عملی

- **Certificate Rotation** خودکار — کوتاه‌عمر (ساعت/روز).
- **Trust Bundle** در همهٔ Cluster یکسان.
- mTLS **جایگزین AuthZ** نیست — «اتصال مجاز» ≠ «عمل مجاز».

---

## Zero Trust؛ مدل ذهنی

**Zero Trust (اعتماد صفر)** فرض نمی‌کند شبکهٔ داخلی امن است.

### سه اصل NIST

1. **Verify Explicitly (صریحاً تأیید کن)** — هر Request؛ Identity، Device Posture (وضعیت)، Context.
2. **Least Privilege Access (دسترسی حداقلی)** — Just-in-Time (به‌موقع)، Scope محدود.
3. **Assume Breach (فرض نفوذ)** — Segment (بخش‌بندی)، Encrypt، Monitor، Blast Radius (شعاع انفجار) کوچک.

### در Microservices

| لایه | اقدام |
|------|-------|
| **Edge** | WAF، Rate Limit، Bot Detection |
| **Gateway** | OAuth2/OIDC، Token Introspection |
| **Service** | AuthZ per Endpoint، Input Validation |
| **Network** | NetworkPolicy، mTLS |
| **Data** | Encryption at Rest، Row-level Security |
| **Ops** | Audit Log، SIEM، Secret Rotation |

### تفاوت با «VPN = امن»

VPN فقط به Perimeter می‌چسبد. Zero Trust هر **Call (فراخوانی)** را می‌سنجد — حتی از داخل VPC (شبکهٔ خصوصی مجازی).

---

## Least Privilege (حداقل امتیاز)

### سطوح

1. **Network:** فقط Port لازم باز — `orders` به `5432` payment DB دسترسی ندارد.
2. **Identity:** Service Account (حساب سرویس) جدا per Service.
3. **Database:** User DB فقط CRUD روی Schema خود.
4. **API Scope:** `orders:read` نه `admin:*`.
5. **Cloud IAM:** Role حداقلی برای Pod (IRSA، Workload Identity).

### RBAC و ABAC

- **RBAC (Role-Based Access Control):** نقش `support` → read-only orders.
- **ABAC (Attribute-Based):** `user.region == order.region` → اجازه.

در Microservices **Policy Engine (موتور سیاست)** متمرکز — OPA (Open Policy Agent)، Cedar — تصمیم یکنواخت می‌دهد.

### Anti-Pattern

- یک **Super Token** برای همهٔ سرویس‌های داخلی.
- Shared Database User بین سرویس‌ها.
- `cluster-admin` برای Application Pod.

---

## Secrets Management (مدیریت رازها)

### چرخهٔ حیات Secret

1. **Generate (تولید)** — تصادفی قوی؛ نه Password انسانی.
2. **Store (ذخیره)** — Vault، KMS.
3. **Distribute (توزیع)** — Sidecar Inject، CSI Driver — نه env در Image.
4. **Use (استفاده)** — فقط در Memory؛ zeroize پس از استفاده.
5. **Rotate (چرخش)** — بدون Downtime؛ Dual Credential موقت.
6. **Revoke (ابطال)** — پس از Incident.

### Dynamic Secret

Vault **Database Credential** موقت صادر می‌کند — TTL کوتاه؛ افشای Log کم‌خطرتر.

### Signing Key برای JWT

- **Asymmetric (نامتقارن):** IdP Private Key؛ Resource Public Key از JWKS.
- **Key Rotation:** `kid` در Header؛ چند Key هم‌زمان Valid.

---

## Confused Deputy (نمایندهٔ گیج)

**Confused Deputy:** سرویس با امتیاز بالا درخواست کاربر با امتیاز پایین را بدون بررسی اجرا می‌کند — یا Token کاربر را در Call بعدی سوءاستفاده می‌کند.

### سناریو

1. User با Scope `orders:read` به `gateway` درخواست می‌زند.
2. Gateway به `admin-service` با **Service Credential ادمین** می‌گوید: «سفارش User را بده».
3. `admin-service` بدون چک Ownership (مالکیت) همهٔ Data را برمی‌گرداند.

### دفاع

- **Resource Server** همیشه **Subject** و **Scope** Token User را چک کند.
- **Service** نباید با امتیاز خودش به‌جای User عمل کند مگر **Impersonation (جعل هویت)** صریح و Audit‌شده.
- **Pass User Token** به سرویس بعدی فقط اگر آن سرویس JWT User را Validate کند.

---

## Token Propagation (انتشار توکن) در برابر Token Exchange (تبادل توکن)

### Token Propagation

User JWT از Gateway → BFF → orders → payment **بدون تغییر** عبور می‌کند.

**مزایا:** Audit زنجیره‌ای؛ AuthZ با Scope User.
**معایب:** Token بزرگ؛ Coupling به IdP؛ **Over-permission** اگر سرویس میانی Scope وسیع ببیند.

### Token Exchange (RFC 8693)

سرویس `orders` User Token را به IdP می‌دهد و **Access Token جدید** با Scope محدود `payment:charge` برای `payment` می‌گیرد.

**مزایا:** Least Privilege؛ Token کوتاه‌عمر Downstream.
**معایب:** Latency؛ وابستگی به IdP؛ پیاده‌سازی پیچتر.

### Service Token جدا

`orders` با **Client Credentials** به `payment` — User Context در Body/Header جدا: `X-User-Id` با Signature داخلی.

**مناسب:** وقتی IdP Token Exchange ندارد؛ **اما** Header باید Tamper-proof (ضد دستکاری) باشد.

### جدول تصمیم

| شرایط | پیشنهاد |
|-------|---------|
| AuthZ بر اساس User در همهٔ Hop | Propagation + Validate هر Hop |
| Scope سرویس‌ها متفاوت | Token Exchange |
| فقط Service Logic | Client Credentials + User Context امضاشده |

---

## API Abuse (سوءاستفاده از API) و دفاع

### vecteur حمله

- **Credential Stuffing (پرکردن اعتبارنامه)** — Login Endpoint.
- **Scraping (جمع‌آوری)** — API عمومی.
- **DoS / DDoS** — Endpoint گران.
- **Broken AuthZ** — IDOR (Insecure Direct Object Reference): `/orders/123` → `/orders/456`.
- **Rate Bypass** — Header جعلی `X-Forwarded-For`.

### دفاع لایه‌ای

1. **Rate Limiting** — per IP، per User، per API Key؛ Sliding Window.
2. **Bot Management** — CAPTCHA در Login؛ Behavioral Analysis.
3. **Input Validation** — Schema، Max Payload.
4. **AuthZ** — هر Resource با Owner چک شود.
5. **GraphQL:** Query Depth/Cost Limit.
6. **Audit & Alert** — Spike در 401/403/429.

### Gateway vs Service

- **Gateway:** Coarse (درشت) Rate Limit، Geo Block.
- **Service:** Fine-grained (ریزدان) Business Rule.

---

## چک‌لیست امنیتی Microservices

### Design (طراحی)

- [ ] User Auth و Service Auth مستند و جدا.
- [ ] Threat Model برای هر API جدید.
- [ ] Secrets خارج از Image و Git.
- [ ] TLS everywhere (Edge + East-West).
- [ ] Default Deny NetworkPolicy.

### Implementation (پیاده‌سازی)

- [ ] JWT Validation: signature، exp، aud، iss.
- [ ] AuthZ در Resource Server — نه فقط Gateway.
- [ ] No sensitive data in Log/Trace.
- [ ] Dependency Scanning در CI.
- [ ] Non-root Container User.

### Operations (عملیات)

- [ ] Secret Rotation برنامه‌ریزی‌شده.
- [ ] Certificate expiry Alert.
- [ ] Incident Runbook برای Token Leak.
- [ ] Penetration Test دوره‌ای.
- [ ] RBAC Kubernetes و Cloud ممیزی‌شده.

### Compliance (انطباق)

- [ ] PII minimization در Token و Log.
- [ ] Data residency per Region.
- [ ] Right to erasure در Event-driven System طراحی شده.

---

## خطاهای رایج و Incident (رخداد)

### ۱. Trust the Network

حمله Lateral Movement (حرکت افقی) پس از یک Pod Compromise. **mTLS + NetworkPolicy**.

### ۲. Long-lived JWT بدون Refresh

Token دزدیده ماه‌ها Valid. **Access کوتاه + Refresh Rotation**.

### ۳. Log کردن Authorization Header

GitHub Incident کلاسیک. **Redaction (حذف)** در Log Pipeline.

### ۴. Shared API Key

یک Key برای ۱۰ Partner — Revoke همه یا هیچ. **Key per Client**.

### ۵. Gateway AuthZ Only

مهاجم East-West از Gateway دور می‌زند. **Defense in Depth (دفاع عمقی)**.

### Runbook: Token Leak

1. Revoke Refresh / Rotate Signing Key.
2. Shorten TTL موقت.
3. Audit Access با `jti` / Session ID.
4. Notify User اگر PII در خطر.

---

## تمرین‌های عملی

### تمرین ۱ — User vs Service

برای «گزارش ماهانهٔ Batch» که Cron Job اجرا می‌کند و «مشاهدهٔ سفارش توسط Customer» — نوع Auth و Scope را مشخص کنید.

### تمرین ۲ — OIDC Flow

Authorization Code + PKCE را برای SPA رسم کنید. Token کجا ذخیره می‌شود؟ چرا Implicit Flow منسوخ است؟

### تمرین ۳ — Confused Deputy

سناریوی Gateway → Admin API را بازطراحی کنید تا IDOR ممکن نباشد.

### تمرین ۴ — Token Exchange

Propagation vs Exchange برای زنجیرهٔ ۴ سرویس — جدول Trade-off.

### تمرین ۵ — چک‌لیست

Stack خود را با چک‌لیست این فصل ارزیابی؛ ۵ Gap (شکاف) اولویت‌دار بنویسید.

---

## جمع‌بندی

- **User Auth** و **Service Auth** اهداف و مکانیزم متفاوت دارند.
- **OAuth2/OIDC** در Edge؛ **JWT** را کامل Validate کنید.
- **mTLS** و **SPIFFE** هویت Workload را در شبکه تقویت می‌کنند.
- **Zero Trust** هر Request را می‌سنجد؛ VPN کافی نیست.
- **Least Privilege**، **Secret Management** و اجتناب از **Confused Deputy** پایه‌اند.
- **Propagation vs Exchange** Trade-off Coupling و Scope است.
- **API Abuse** با Rate Limit، AuthZ و Monitoring کنترل می‌شود.

---

## خروجی پایان فصل

پس از این فصل باید بتوانید:

1. برای هر Endpoint نوع Identity موردنیاز را تعیین کنید.
2. JWT/OIDC را در Gateway و Resource Server پیاده‌سازی یا Review کنید.
3. mTLS یا Mesh Policy برای East-West پیشنهاد دهید.
4. Confused Deputy را در طراحی زنجیره تشخیص دهید.
5. چک‌لیست امنیتی را برای Release Gate استفاده کنید.

---

← [فصل قبل: Discovery، Config و Mesh](11-service-discovery-config-and-mesh.md) | [فصل بعد: Observability، SLO و عیب‌یابی](13-observability-slo-and-troubleshooting.md) →
