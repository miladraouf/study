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

# از پروژه تا Image و خواندن Config از Kubernetes؛ صفر تا Expert

این مجموعه برای کسی است که می‌داند «اپ را Docker می‌کنند و روی Kubernetes می‌اندازند»، اما هنوز این دو سؤال را عمیقاً حس نکرده:

1. **Image شدن** یعنی دقیقاً چه چیزی از سورس پروژه داخل یک فایل لایه‌لایه قفل می‌شود؟
2. وقتی در `application.yml` چیزی مثل `${DB_HOST}` می‌بینید، **کی، کجا و با چه قوانینی** مقدارش از Environment (محیط) کوبرنتیز پر می‌شود؟

> Image بسته‌بندی **کد و Runtime ثابت** است. Config محیط‌محور (مثلاً آدرس دیتابیس) معمولاً **داخل Image پخته نمی‌شود**؛ در لحظهٔ اجرا از بیرون — اغلب از Env کوبرنتیز — تزریق می‌شود. Spring Boot این دو دنیا را با Externalized Configuration (پیکربندی برون‌سپاری‌شده) به هم وصل می‌کند.

## ۱. موضوع در یک نگاه

جریان واقعی یک سرویس Spring Boot روی کوبرنتیز:

```text
Source (سورس)
  → Build (مثلاً mvn package) → JAR / Artifact
  → Dockerfile / Build Tool → Image (لایه‌لایه، فقط‌خواندنی)
  → Registry (رجیستری) → Pull روی Node
  → Pod / Container اجرا می‌شود
  → Kubernetes Env / ConfigMap / Secret را به Process می‌دهد
  → Spring Boot Property را از Env می‌خواند
  → application.yml با ${...} یا Relaxed Binding مقدار می‌گیرد
```

| سؤال روزمره | پاسخ کوتاه |
|-------------|------------|
| Image چیست؟ | Snapshot لایه‌لایهٔ فایل‌سیستم + Metadata اجرا (CMD، ENV پیش‌فرض، …) |
| Container چیست؟ | نمونهٔ در حال اجرای همان Image با یک Writable Layer |
| چرا `application.yml` داخل JAR است ولی DB URL عوض می‌شود؟ | چون مقدار Runtime از Env/فایل بیرونی Override (بازنویسی) می‌شود |
| Env کوبرنتیز چطور به Spring می‌رسد؟ | kubelet متغیرها را به Process کانتینر می‌دهد؛ Spring از `System.getenv` و PropertySource می‌خواند |
| `${SPRING_DATASOURCE_URL}` یعنی چه؟ | Placeholder؛ اگر Env ست باشد جایگزین می‌شود |

## ۲. دامنه و مرز مجموعه

**داخل دامنه:**

- مدل ذهنی Code → Artifact → Image → Container → Pod؛
- ساخت Image برای اپ JVM/Spring Boot (Dockerfile، Multi-stage، Layer)؛
- تفاوت مقدار Build-time و Runtime؛
- Externalized Configuration در Spring Boot؛
- Placeholder در YAML، Relaxed Binding، اولویت PropertySource؛
- تزریق Env در Kubernetes: `env`، `envFrom`، ConfigMap، Secret؛
- Mount فایل Config و `spring.config.location`؛
- پروفایل، اشتباهات رایج، عیب‌یابی، Build پیشرفته و امنیت Config.

**عمداً خارج از دامنه (جز ارجاع):**

- آموزش کامل Docker از صفر — جزئیات در [مجموعهٔ Docker](../docker/00-README.md)؛
- آموزش کامل Maven — در [Build و Maven](../../java/build-and-maven/00-README.md)؛
- کل Kubernetes (Networking، RBAC، Operator، …) به‌عنوان دورهٔ مستقل؛
- Spring Cloud Config Server / Consul به‌عنوان مسیر اصلی (فقط اشاره در مرزها).

## ۳. پیش‌نیازها

- آشنایی سطحی با Java و وجود یک پروژهٔ Spring Boot (حتی نمونه)؛
- دانستن اینکه «سرور» یک Process دارد و Process می‌تواند Environment Variable داشته باشد؛
- اختیاری ولی مفید: خواندن سریع [مفاهیم هستهٔ Image/Container](../docker/04-core-concepts-images-containers-layers.md).

## ۴. نقشهٔ فصل‌ها

