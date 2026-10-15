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

# ۰۶. Externalized Configuration در Spring

**هدف یادگیری:** بفهمید `application.yml` تنها منبع حقیقت نیست؛ Spring یک Environment چندلایه از PropertySourceها می‌سازد.

**پیش‌نیاز:** [فصل ۰۵](05-build-tag-push-registry.md)؛ آشنایی با وجود `application.yml` در پروژه.

**خروجی پایان فصل:** اولویت منابع Config را می‌گویید و می‌دانید Env چرا روی YAML می‌نشیند.

**قبلی:** [Build/Tag/Push](05-build-tag-push-registry.md) | **بعدی:** [Placeholder و Relaxed Binding](07-yml-placeholders-and-relaxed-binding.md)

---

## ۱. مشکل واقعی

شما یک فایل دارید:

```yaml
server:
  port: 8080
spring:
  datasource:
    url: jdbc:postgresql://db:5432/app
```

ولی در Kubernetes می‌خواهید بدون Rebuild، Port یا URL عوض شود. اگر Spring فقط همان فایل را می‌خواند، مجبورید Image جدا per محیط بسازید — ضدالگو.

راه‌حل Spring: **Externalized Configuration** — مقادیر از چند منبع می‌آیند و با هم Merge / Override می‌شوند.

## ۲. مدل ذهنی: Environment و PropertySource

وقتی اپ بالا می‌آید:

1. Spring یک شیء `Environment` می‌سازد؛
2. چند `PropertySource` به آن اضافه می‌شود (فایل، Env، سیستم، CLI، …)؛
3. وقتی کدی `environment.getProperty("spring.datasource.url")` می‌زند یا `@Value` / `@ConfigurationProperties` می‌خواند، Spring از **بالاترین اولویت** مقدار را برمی‌گرداند.

```text
درخواست کلید spring.datasource.url
        │
        ▼
  جست‌وجو در PropertySourceها از اولویت بالا به پایین
        │
        ▼
  اولین منبعی که کلید را دارد برنده است
```

## ۳. منابع رایج (ساده شده برای ذهن)

ترتیب دقیق نسخه به نسخه و با Profile کمی فرق دارد؛ برای کار روزمره این مدل کافی است (از **قوی به ضعیف**):

1. **Command-line arguments** — `--spring.datasource.url=...`
2. **Java System properties** — `-Dspring.datasource.url=...`
3. **OS Environment Variables** — همان چیزی که Kubernetes تزریق می‌کند
4. **Profile-specific application files** — `application-prod.yml`
5. **application.yml / application.properties** پیش‌فرض داخل JAR
6. **مقادیر پیش‌فرض در `@ConfigurationProperties` / کد**

پس اگر در YAML نوشته باشید `url: jdbc:h2:...` و در کوبرنتیز Env درست ست شده باشد، **Env برنده است** (برای همان کلید معادل).

اسناد رسمی Spring Boot «Externalized Configuration» جدول کامل را دارد؛ اینجا هدف مدل ذهنی عملی است.

## ۴. سه سبک خواندن در کد

### الف) Placeholder داخل YAML

```yaml
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL}
```

وقتی فایل لود می‌شود، `${...}` Resolve می‌شود. جزئیات: [فصل ۰۷](07-yml-placeholders-and-relaxed-binding.md).

### ب) بدون Placeholder؛ فقط کلید استاندارد

```yaml
spring:
  datasource:
    url: jdbc:h2:mem:dev
```

اگر Env با نام معادل Relaxed Binding ست شود (`SPRING_DATASOURCE_URL`)، باز هم Override می‌شود — حتی بدون `${}` در YAML. این همان جایی است که خیلی‌ها غافلگیر می‌شوند.

### ج) `@ConfigurationProperties` / `@Value`

```java
@ConfigurationProperties(prefix = "spring.datasource")
public record DataSourceProps(String url, String username, String password) {}
```

این‌ها از همان `Environment` می‌خوانند؛ منبع نهایی می‌تواند YAML یا Env باشد.

## ۵. چرا این مدل برای Kubernetes عالی است؟

کوبرنتیز فقط بلد است به Process بگوید:

```text
SPRING_DATASOURCE_URL=jdbc:postgresql://prod-db:5432/app
DB_PASSWORD=***
```

نمی‌داند YAML چیست. Spring پلی است که:

- Env استاندارد OS را می‌گیرد؛
- به Propertyهای نقطه‌دار (`spring.datasource.url`) نگاشت می‌کند؛
- به DataSource و بقیهٔ Beanها می‌دهد.

پس «خواندن از environment کوبرنتیز در application.yml» در واقع دو قدم است:

1. K8s → Env پردازه ([فصل ۰۹](09-k8s-env-configmap-secret.md))
2. Env پردازه → Spring Property ([فصل ۰۸](08-process-env-to-spring-property.md))

## ۶. مشاهدهٔ آنچه واقعاً لود شده

در توسعه (نه با Secret در لاگ Production):

```yaml
logging:
  level:
    org.springframework.boot.context.config: DEBUG
```

یا Actuator در صورت فعال بودن:

```text
/actuator/env
/actuator/configprops
```

با احتیاط: Actuator می‌تواند Secret لو بدهد؛ در Prod محدود و امن کنید — [فصل ۱۴](14-security-immutable-images-secrets.md).

## ۷. جمع‌بندی

- `application.yml` یک PropertySource است، نه تنها منبع.
- Env معمولاً روی مقادیر داخل JAR می‌نشیند.
- Kubernetes Config را به Spring نمی‌فهماند؛ Env را به Process می‌دهد و Spring ترجمه می‌کند.

**چک خروج:** یک کلید را در YAML بگذارید، با Env Override کنید، ثابت کنید مقدار Env برنده شده (لوکال با `java -jar`).
