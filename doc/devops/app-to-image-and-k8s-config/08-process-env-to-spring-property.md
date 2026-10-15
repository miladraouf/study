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

# ۰۸. از Env پردازه تا Property

**هدف یادگیری:** مسیر دقیق را ردگیری کنید: متغیر محیطی OS چگونه داخل JVM و بعد داخل Spring Environment دیده می‌شود.

**پیش‌نیاز:** [فصل ۰۷](07-yml-placeholders-and-relaxed-binding.md)

**خروجی پایان فصل:** با `printenv` داخل Container و لاگ Spring ثابت می‌کنید Env به Property رسیده (یا کجا قطع شده).

**قبلی:** [Placeholder و Binding](07-yml-placeholders-and-relaxed-binding.md) | **بعدی:** [تزریق Env در Kubernetes](09-k8s-env-configmap-secret.md)

---

## ۱. Environment Variable مال سیستم‌عامل است نه مال YAML

وقتی Container شروع می‌شود، runtime یک Process می‌سازد (اینجا معمولاً `java`). آن Process یک **محیط** دارد: نگاشت نام → رشته.

در Linux داخل Container:

```bash
printenv SPRING_DATASOURCE_URL
# jdbc:postgresql://postgres:5432/app
```

این همان چیزی است که:

- Docker با `-e` می‌دهد؛
- Compose با `environment:` می‌دهد؛
- Kubernetes با `env:` / `envFrom:` می‌دهد.

هنوز هیچ‌کدام «Spring» نیستند — فقط Env پردازه.

## ۲. JVM چه می‌بیند؟

کد جاوا:

```java
System.getenv("SPRING_DATASOURCE_URL");
System.getenv(); // همه
```

Spring Boot هنگام Start، یک `SystemEnvironmentPropertySource` (مفهومی) به Environment اضافه می‌کند که پشت صحنه همین `System.getenv` را می‌خواند.

جدا از آن:

```bash
java -Dspring.datasource.url=jdbc:... -jar app.jar
```

این **System Property** است (`System.getProperty`) — منبع دیگری با اولویت متفاوت نسبت به Env.

## ۳. زنجیرهٔ کامل یک کلید

فرض: در Pod ست شده `SPRING_DATASOURCE_URL=jdbc:postgresql://db:5432/app`

```text
1) Kubernetes Pod Spec
     env: SPRING_DATASOURCE_URL=...
2) kubelet / container runtime
     متغیر را در محیط Process قرار می‌دهد
3) Process: java -jar app.jar
4) JVM: System.getenv("SPRING_DATASOURCE_URL")
5) Spring Environment
     PropertySource مربوط به OS environment
6) Relaxed Binding
     معادل spring.datasource.url شناخته می‌شود
7) DataSource Auto-Configuration
     همان URL را برای اتصال استفاده می‌کند
```

اگر قدم ۲ قطع باشد (Env در Spec نیست)، بقیه بی‌معنی است.  
اگر قدم ۲ درست و قدم ۶ غلط باشد (نام اشتباه)، Spring کلید را پیدا نمی‌کند.

## ۴. اثبات در سه لایه (روش عیب‌یابی)

### لایه ۱ — آیا Container Env را دارد؟

```bash
kubectl exec -it deploy/my-app -- printenv | grep SPRING
```

اگر خالی است → مشکل Kubernetes Manifest / ConfigMap — نه Spring.

### لایه ۲ — آیا JVM همان را می‌بیند؟

موقت در کد یا با ابزار Debug؛ یا یک Endpoint امن داخلی فقط در dev. ساده‌تر: مطمئن شوید `printenv` همان Process اصلی است نه sidecar.

### لایه ۳ — آیا Spring Property را Resolve کرده؟

- Actuator `/actuator/env` و جست‌وجوی `spring.datasource.url`
- یا لاگ استارت (بدون چاپ پسورد)

اگر Env هست ولی Property نیست → نام Binding / Profile / فایل اشتباه.

## ۵. تفاوت «مقدار در YAML» و «مقدار مؤثر»

`application.yml`:

```yaml
spring:
  datasource:
    url: jdbc:h2:mem:dev
```

مقدار **مؤثر** در Production ممکن است کاملاً چیز دیگری باشد چون Env اولویت دارد. ذهن را روی «مقدار مؤثر در Environment زنده» تنظیم کنید نه فقط فایل داخل Git.

## ۶. زمان Resolve

عمومی‌ترین حالت: **در Startup**. یعنی:

- عوض کردن ConfigMap بدون Restart → Process قدیمی همان Env قدیمی را دارد؛
- برای اعمال: rollout restart یا مکانیزم Reload اختصاصی.

این رفتار «باگ Spring» نیست؛ مدل Process یونیکس است.

## ۷. جمع‌بندی

- کوبرنتیز → Env پردازه؛ Spring → Property.
- عیب‌یابی را از `printenv` شروع کنید نه از حدس YAML.
- Binding نام را ترجمه می‌کند؛ اولویت منبع، برنده را تعیین می‌کند.

**چک خروج:** یک Pod بالا بیاورید؛ با `printenv` و Actuator (یا تست) مسیر سه لایه را طی کنید.