### Foundations (مبانی)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 01 | [مدل ذهنی لولهٔ استقرار](01-mental-model-pipeline.md) | زنجیرهٔ Source→Pod را بدون قاطی‌کردن مراحل توضیح می‌دهید |
| 02 | [داخل Image در برابر Config بیرونی](02-baked-vs-runtime-config.md) | تشخیص می‌دهید چه چیزی باید Bake شود و چه چیزی نه |
| 03 | [از سورس تا JAR](03-from-source-to-jar.md) | نقش `mvn package` و محتوای JAR را می‌شناسید |

### Daily Use (کاربری روزمره)

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 04 | [Dockerfile و لایه‌های Image](04-dockerfile-and-image-layers.md) | برای Spring Boot یک Dockerfile چندمرحله‌ای می‌نویسید |
| 05 | [Build، Tag، Push به Registry](05-build-tag-push-registry.md) | Image را می‌سازید، Tag می‌زنید و به Registry می‌فرستید |

### Intermediate (میانی) — قلب سؤال Config

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 06 | [Externalized Configuration در Spring](06-spring-externalized-config.md) | می‌فهمید YAML فقط یکی از منابع Property است |
| 07 | [Placeholder و Relaxed Binding](07-yml-placeholders-and-relaxed-binding.md) | `${...}` و نگاشت `SPRING_DATASOURCE_URL` ↔ `spring.datasource.url` را مسلطید |
| 08 | [از Env پردازه تا Property](08-process-env-to-spring-property.md) | مسیر دقیق OS Env → Spring Environment را ردگیری می‌کنید |
| 09 | [تزریق Env در Kubernetes](09-k8s-env-configmap-secret.md) | با `env` / `envFrom` / ConfigMap / Secret مقدار را به Pod می‌دهید |
| 10 | [Mount فایل و spring.config.location](10-volume-mount-and-spring-config-location.md) | تفاوت Env و فایل Config روی Volume را می‌دانید |
| 11 | [Profile و چند محیط](11-profiles-and-multi-env.md) | `dev` / `prod` را بدون پختن Secret در Image مدیریت می‌کنید |

### Advanced و Expert

| # | فصل | خروجی مورد انتظار |
|---|-----|-------------------|
| 12 | [اشتباهات رایج و عیب‌یابی](12-common-mistakes-debugging.md) | علت «Env ست است ولی اپ نمی‌خواند» را پیدا می‌کنید |
| 13 | [Build پیشرفته: Jib، Buildpacks، Layered JAR](13-advanced-build-jib-buildpacks-layered.md) | مسیرهای ساخت Image بدون Dockerfile سنتی را می‌شناسید |
| 14 | [امنیت Image و Secret](14-security-immutable-images-secrets.md) | Secret را از Image و لاگ جدا نگه می‌دارید |
| 15 | [آزمایشگاه‌های عملی](15-hands-on-labs.md) | یک سرویس را از صفر تا Pod با Config واقعی می‌برید |
| 16 | [واژه‌نامه و چک‌لیست‌ها](16-glossary-and-checklists.md) | مرجع فشرده برای مرور سریع |

## ۵. خروجی هر سطح

| سطح | پس از این سطح می‌توانید… |
|-----|---------------------------|
| Foundations | بگویید Image «کپی جادویی پروژه» نیست؛ Artifact + Runtime لایه‌لایه است |
| Daily Use | Image Spring Boot بسازید و به Registry بفرستید |
| Intermediate | از Kubernetes Env به `application.yml` پل بزنید و Debug کنید |
| Advanced / Expert | Build بهینه، Secret امن، و استقرار قابل تکرار طراحی کنید |

## ۶. مسیرهای پیشنهادی مطالعه

- **فقط درک عمیق (کم‌زمان):** فصل‌های ۰۱ → ۰۲ → ۰۶ → ۰۷ → ۰۸ → ۰۹ → ۱۲
- **دست‌به‌کیبورد کامل:** از ۰۱ تا ۱۵ به‌ترتیب
- **عمیق‌تر در Docker:** بعد از ۰۴ و ۰۵، به [Dockerfile](../docker/06-dockerfile-building-images.md) و [Env در Docker](../docker/11-environment-config-secrets-and-health.md) برگردید

## ۷. شروع

از [فصل ۰۱ — مدل ذهنی لولهٔ استقرار](01-mental-model-pipeline.md) شروع کنید.
