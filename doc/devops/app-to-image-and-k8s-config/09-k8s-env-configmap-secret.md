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

# ۰۹. تزریق Env در Kubernetes

**هدف یادگیری:** با `env`، `envFrom`، ConfigMap و Secret مقادیر را به Container بدهید طوری که Spring آن‌ها را بخواند.

**پیش‌نیاز:** [فصل ۰۸](08-process-env-to-spring-property.md)

**خروجی پایان فصل:** یک Deployment کامل با ConfigMap برای تنظیمات غیرحساس و Secret برای پسورد می‌نویسید.

**قبلی:** [از Env پردازه تا Property](08-process-env-to-spring-property.md) | **بعدی:** [Mount فایل Config](10-volume-mount-and-spring-config-location.md)

---

## ۱. سه شکل تزریق Env

### ۱.۱ مقدار ثابت در Pod Spec

```yaml
containers:
  - name: my-app
    image: registry.example.com/team/my-app:1.0.0
    env:
      - name: SERVER_PORT
        value: "8080"
      - name: SPRING_DATASOURCE_URL
        value: jdbc:postgresql://postgres:5432/app
```

ساده؛ برای Secret مناسب نیست (در Git و `kubectl get pod -o yaml` دیده می‌شود).

### ۱.۲ از ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-app-config
data:
  SERVER_PORT: "8080"
  SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/app
  PAYMENT_BASE_URL: https://pay.internal.example
```

در Deployment:

```yaml
env:
  - name: SERVER_PORT
    valueFrom:
      configMapKeyRef:
        name: my-app-config
        key: SERVER_PORT
  - name: SPRING_DATASOURCE_URL
    valueFrom:
      configMapKeyRef:
        name: my-app-config
        key: SPRING_DATASOURCE_URL
```

یا یکجا با `envFrom`:

```yaml
envFrom:
  - configMapRef:
      name: my-app-config
```

`envFrom` هر کلید `data` را به یک Env هم‌نام تبدیل می‌کند — عالی وقتی نام کلیدها همان قرارداد Spring/Env شماست.

### ۱.۳ از Secret

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: my-app-db
type: Opaque
stringData:
  SPRING_DATASOURCE_USERNAME: appuser
  SPRING_DATASOURCE_PASSWORD: s3cret
```

```yaml
envFrom:
  - secretRef:
      name: my-app-db
```

یا `valueFrom.secretKeyRef` برای تک‌کلید.

> Secret در etcd به‌صورت base64 ذخیره می‌شود؛ رمزنگاری در Rest بستگی به تنظیم خوشه دارد. برای حساسیت بالا: External Secrets، Vault، cloud secret store — [فصل ۱۴](14-security-immutable-images-secrets.md).

## ۲. مثال یکپارچه با Spring

`application.yml` داخل Image:

```yaml
server:
  port: ${SERVER_PORT:8080}
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL}
    username: ${SPRING_DATASOURCE_USERNAME}
    password: ${SPRING_DATASOURCE_PASSWORD}
```

Manifestها:

```yaml
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-app-config
data:
  SERVER_PORT: "8080"
  SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/app
---
apiVersion: v1
kind: Secret
metadata:
  name: my-app-db
type: Opaque
stringData:
  SPRING_DATASOURCE_USERNAME: appuser
  SPRING_DATASOURCE_PASSWORD: change-me
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: my-app
  template:
    metadata:
      labels:
        app: my-app
    spec:
      containers:
        - name: my-app
          image: registry.example.com/team/my-app:1.0.0
          ports:
            - containerPort: 8080
          envFrom:
            - configMapRef:
                name: my-app-config
            - secretRef:
                name: my-app-db
```

جریان ذهنی:

```text
ConfigMap + Secret
  → env داخل Container
  → System.getenv
  → Spring Property
  → DataSource
```

## ۳. `env` در برابر `envFrom`

| | `env` + valueFrom | `envFrom` |
|---|-------------------|-----------|
| کنترل | تک‌تک کلیدها؛ می‌توانید Rename کنید | همهٔ کلیدها هم‌نام |
| Rename | `name: DB_URL` از کلید `url` | خیر — نام کلید = نام Env |
| تداخل نام | واضح‌تر | اگر دو منبع یک کلید داشته باشند، آخرین برنده است (ترتیب لیست) |

Rename نمونه:

```yaml
env:
  - name: SPRING_DATASOURCE_URL
    valueFrom:
      configMapKeyRef:
        name: my-app-config
        key: jdbc-url
```

کلید داخل ConfigMap می‌تواند `jdbc-url` باشد؛ Env برای Spring همان `SPRING_DATASOURCE_URL` شود.

## ۴. چه زمانی Config عوض می‌شود؟

- ویرایش ConfigMap/Secret **به‌خودی‌خود Process را ری‌استارت نمی‌کند**؛
- Env در لحظهٔ **ساخت Container** فریز می‌شود؛
- بعد از تغییر: `kubectl rollout restart deployment/my-app` یا ابزارهایی که hash Config را در Annotation بگذارند تا Pod عوض شود.

## ۵. اتصال به سرویس‌های داخل خوشه

به‌جای IP خام، اغلب از DNS سرویس Kubernetes استفاده می‌کنید:

```text
jdbc:postgresql://postgres.payments.svc.cluster.local:5432/app
```

یا اگر در همان Namespace هستید: `postgres:5432`. این مقدار داخل ConfigMap است — نه داخل Image.

## ۶. متغیرهای از پیش‌تعریف‌شدهٔ Pod

گاهی مفید:

```yaml
env:
  - name: POD_NAME
    valueFrom:
      fieldRef:
        fieldPath: metadata.name
  - name: POD_IP
    valueFrom:
      fieldRef:
        fieldPath: status.podIP
```

برای لاگ و تریس؛ کمتر برای datasource.

## ۷. جمع‌بندی

- Kubernetes با گذاشتن Env روی Process به Spring غذا می‌دهد.
- ConfigMap = غیرحساس؛ Secret = حساس.
- نام کلیدها را با قرارداد Spring/Env هم‌تراز کنید یا Rename کنید.
- تغییر Config معمولاً نیازمند Restart است.

**چک خروج:** با مثال بخش ۲ Deploy کنید؛ `kubectl exec … printenv SPRING_DATASOURCE_URL` را چک کنید.
