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

# ۰۱. مدل ذهنی لولهٔ استقرار

**هدف یادگیری:** زنجیرهٔ Source → Artifact → Image → Container → Pod را طوری جدا کنید که دیگر «Image شدن» را با «Deploy شدن» یا «Config گرفتن» قاطی نکنید.

**پیش‌نیاز:** [فهرست مجموعه](00-README.md)

**خروجی پایان فصل:** برای یک سرویس Spring Boot، هر مرحله را نام می‌برید و می‌گویید ورودی/خروجی‌اش چیست.

**قبلی:** [فهرست](00-README.md) | **بعدی:** [داخل Image در برابر Config بیرونی](02-baked-vs-runtime-config.md)

---

## ۱. یک جملهٔ کلیدی

> **Image قالب ثابت برنامه است. Container (و در Kubernetes: Pod) اجرای زندهٔ آن قالب است. Config محیط، معمولاً در لحظهٔ اجرا به Process تزریق می‌شود — نه در لحظهٔ Build.**

اگر این جمله جا بیفتد، بقیهٔ فصل‌ها جزئیات همان ایده هستند.

## ۲. پنج شیء که نباید قاطی شوند

| شیء | چیست؟ | کی ساخته می‌شود؟ | مثال |
|-----|--------|------------------|------|
| **Source** | کد و فایل‌های پروژه | توسعه | `src/main/java`، `application.yml` |
| **Artifact** | خروجی Build قابل اجرا/قابل بسته‌بندی | `mvn package` | `app-1.0.0.jar` |
| **Image** | Artifact + Runtime لایه‌لایه و فقط‌خواندنی | `docker build` / Jib / Buildpacks | `registry/my-app:1.0.0` |
| **Container** | Process در حال اجرا از روی Image | `docker run` یا kubelet | یک JVM که `java -jar` زده |
| **Pod** | کوچک‌ترین واحد زمان‌بندی Kubernetes؛ معمولاً یک (یا چند) Container | اعمال Manifest | `Deployment` یک Replica می‌سازد |

قیاس ساده:

- Image ≈ کلاس / قالب
- Container ≈ instance در حال اجرا
- Pod ≈ «جعبهٔ زمان‌بندی» دور Container(ها) در کوبرنتیز

## ۳. لولهٔ کامل با مرز مسئولیت

```text
[توسعه‌دهنده]
  Source را می‌نویسد
        │
        ▼
[CI / یا لوکال]
  Build Tool → Artifact (JAR)
  Image Builder → Image
  Push → Registry
        │
        ▼
[Kubernetes]
  Manifest می‌گوید: این Image را بگیر
  Replica بساز → Pod → Container Start
  Env / ConfigMap / Secret را به Process بده
        │
        ▼
[داخل JVM]
  Spring Boot بالا می‌آید
  PropertySourceها را می‌خواند
  ${DB_HOST} و spring.datasource.url مقدار می‌گیرند
  اپ آمادهٔ ترافیک می‌شود
```

هر فلش یک **قرارداد** است:

1. Source → Artifact: «کد درست کامپایل و بسته‌بندی شد.»
2. Artifact → Image: «همین Artifact با JDK/JRE مشخص داخل لایه قفل شد.»
3. Image → Registry: «دیگران می‌توانند همان Digest را بگیرند.»
4. Registry → Node: «Node همان بیت‌ها را دارد.»
5. Start → Env: «این Process این متغیرها را می‌بیند.»
6. Env → Spring: «این Propertyها از Environment پر شدند.»

## ۴. دو زمان متفاوت: Build-time و Runtime

| زمان | چه کارهایی مجاز/معمول است؟ | مثال |
|------|----------------------------|------|
| **Build-time** | Compile، تست، کپی JAR به Image، نصب JDK | `RUN mvn package`، `COPY app.jar` |
| **Runtime** | خواندن Env، وصل شدن به DB، گوش دادن به Port | `SPRING_DATASOURCE_URL=...` |

اشتباه رایج: فرض کنید چون `application.yml` داخل JAR (و در نتیجه داخل Image) است، همهٔ مقادیرش برای همیشه ثابت‌اند. خیر — فایل قالب است؛ خیلی از کلیدها از بیرون Override می‌شوند.

جزئیات این مرز: [فصل ۰۲](02-baked-vs-runtime-config.md).

## ۵. نقش Kubernetes در این لوله

Kubernetes **کد را کامپایل نمی‌کند** و **معمولاً Image را از صفر نمی‌سازد**. کارش این است:

1. بگوید کدام Image (با Tag یا بهتر: Digest) اجرا شود؛
2. چند Replica از Pod ساخته شود؛
3. به هر Container چه Env، Volume، Resource Limit و Probe داده شود؛
4. اگر Container مرد، طبق Policy دوباره بالا بیاید.

پس وقتی می‌گویید «از environment کوبرنتیز می‌خواند»، منظورتان این است:

> kubelet قبل/هنگام Start، متغیرهای تعریف‌شده در Spec را داخل محیط Process کانتینر قرار می‌دهد؛ اپ (Spring) همان Env استاندارد OS را می‌بیند.

جزئیات: [فصل ۰۹](09-k8s-env-configmap-secret.md).

## ۶. آزمایش فکری

فرض کنید تیم می‌گوید: «نسخهٔ ۱.۲ را Deploy کردیم ولی هنوز به دیتابیس قدیمی وصل است.»

کدام لایه خراب است؟

| اگر… | احتمالاً مشکل اینجاست |
|------|------------------------|
| Image Tag عوض نشده / Digest همان قبلی است | Artifact/Image یا Deploy Spec |
| Image جدید است ولی Env هنوز URL قدیمی دارد | ConfigMap / Secret / env در Manifest |
| Env درست است ولی YAML Placeholder اشتباه است | Spring Binding / نام متغیر — [فصل ۰۷ و ۱۲](07-yml-placeholders-and-relaxed-binding.md) |

این عادت «کدام لایه؟» مهم‌ترین مهارت عیب‌یابی این مسیر است.

## ۷. جمع‌بندی

- Image شدن ≠ جادو؛ Artifact را با Runtime داخل لایه‌های فقط‌خواندنی قفل می‌کنید.
- اجرای روی کوبرنتیز = کشیدن Image + ساخت Process + تزریق Env/Volume.
- خواندن از `application.yml` و خواندن از Env یک Pipeline واحدند که Spring به هم وصل می‌کند.

**چک خروج فصل:** بدون نگاه به متن، پنج شیء جدول بخش ۲ و مرز Build-time/Runtime را بگویید.
