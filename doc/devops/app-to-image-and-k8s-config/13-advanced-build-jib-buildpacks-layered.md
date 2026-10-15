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

# ۱۳. Build پیشرفته: Jib، Buildpacks، Layered JAR

**هدف یادگیری:** بدانید Image شدن فقط «نوشتن Dockerfile» نیست؛ ابزارهای جایگزین همان Artifact را به Image تبدیل می‌کنند — با لایه‌بندی بهتر.

**پیش‌نیاز:** [فصل ۰۴ و ۰۵](04-dockerfile-and-image-layers.md)؛ [فصل ۱۲](12-common-mistakes-debugging.md)

**خروجی پایان فصل:** برای تیم خود یکی از مسیرهای Dockerfile / Jib / Buildpacks را با دلیل انتخاب می‌کنید.

**قبلی:** [عیب‌یابی](12-common-mistakes-debugging.md) | **بعدی:** [امنیت Image و Secret](14-security-immutable-images-secrets.md)

---

## ۱. همهٔ راه‌ها به یک قرارداد می‌رسند

صرف‌نظر از ابزار:

```text
کد → (اختیاری JAR میانی) → لایه‌های OCI Image → Registry → Pod
```

تفاوت در **چه کسی لایه را می‌چیند** و **چقدر Cache/امنیت/سادگی** می‌گیرید.

## ۲. Layered JAR در Spring Boot

Fat JAR را می‌توان به لایه‌های منطقی شکافت تا اگر فقط کد اپ عوض شد، لایهٔ وابستگی‌ها دوباره Push نشود:

- `dependencies`
- `spring-boot-loader`
- `snapshot-dependencies`
- `application`

در Dockerfile با `COPY` لایه‌به‌لایه یا استخراج با `layertools` استفاده می‌شود. نتیجه: Build/Push سریع‌تر در CI.

## ۳. Jib (Maven/Gradle Plugin)

Jib بدون نیاز به Docker Daemon محلی می‌تواند Image بسازد و Push کند:

- لایه‌بندی وابستگی / resource / کلاس را خودش انجام می‌دهد؛
- Dockerfile الزامی نیست؛
- برای تیم‌های JVM که Daemon در CI سخت است جذاب است.

مفهومی:

```text
mvn compile jib:build → مستقیم به Registry
```

Config Runtime همچنان از Env کوبرنتیز می‌آید — Jib فقط مسیر Build Image را عوض می‌کند.

## ۴. Cloud Native Buildpacks

ایده: به جای Dockerfile، Builder تشخیص می‌دهد پروژه Java است و Image استاندارد می‌سازد (مثلاً Paketo).

مزایا: به‌روزرسانی پایهٔ OS/JRE توسط Builder، کمتر بودن Dockerfileهای سفارشی.  
هزینه: یادگیری Lifecycle و کنترل ریز کمتر روی هر لایه نسبت به Dockerfile دستی.

## ۵. جدول انتخاب

| نیاز | مسیر پیشنهادی |
|------|----------------|
| کنترل کامل و ساده برای یادگیری | Dockerfile Multi-stage |
| CI بدون Docker Daemon | Jib |
| استاندارد سازمانی Buildpacks | Paketo / CNB |
| بهینه‌سازی Cache روی Dockerfile موجود | Layered JAR |

## ۶. آنچه عوض نمی‌شود

- `application.yml` و Env Binding؛
- ConfigMap/Secret؛
- نیاز به Digest و Registry.

فقط مرحلهٔ «چطور Image ساخته می‌شود» جابه‌جا می‌شود — مدل ذهنی فصل ۰۱ برقرار است.

## ۷. جمع‌بندی

- Image شدن یک قرارداد OCI است؛ Dockerfile یکی از پیاده‌سازی‌هاست.
- Jib و Buildpacks همان خروجی را با DX متفاوت می‌سازند.
- بهینه‌سازی لایه روی سرعت CI اثر دارد نه روی منطق خواندن Env.

**چک خروج:** یک مسیر جایگزین را در سند تیم با Trade-off یک پاراگرافی ثبت کنید.
